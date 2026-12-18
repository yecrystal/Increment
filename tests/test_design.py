import json
from pathlib import Path

import pytest
import yaml

from increment.ingestion import ARMS, BASELINE
from increment.samples import load_sample
from increment.splits import LOCK

ROOT = Path(__file__).resolve().parents[1]


def test_protocol_matches_reviewed_source():
    cfg = yaml.safe_load((ROOT / "configs/experiment.yaml").read_text())
    source = json.loads((ROOT / "data/manifests/hillstrom.json").read_text())
    lock = json.loads((ROOT / LOCK).read_text())
    assert cfg["protocol"] == lock["protocol"]
    assert cfg["snapshot_sha256"] == source["sha256"]
    assert tuple(cfg[k] for k in ("control", "primary", "secondary")) == ARMS
    assert set(ARMS) == source["assignment_counts"].keys()
    assert sum(lock["counts"].values()) == source["rows"]
    assert cfg["assignment"] == "segment"
    assert cfg["endpoint"] == "conversion" and cfg["window_days"] == 14
    assert cfg["multiplicity"] == "Holm" and cfg["sides"] == 2
    assert not set(BASELINE).intersection(
        {"unit_id", "assignment", "exposure", "visit", "conversion", "spend"}
    )


def test_loader_rejects_undeclared_samples(tmp_path):
    with pytest.raises(ValueError, match="Unknown sample"):
        load_sample(tmp_path, "all")
