"""Validate one customer record per source ordinal and reconcile local storage."""

import csv
import json
import re
from collections import Counter
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb

from increment.ingestion import (
    ARMS,
    COLUMNS,
    DIGEST,
    SOURCE,
    VERSION,
    raw_dir,
    records,
    verify,
)

BANDS = (
    "1) $0 - $100",
    "2) $100 - $200",
    "3) $200 - $350",
    "4) $350 - $500",
    "5) $500 - $750",
    "6) $750 - $1,000",
    "7) $1,000 +",
)
CATEGORIES = {
    "segment": ARMS,
    "history_segment": BANDS,
    "channel": ("Phone", "Web", "Multichannel"),
    "zip_code": ("Rural", "Urban", "Surburban"),
    "recency": tuple(str(n) for n in range(1, 13)),
    **{k: ("0", "1") for k in ("mens", "womens", "newbie", "conversion", "visit")},
}


def invalid(row: list[str]) -> str | None:
    if len(row) != len(COLUMNS):
        return "width"
    fields = dict(zip(COLUMNS, row, strict=True))
    for key, value in fields.items():
        if not value.strip():
            return f"missing_{key}"
        if key in CATEGORIES and value not in CATEGORIES[key]:
            return f"invalid_{key}"
        if key in ("history", "spend") and not re.fullmatch(
            r"[0-9]{1,12}(?:\.[0-9]{1,2})?", value
        ):
            return f"invalid_{key}"
    return None


def build(
    rows: list[list[str]], stage: Path, schema: str, source: str, version: str
) -> dict[str, int]:
    """Stage a complete build before publishing any outputs."""
    failures: Counter[str] = Counter()
    incoming = stage / "incoming.csv"
    with (
        incoming.open("w", newline="") as output,
        (stage / "quarantine.csv").open("w", newline="") as errors,
    ):
        good, bad = csv.writer(output), csv.writer(errors)
        good.writerow(["unit_id", *COLUMNS])
        bad.writerow(["unit_id", "reason", "original_fields_json"])
        for ordinal, row in enumerate(rows, 1):
            reason = invalid(row)
            if reason:
                failures[reason] += 1
                bad.writerow([ordinal, reason, json.dumps(row)])
            else:
                good.writerow([ordinal, *row])
    rejected = failures.total()
    with duckdb.connect(str(stage / "experiment.duckdb")) as db:
        db.execute(schema)
        if len(rows) > rejected:
            db.execute(
                """
                INSERT INTO units
                SELECT ?, unit_id, ?, ?, segment, NULL, recency, history_segment,
                       history, mens, womens, zip_code, newbie, channel,
                       visit, conversion, spend
                FROM read_csv(?, header=true, all_varchar=true, auto_detect=false,
                    delim=',', quote='"', escape='"', columns={
                    'unit_id':'VARCHAR', 'recency':'VARCHAR',
                    'history_segment':'VARCHAR', 'history':'VARCHAR',
                    'mens':'VARCHAR', 'womens':'VARCHAR', 'zip_code':'VARCHAR',
                    'newbie':'VARCHAR', 'channel':'VARCHAR', 'segment':'VARCHAR',
                    'visit':'VARCHAR', 'conversion':'VARCHAR', 'spend':'VARCHAR'})
                """,
                [f"{source}-{version}", source, version, str(incoming)],
            )
        parquet = str(stage / "units.parquet")
        db.execute(
            "COPY (SELECT * FROM units ORDER BY unit_id) TO ? (FORMAT PARQUET)",
            [parquet],
        )
        accepted, unique = db.execute("""
            SELECT count(*), count(DISTINCT unit_id) FROM units
        """).fetchall()[0]
        differences = db.execute(
            """
            (FROM units EXCEPT ALL FROM read_parquet(?))
            UNION ALL
            (FROM read_parquet(?) EXCEPT ALL FROM units)
        """,
            [parquet, parquet],
        ).fetchmany(1)
        if differences or accepted != unique or accepted + rejected != len(rows):
            raise ValueError("Unit reconciliation failed")
    counts = {"input": len(rows), "accepted": accepted, "rejected": rejected}
    (stage / "validation.json").write_text(
        json.dumps({"counts": counts, "reasons": failures}, indent=2, sort_keys=True)
        + "\n"
    )
    return counts


def processed(root: Path) -> Path:
    return root / "data/processed" / SOURCE / VERSION


def etl(root: Path) -> dict[str, int]:
    verify(root)
    blob = (raw_dir(root) / "source.csv").read_bytes()
    if sha256(blob).hexdigest() != DIGEST:
        raise ValueError("Snapshot changed after verification")
    schema = (root / "database/schema.sql").read_text()
    target = processed(root)
    target.mkdir(mode=0o700, parents=True, exist_ok=True)
    target.chmod(0o700)
    with TemporaryDirectory(dir=target) as tmp:
        stage = Path(tmp)
        counts = build(records(blob), stage, schema, SOURCE, VERSION)
        lineage = {
            "raw_sha256": DIGEST,
            "schema_sha256": sha256(schema.encode()).hexdigest(),
            "transform_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
            "outputs": {
                p.name: sha256(p.read_bytes()).hexdigest()
                for p in stage.iterdir()
                if p.name != "incoming.csv"
            },
        }
        (stage / "lineage.json").write_text(
            json.dumps(lineage, indent=2, sort_keys=True) + "\n"
        )
        for name in (
            "units.parquet",
            "experiment.duckdb",
            "quarantine.csv",
            "validation.json",
            "lineage.json",
        ):
            (stage / name).replace(target / name)
    return counts
