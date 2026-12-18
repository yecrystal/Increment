"""Exercise packaging and local data interchange without external datasets."""

import tomllib
from pathlib import Path

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq

import increment


def test_installed_package_matches_project() -> None:
    root = Path(__file__).resolve().parents[1]
    project = tomllib.loads((root / "pyproject.toml").read_text())["project"]
    assert increment.__version__ == project["version"]
    assert Path(increment.__file__).resolve() == root / "src/increment/__init__.py"


def test_parquet_preserves_ids_zero_and_missing_spend(tmp_path: Path) -> None:
    path = tmp_path / "fixture.parquet"
    table = pa.table(
        {
            "unit_id": ["003", "001", "002"],
            "spend_cents": pa.array([1250, 0, None], type=pa.int64()),
        }
    )
    pq.write_table(table, path)

    with duckdb.connect(":memory:") as connection:
        rows = connection.execute(
            "SELECT unit_id, spend_cents FROM read_parquet(?) ORDER BY unit_id",
            [str(path)],
        ).fetchall()

    assert rows == [("001", 0), ("002", None), ("003", 1250)]
