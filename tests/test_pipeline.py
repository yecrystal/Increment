"""Offline synthetic records only. Never require a historical download in CI."""

import csv
import io
import json
import shutil
from collections import Counter
from hashlib import sha256
from pathlib import Path
from unittest.mock import Mock

import duckdb
import pytest
import yaml

from increment import ingestion, splits
from increment.data import build, invalid, processed
from increment.eda import balance, lift, smd, summaries, wilson
from increment.ingestion import ARMS, BASELINE, COLUMNS

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = (ROOT / "database/schema.sql").read_text()
SQL = (ROOT / "database/queries/metrics.sql").read_text()


def fixture_rows():
    return [
        [
            "3",
            "1) $0 - $100",
            "23.01",
            "1",
            "0",
            "Urban",
            "0",
            "Web",
            arm,
            str(event),
            str(event),
            "12.34" if event else "0",
        ]
        for arm in ARMS
        for event in (0, 1)
    ]


def test_source_integrity_and_idempotence(tmp_path, monkeypatch):
    stream = io.StringIO()
    csv.writer(stream).writerows([COLUMNS, *fixture_rows()])
    blob = stream.getvalue().encode()
    response = io.BytesIO(blob)
    response.geturl = lambda: ingestion.URL
    fetch = Mock(return_value=response)
    monkeypatch.setattr(ingestion, "urlopen", fetch)
    monkeypatch.setattr(ingestion, "DIGEST", sha256(blob).hexdigest())
    monkeypatch.setattr(ingestion, "EXPECTED_ROWS", 6)
    meta = ingestion.acquire(tmp_path)
    assert meta["assignment_counts"] == dict.fromkeys(ARMS, 2)
    assert set(meta["null_counts"].values()) == {0}
    assert ingestion.acquire(tmp_path) == meta
    fetch.assert_called_once()
    snapshot = ingestion.raw_dir(tmp_path) / "source.csv"
    assert snapshot.stat().st_mode & 0o222 == 0
    snapshot.chmod(0o600)
    snapshot.write_bytes(blob + b"extra")
    with pytest.raises(ValueError, match="SHA-256"):
        ingestion.acquire(tmp_path)
    assert snapshot.read_bytes() == blob + b"extra"
    fetch.assert_called_once()


def test_no_cache_for_untrusted_download(tmp_path, monkeypatch):
    response = io.BytesIO(b"unrecognized")
    response.geturl = lambda: ingestion.URL
    monkeypatch.setattr(ingestion, "urlopen", Mock(return_value=response))
    with pytest.raises(ValueError, match="SHA-256"):
        ingestion.acquire(tmp_path)
    assert not ingestion.raw_dir(tmp_path).exists()
    with pytest.raises(ValueError, match="header"):
        ingestion.records(b"unit_id,conversion\n1,0")


@pytest.mark.parametrize(
    "name,value",
    [
        ("conversion", "2"),
        ("visit", "-1"),
        ("newbie", ""),
        ("segment", "unassigned"),
        ("spend", "-0.01"),
        ("history", "NaN"),
        ("recency", "13"),
        ("channel", "unknown"),
        ("spend", "0.009"),
        ("spend", ""),
        ("zip_code", "90210"),
    ],
)
def test_reject_malformed_fields(name, value):
    row = fixture_rows()[0]
    row[COLUMNS.index(name)] = value
    assert invalid(row) in {f"missing_{name}", f"invalid_{name}"}


def test_contract_quarantine_and_repeatability(tmp_path):
    valid = fixture_rows()[0]
    rows = [valid, valid[:-1], valid, [*valid[:-1], ""]]
    outputs = []
    for attempt in ("a", "b"):
        folder = tmp_path / attempt
        folder.mkdir()
        assert build(rows, folder, SCHEMA, "synthetic", "v1") == {
            "input": 4,
            "accepted": 2,
            "rejected": 2,
        }
        with (folder / "quarantine.csv").open() as f:
            assert [(r["unit_id"], r["reason"]) for r in csv.DictReader(f)] == [
                ("2", "width"),
                ("4", "missing_spend"),
            ]
        with duckdb.connect(str(folder / "experiment.duckdb")) as db:
            assert db.execute("SELECT unit_id FROM units ORDER BY 1").fetchall() == [
                (1,),
                (3,),
            ]
            assert [x[0] for x in db.execute("DESCRIBE baseline").fetchall()] == [
                "experiment_id",
                "unit_id",
                *BASELINE,
            ]
            outputs.append(
                db.execute("SELECT * FROM units ORDER BY unit_id").fetchall()
            )
            with pytest.raises(duckdb.ConstraintException):
                db.execute("INSERT INTO units SELECT * FROM units")
    assert outputs[0] == outputs[1]


def test_frozen_definitions_and_membership():
    lock = json.loads((ROOT / splits.LOCK).read_text())
    config = yaml.safe_load((ROOT / "configs/experiment.yaml").read_text())
    assert splits.protocol(ROOT) == lock["definitions"]
    assert config["baseline_features"] == list(BASELINE)
    assert config["snapshot_sha256"] == lock["source_sha256"] == ingestion.DIGEST
    config = config["split"]
    ids = list(range(1, 64001))
    mapping = splits.partition(ids, config["seed"], config["percentages"])
    assert mapping == splits.partition(ids[::-1], config["seed"], config["percentages"])
    assert Counter(mapping.values()) == lock["counts"]
    membership = "unit_id,partition_name\n" + "".join(
        f"{i},{mapping[i]}\n" for i in ids
    )
    assert sha256(membership.encode()).hexdigest() == lock["membership_sha256"]
    with pytest.raises(ValueError, match="unique"):
        splits.partition([1, 1], "test", config["percentages"])


def test_freeze_and_leakage_guards(tmp_path, monkeypatch):
    for name in splits.protocol(ROOT):
        dst = tmp_path / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / name, dst)
    folder = processed(tmp_path)
    folder.mkdir(parents=True)
    (tmp_path / splits.LOCK).parent.mkdir(parents=True)
    build(fixture_rows() * 10, folder, SCHEMA, "synthetic", "v1")
    monkeypatch.setattr(splits, "EXPECTED_ROWS", 60)
    (folder / "lineage.json").write_text(
        json.dumps(
            {
                "raw_sha256": ingestion.DIGEST,
                "schema_sha256": splits.digest(ROOT / "database/schema.sql"),
                "outputs": {
                    k: splits.digest(folder / k)
                    for k in ("units.parquet", "validation.json")
                },
            }
        )
    )
    first = splits.freeze(tmp_path)
    assert splits.freeze(tmp_path) == first
    export = splits.training_export(tmp_path)
    with (export.parent / "membership.csv").open() as f:
        training = {
            int(r["unit_id"])
            for r in csv.DictReader(f)
            if r["partition_name"] == "train"
        }
    assert len(training) == 24
    with duckdb.connect() as db:
        assert {
            i for (i,) in db.read_parquet(str(export)).select("unit_id").fetchall()
        } == training
    (tmp_path / "docs/experiment_protocol.md").write_text("amendment")
    with pytest.raises(ValueError, match="Frozen"):
        splits.freeze(tmp_path)
    with pytest.raises(ValueError, match="freeze"):
        splits.training_export(tmp_path)
    shutil.copy(
        ROOT / "docs/experiment_protocol.md", tmp_path / "docs/experiment_protocol.md"
    )
    export.write_bytes((folder / "units.parquet").read_bytes())
    with pytest.raises(ValueError, match="freeze"):
        splits.training_export(tmp_path)


def test_assigned_denominators_and_missing_arm(tmp_path):
    rows = fixture_rows()
    rows[0][-3] = "1"
    build(rows, tmp_path, SCHEMA, "synthetic", "v1")
    with duckdb.connect(str(tmp_path / "experiment.duckdb")) as db:
        db.execute("CREATE VIEW training AS FROM units")
        arms = summaries(db, SQL)
        assert arms[ARMS[0]].visit_rate == 1
        assert arms[ARMS[1]].visit_rate == 0.5
        for arm in arms.values():
            assert (arm.n, arm.purchases, arm.zeros) == (2, 1, 1)
            assert arm.conversion_rate == 0.5
            assert arm.mean_spend == pytest.approx(6.17)
        assert any("undefined" in line for line in balance(db))
        db.execute("DELETE FROM units WHERE assignment=?", [ARMS[2]])
        with pytest.raises(ValueError, match="mismatch"):
            summaries(db, SQL)


def test_intervals_and_degenerate_denominators():
    assert wilson(5, 10) == pytest.approx((0.236593, 0.763407), abs=1e-6)
    with pytest.raises(ValueError):
        wilson(0, 0)
    assert "undefined" in lift(0.1, 0, 100)
    assert lift(0.06, 0.05, 100) == "+1.000 (+20.0%)"
    assert smd(3, 1, 1, 7) == 1
    assert smd(1, 0, 1, 0) is None
