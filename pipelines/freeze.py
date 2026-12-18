from pathlib import Path

from increment.splits import freeze

if __name__ == "__main__":
    print(freeze(Path(__file__).resolve().parents[1])["counts"])
