"""Build historical and synthetic reports for workbook phases 07–11."""

import json
from pathlib import Path

from increment.experiments.analysis import analyze
from increment.experiments.reports import render

if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    data = analyze(root)
    reports = render(data)
    evidence = json.dumps(data, indent=2, allow_nan=False) + "\n"
    for name, body in reports.items():
        (root / "reports" / f"{name}.md").write_text(body)
    (root / "reports/experiments.json").write_text(evidence)
    print(f"Reconciled {data['n']:,} units, generated {len(reports)} reports.")
