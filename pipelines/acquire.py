"""Fetch once or verify an existing private snapshot."""

import json
from pathlib import Path

from increment.ingestion import acquire

if __name__ == "__main__":
    print(
        json.dumps(
            acquire(Path(__file__).resolve().parents[1]), indent=2, sort_keys=True
        )
    )
