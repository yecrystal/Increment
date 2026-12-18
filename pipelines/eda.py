from pathlib import Path

from increment.eda import render

if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    (root / "reports/eda.md").write_text(render(root))
    print("Generated training-only reports/eda.md")
