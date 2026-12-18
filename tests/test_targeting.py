"""Synthetic checks of the frozen targeting design. Never open a historical holdout."""

import json
from pathlib import Path

import numpy as np
import pytest

from increment.policy.optimize import slots, variable_cost
from increment.simulation.dgp import generate
from increment.uplift.evaluate import (
    Trial,
    calibration,
    compare,
    metrics,
    order,
    transformed,
)
from increment.uplift.meta_learners import Learners
from increment.uplift.study import FREEZE, evaluate


def test_learner_bounds_and_support():
    data = generate(1000, 9876)
    learners = Learners.fit(data.x, data.t, data.y)
    hold = generate(200, 9877)
    scores = learners.scores(hold.x)
    assert np.all((scores["conversion"] >= 0) & (scores["conversion"] <= 1))
    for key in ("s", "t"):
        assert scores[key].shape == (200,)
        assert np.all(abs(scores[key]) <= 1)
    with pytest.raises(ValueError, match="Both outcomes"):
        Learners.fit(data.x, data.t, np.zeros(len(data.y)))


def test_ipw_and_gain_curve_by_hand():
    t = np.array([1, 0, 1, 0])
    y = np.array([1, 0, 0, 1])
    assert transformed(t, y, 0.25) == pytest.approx([4, 0, 0, -4 / 3])
    score = np.array([0.5, 0.4, 0.3, 0.2])
    trial = Trial.create(
        {"s": score}, np.arange(4), t, y, {"seed": 1, "propensity": 0.5}
    )
    gain, _ = trial.cumulative(np.ones(4, dtype=int))
    assert gain["s"] == pytest.approx([0, 0.5, 0.5, 0.5, 0])
    assert metrics(gain) == {"s": (0.375, 0.375), "random": (0.0, 0.0)}
    bins = calibration(trial.scores, trial.ranks, t, y, 2, 1)
    assert [r["observed"] for r in bins] == [1, -1]
    with pytest.raises(ValueError, match="support"):
        calibration(trial.scores, trial.ranks, t, y, 2, 2)


def test_policy_tie_breaks_and_match():
    ids = np.arange(10)
    x = np.ones(10)
    rank = order(x, ids, 55)
    assert np.array_equal(ids[rank], ids[::-1][order(x, ids[::-1], 55)])
    with pytest.raises(ValueError):
        order(x, np.zeros(10), 55)
    config = dict(
        seed=55, bootstrap=35, propensity=0.5, caps=[0.2], costs=[0.25], value=2
    )
    score = np.linspace(0.9, 0, 10)
    trial = Trial.create(
        {"s": score, "conversion": -score}, ids, ids % 2, ids % 2, config
    )
    report = compare(trial, config, "s")
    assert report == compare(trial, config, "s")
    results = {r["model"]: r for r in report["policies"]}
    assert {results[k]["k"] for k in ("uplift", "random", "conversion")} == {2}
    assert results["uplift"]["gain"] == pytest.approx(0.2)
    assert results["uplift"]["net"] == pytest.approx(0.35)
    assert results["none"]["net"] == 0
    assert results["all"]["coverage"] == 1


def test_positive_net_and_exact_budget():
    assert slots(np.array([0.4, 0.1, -0.5]), 10, 1, 1) == 1
    assert slots(np.array([0.0, -0.5]), 1, 0, 0.9) == 0
    with pytest.raises(ValueError):
        slots(np.array([0.1]), 2, 1, 1.1)
    # Costs 10,20,30, net gains 60,100,120. Density picks 160 vs optimum 220.
    effects = np.array([0.35, 0.6, 0.75])
    prices = np.array([10, 20, 30])
    for flag, expected in ((True, [0, 1]), (False, [1, 2])):
        picked = variable_cost(effects, 200, prices, 50, greedy=flag)
        assert list(picked) == expected
        assert prices[picked].sum() <= 50


def test_changed_lock_blocks_scoring(tmp_path: Path, monkeypatch):
    from increment.uplift import study

    path = tmp_path / FREEZE
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({"hashes": {"file": "before"}}))
    monkeypatch.setattr(
        study, "definitions", lambda root: {"hashes": {"file": "after"}}
    )
    monkeypatch.setattr(study, "load_sample", lambda *_: pytest.fail("Opened a sample"))
    with pytest.raises(ValueError, match="rules"):
        evaluate(tmp_path)


def test_public_policy_evidence_matches_freeze_and_caps(tmp_path: Path):
    from increment.splits import digest
    from increment.uplift.report import write_reports

    root = Path(__file__).resolve().parents[1]
    frozen = json.loads((root / FREEZE).read_text())
    for name, expected in frozen["hashes"].items():
        assert digest(root / name) == expected
    data = json.loads((root / "reports/targeting.json").read_text())
    assert data["freeze_sha256"] == digest(root / FREEZE)
    assert data["selected"] == frozen["selected"]
    scenarios = {}
    for row in data["policies"]:
        key = (row["cap"], row["cost"])
        if row["model"] in ("uplift", "random", "conversion"):
            scenarios.setdefault(key, set()).add(row["k"])
            assert row["coverage"] <= row["cap"]
        assert row["net"] == pytest.approx(
            row["gain"] * data["value"] - row["cost"] * row["coverage"]
        )
    assert len(scenarios) == 9 and all(len(v) == 1 for v in scenarios.values())
    (tmp_path / "reports").mkdir()
    write_reports(tmp_path, data)
    for name in ("policy_value.md", "uplift_benchmark.md", "heterogeneity.md"):
        assert (tmp_path / "reports" / name).read_bytes() == (
            root / "reports" / name
        ).read_bytes()
