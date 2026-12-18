"""Acquire the reviewed 2008 challenge snapshot. Never publish source rows."""

import csv
import io
import json
from collections import Counter
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen

URL = "http://www.minethatdata.com/Kevin_Hillstrom_MineThatData_E-MailAnalytics_DataMiningChallenge_2008.03.20.csv"
DIGEST = "0e5893329d8b93cefecc571777672028290ab69865718020c78c7284f291aece"
VERSION = "2008-03-20"
EXPECTED_ROWS = 64_000
SOURCE = "hillstrom"
ARMS = ("No E-Mail", "Mens E-Mail", "Womens E-Mail")
BASELINE = (
    "recency",
    "history_segment",
    "history",
    "mens",
    "womens",
    "zip_code",
    "newbie",
    "channel",
)
COLUMNS = (*BASELINE, "segment", "visit", "conversion", "spend")


def records(blob: bytes) -> list[list[str]]:
    reader = csv.reader(io.StringIO(blob.decode("utf-8-sig"), newline=""), strict=True)
    if next(reader, None) != list(COLUMNS):
        raise ValueError("Source header changed")
    return list(reader)


def inspect_snapshot(blob: bytes) -> dict[str, object]:
    if sha256(blob).hexdigest() != DIGEST:
        raise ValueError("Unrecognized Hillstrom SHA-256. Stop for source review.")
    rows = records(blob)
    if len(rows) != EXPECTED_ROWS or any(len(row) != len(COLUMNS) for row in rows):
        raise ValueError("Unexpected snapshot dimensions")
    arms = Counter(row[COLUMNS.index("segment")] for row in rows)
    if set(arms) != set(ARMS):
        raise ValueError("Assignment labels changed")
    return {
        "source": SOURCE,
        "version": VERSION,
        "url": URL,
        "terms_review": "2026-12-17",
        "scope": "local challenge analysis only",
        "schema": "docs/data_dictionary.md",
        "sha256": DIGEST,
        "bytes": len(blob),
        "rows": len(rows),
        "assignment_counts": dict(arms),
        "null_counts": {
            k: sum(not row[i].strip() for row in rows) for i, k in enumerate(COLUMNS)
        },
    }


def raw_dir(root: Path) -> Path:
    return root / "data/raw" / SOURCE / VERSION


def verify(root: Path) -> dict[str, object]:
    folder = raw_dir(root)
    summary = inspect_snapshot((folder / "source.csv").read_bytes())
    meta = json.loads((folder / "receipt.json").read_text())
    timestamp = meta.pop("retrieved_utc")
    if meta != summary or datetime.fromisoformat(timestamp).tzinfo is None:
        raise ValueError("Invalid local receipt")
    return {**summary, "retrieved_utc": timestamp}


def acquire(root: Path) -> dict[str, object]:
    folder = raw_dir(root)
    if folder.exists():
        return verify(root)
    # Original publisher link is HTTP. Require the independent digest before parsing.
    with urlopen(URL, timeout=30) as response:
        if response.geturl() != URL:
            raise ValueError("Unexpected source redirect")
        blob = response.read(4_100_000)
    summary = inspect_snapshot(blob)
    summary["retrieved_utc"] = datetime.now(UTC).isoformat()
    folder.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=folder.parent) as tmp:
        stage = Path(tmp) / "snapshot"
        stage.mkdir(mode=0o700)
        (stage / "source.csv").write_bytes(blob)
        (stage / "receipt.json").write_text(
            json.dumps(summary, indent=2, sort_keys=True) + "\n"
        )
        for path in stage.iterdir():
            path.chmod(0o400)
        stage.rename(folder)
    return verify(root)
