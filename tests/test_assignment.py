import json
import shutil
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from increment.experiments import analysis
from increment.experiments.diagnostics import assign, diagnose, srm
from increment.experiments.reports import render
from increment.ingestion import ARMS, BASELINE
from increment.splits import LOCK


def fixture():
    y = np.tile([1, 0, 0, 0] * 5, 3)
    return pd.DataFrame(
        {
            "unit_id": np.arange(60),
            "assignment": np.repeat(ARMS, 20),
            "exposure": None,
            "conversion": y,
            "spend": y * 2.5,
            "visit": y,
            **dict.fromkeys(BASELINE, 1),
        }
    )


def test_assign_version_and_salt(tmp_path):
    ids = [str(i) for i in range(200)]
    path = tmp_path / "log.json"
    a = assign(ids, "seed", "v1", [1, 1, 1], path)
    assert a == assign(ids, "seed", "v1", [1, 1, 1], path)
    b = assign(ids[::-1], "seed", "v1", [1, 1, 1], tmp_path / "reverse")
    assert b[::-1] == a
    assert set(a) == set(ARMS)
    assert a != assign(ids, "new", "v1", [1, 1, 1], tmp_path / "new")
    with pytest.raises(ValueError, match="differs"):
        assign(ids, "seed", "v2", [1, 1, 1], path)
    with pytest.raises(ValueError, match="duplicate"):
        assign(["same", "same"], "x", "y", [1, 1, 1], path)


def test_ratio_and_sparse_designs():
    assert srm([10, 10, 10], [1, 1, 1])[1] == 1
    assert srm([100, 10, 10], [1, 1, 1])[1] < 1e-6
    assert srm([7, 3], None)[1] is None
    assert srm([3, 0], [1, 1])[1] == 0.25
    assert srm([1, 1, 1], [1, 1, 1])[1] == 1
    with pytest.raises(ValueError):
        srm([8, 7], [1, 0])


def test_injected_assignment_problems():
    x = fixture()
    d = diagnose(x, [1, 1, 1], 1)
    assert d["passed"] and d["exposure"][ARMS[0]]["known"] == 0
    assert "SRM" in diagnose(x, [1, 1, 8], 1)["issues"]
    x["history"] = np.arange(60)
    assert "Review covariate imbalance" in diagnose(x, [1, 1, 1], 1)["issues"]
    x.loc[0, "spend"] = np.nan
    assert diagnose(x, [1, 1, 1], 1)["missing"] == 1
    x.loc[0, "unit_id"] = 22
    with pytest.raises(ValueError, match="duplicate"):
        diagnose(x, [1, 1, 1], 1)


def test_complete_pipeline_and_release_gate(tmp_path, monkeypatch):
    root = Path(__file__).resolve().parents[1]
    for f in ("configs/experiment.yaml", "configs/experiments.json", LOCK):
        dest = tmp_path / f
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(root / f, dest)
    path = tmp_path / "configs/experiments.json"
    config = json.loads(path.read_text())
    config["resampling"].update(
        replicates=50, simulation_trials=20, simulation_draws=20
    )
    config["adjustment"].update(simulation_trials=5)
    path.write_text(json.dumps(config))
    data = fixture()

    def load(root, split):
        assert split == "confirmatory"
        return data

    monkeypatch.setattr(analysis, "load_sample", load)
    result = analysis.analyze(tmp_path)
    assert all(r["difference"] == 0 for r in result["effects"])
    assert len(render(result)) == 5
    json.dumps(result, allow_nan=False)
    data.loc[0, "spend"] = np.nan
    with pytest.raises(ValueError, match="blocked"):
        analysis.analyze(tmp_path)
