"""Create a release index after all three analysis suites complete."""

import json
from pathlib import Path

from increment.evidence import release

if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    result = release(root)
    (root / "reports/manifest.json").write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n"
    )
    print("Indexed aggregate reports", list(result["aggregates"]))
