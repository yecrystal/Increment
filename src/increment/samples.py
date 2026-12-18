"""Load one declared partition, checking the frozen design before any analysis."""

import json
from datetime import UTC, datetime
from pathlib import Path

import duckdb
import pandas as pd

from increment.data import processed
from increment.ingestion import DIGEST
from increment.splits import LOCK, PARTS, PRIVATE, digest, protocol, training_export


def load_sample(root: Path, split: str) -> pd.DataFrame:
    """Return all arms for one split. Policy callers must first verify their freeze."""
    if split not in PARTS:
        raise ValueError("Unknown sample")
    manifest = json.loads((root / LOCK).read_text())
    directory = root / PRIVATE
    membership = directory / "membership.csv"
    if (
        manifest["source_sha256"] != DIGEST
        or protocol(root) != manifest["definitions"]
        or digest(membership) != manifest["membership_sha256"]
    ):
        raise ValueError("Protocol or membership mismatch")

    with duckdb.connect() as db:
        if split == "train":
            path = training_export(root)
        else:
            folder = processed(root)
            path = folder / "units.parquet"
            lineage = json.loads((folder / "lineage.json").read_text())
            if (
                lineage["raw_sha256"] != DIGEST
                or lineage["outputs"]["units.parquet"] != digest(path)
                or lineage["schema_sha256"] != digest(root / "database/schema.sql")
            ):
                raise ValueError("Unverified unit table")
        db.read_parquet(str(path)).create_view("units")
        db.read_csv(str(membership)).create_view("membership")
        frame = db.execute(
            """
            SELECT u.* FROM units u JOIN membership m USING (unit_id)
            WHERE m.partition_name = ? ORDER BY u.unit_id
        """,
            [split],
        ).fetchdf()
    if len(frame) != manifest["counts"][split] or not frame.unit_id.is_unique:
        raise ValueError("Sample failed reconciliation")
    event = {
        "utc": datetime.now(UTC).isoformat(),
        "sample": split,
        "rows": len(frame),
        "lock": digest(root / LOCK),
    }
    with (directory / "access.jsonl").open("a") as f:
        f.write(json.dumps(event) + "\n")
    return frame
