"""Freeze on development data or replay the locked evaluation."""

import argparse
from pathlib import Path

from increment.uplift.report import write_reports
from increment.uplift.study import evaluate, freeze, write_json

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["freeze", "evaluate"])
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    if args.stage == "freeze":
        summary = freeze(root)
        print("Frozen", summary["selected"], "forest comparison leaf", summary["leaf"])
    else:
        summary = evaluate(root)
        write_json(root / "reports/targeting.json", summary)
        write_reports(root, summary)
        print("Held-out evaluation complete", summary["n"], "eligible records")
