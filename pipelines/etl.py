from pathlib import Path

from increment.data import etl

if __name__ == "__main__":
    print(etl(Path(__file__).resolve().parents[1]))
