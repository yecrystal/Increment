"""Freeze row memberships independently of assignment, features and outcomes."""

import json
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb
import yaml  # type: ignore[import-untyped]

from increment.data import processed
from increment.ingestion import BASELINE, DIGEST, EXPECTED_ROWS

LOCK = "data/manifests/hillstrom_split_v1.json"
PRIVATE = "data/processed/hillstrom/split_v1"
PARTS = ("train", "validation", "confirmatory", "policy_test")


def digest(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def partition(ids: list[int], seed: str, percentages: dict[str, int]) -> dict[int, str]:
    if not ids or len(ids) != len(set(ids)) or min(ids) <= 0:
        raise ValueError("Expected unique positive unit IDs")
    if (
        tuple(percentages) != PARTS
        or sum(percentages.values()) != 100
        or min(percentages.values()) <= 0
    ):
        raise ValueError("Invalid split percentages")
    ordered = sorted(ids, key=lambda i: (sha256(f"{seed}:{i}".encode()).digest(), i))
    membership = {}
    start = 0
    for label, cut in zip(PARTS, accumulate(percentages.values()), strict=True):
        end = len(ids) * cut // 100
        if end == start:
            raise ValueError("Empty partition")
        membership.update(dict.fromkeys(ordered[start:end], label))
        start = end
    return membership


def protocol(root: Path) -> dict[str, str]:
    return {
        name: digest(root / name)
        for name in (
            "configs/experiment.yaml",
            "docs/experiment_protocol.md",
            "docs/data_dictionary.md",
            "database/schema.sql",
        )
    }


def freeze(root: Path) -> dict[str, object]:
    config = yaml.safe_load((root / "configs/experiment.yaml").read_text())
    folder = processed(root)
    parquet = folder / "units.parquet"
    lineage = json.loads((folder / "lineage.json").read_text())
    if (
        config["snapshot_sha256"] != DIGEST
        or lineage["raw_sha256"] != DIGEST
        or config["baseline_features"] != list(BASELINE)
        or lineage["schema_sha256"] != digest(root / "database/schema.sql")
        or lineage["outputs"]["units.parquet"] != digest(parquet)
        or lineage["outputs"]["validation.json"] != digest(folder / "validation.json")
        or json.loads((folder / "validation.json").read_text())["counts"]
        != {"input": EXPECTED_ROWS, "accepted": EXPECTED_ROWS, "rejected": 0}
    ):
        raise ValueError("Source, features or ETL gate failed")
    lock = root / LOCK
    private = root / PRIVATE
    with TemporaryDirectory(dir=folder) as tmp, duckdb.connect() as db:
        stage = Path(tmp)
        db.execute("SET threads=1")
        db.read_parquet(str(parquet)).create_view("units")
        ids = [
            i
            for (i,) in db.execute(
                "SELECT unit_id FROM units ORDER BY unit_id"
            ).fetchall()
        ]
        if ids != list(range(1, EXPECTED_ROWS + 1)):
            raise ValueError("Incomplete key set")
        splits = partition(ids, config["split"]["seed"], config["split"]["percentages"])
        membership = stage / "membership.csv"
        membership.write_text(
            "unit_id,partition_name\n" + "".join(f"{i},{splits[i]}\n" for i in ids)
        )
        export = stage / "train.parquet"
        db.execute(
            """
            COPY (SELECT u.* FROM units u JOIN read_csv(?) s USING(unit_id)
                  WHERE partition_name='train' ORDER BY u.unit_id)
            TO ? (FORMAT PARQUET)
            """,
            [str(membership), str(export)],
        )
        actual = [
            i
            for (i,) in db.execute(
                "SELECT unit_id FROM read_parquet(?) ORDER BY unit_id", [str(export)]
            ).fetchall()
        ]
        if actual != [i for i in ids if splits[i] == "train"]:
            raise ValueError("Training leakage or row loss")
        manifest: dict[str, object] = {
            "protocol": config["protocol"],
            "source_sha256": DIGEST,
            "definitions": protocol(root),
            "membership_sha256": digest(membership),
            "training_sha256": digest(export),
            "counts": {p: sum(x == p for x in splits.values()) for p in PARTS},
        }
        if lock.exists() and json.loads(lock.read_text()) != manifest:
            raise ValueError("Frozen v1 changed. Review before creating a new version.")
        private.mkdir(mode=0o700, parents=True, exist_ok=True)
        private.chmod(0o700)
        for src in (membership, export):
            dst = private / src.name
            if dst.exists() and digest(dst) != digest(src):
                raise ValueError("Existing split artifact differs")
            if not dst.exists():
                src.replace(dst)
        if not lock.exists():
            with lock.open("x") as f:
                f.write(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    return manifest


def training_export(root: Path) -> Path:
    manifest = json.loads((root / LOCK).read_text())
    export = root / PRIVATE / "train.parquet"
    if (
        manifest["source_sha256"] != DIGEST
        or manifest["definitions"] != protocol(root)
        or manifest["training_sha256"] != digest(export)
    ):
        raise ValueError("Training export or protocol differs from freeze")
    return export
