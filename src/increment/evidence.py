"""Bind a dashboard release to reviewed aggregate files, never to unit-level data."""

import json
import platform
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
from typing import Any

from increment.splits import LOCK, digest

REPORTS = ("experiments", "causal", "targeting")
VERSIONS = (
    "increment",
    "numpy",
    "pandas",
    "duckdb",
    "scipy",
    "statsmodels",
    "scikit-learn",
    "econml",
    "dowhy",
    "networkx",
    "streamlit",
    "plotly",
)


def tree_hash(root: Path, files: list[Path]) -> str:
    pairs = [(str(path.relative_to(root)), digest(path)) for path in sorted(files)]
    return sha256(json.dumps(pairs).encode()).hexdigest()


def release(root: Path) -> dict[str, Any]:
    code = [
        p
        for d in ("src", "pipelines", "app", "database")
        for p in (root / d).rglob("*")
        if p.suffix in (".py", ".sql")
    ]
    configs = [
        p for p in (root / "configs").glob("*") if p.suffix in (".yaml", ".json")
    ]
    return {
        "schema": 1,
        "python": platform.python_version(),
        "packages": {pkg: version(pkg) for pkg in VERSIONS},
        "code_tree_sha256": tree_hash(root, code),
        "lock_sha256": digest(root / "uv.lock"),
        "configuration": {str(p.relative_to(root)): digest(p) for p in configs},
        "source_sha256": json.loads((root / LOCK).read_text())["source_sha256"],
        "split_lock_sha256": digest(root / LOCK),
        "aggregates": {
            name: digest(root / "reports" / f"{name}.json") for name in REPORTS
        },
    }


def aggregate(root: Path, name: str) -> dict[str, Any]:
    if name not in REPORTS:
        raise ValueError("Unknown aggregate")
    index = json.loads((root / "reports/manifest.json").read_text())
    path = root / "reports" / f"{name}.json"
    raw = path.read_bytes()
    if index["schema"] != 1 or sha256(raw).hexdigest() != index["aggregates"][name]:
        raise ValueError("Unverified report")
    data = json.loads(raw)
    if not isinstance(data, dict) or not data:
        raise ValueError("Missing aggregate results")
    return data
