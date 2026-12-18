"""Deterministic synthetic checks. No historical records or evaluation partitions."""

from pathlib import Path

import numpy as np
import pytest
import yaml
from numpy.testing import assert_allclose, assert_array_equal

from increment.causal.aipw import pseudo_outcomes
from increment.causal.benchmark import Config, adjusted, naive
from increment.causal.dml import residualize
from increment.causal.graph import review
from increment.causal.ipw import ipw, weights
from increment.causal.propensity import crossfit, design
from increment.simulation.dgp import SCENARIOS, generate

CONFIG = Config(
    **yaml.safe_load(
        (Path(__file__).resolve().parents[1] / "configs/simulation.yaml").read_text()
    )
)


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_truth_observation_and_randomized_reference(scenario):
    data = generate(10000, 883, scenario)
    repeat = generate(10000, 883, scenario)
    reference = generate(10000, 884, scenario, randomize=True)
    assert_array_equal(data.y, repeat.y)
    assert_array_equal(data.y, np.where(data.t, data.y1, data.y0))
    assert_allclose(data.p1 - data.p0, data.tau, atol=1e-15)
    assert abs(data.tau.mean() - data.ate) < 0.004
    assert np.all((data.propensity > 0) & (data.propensity < 1))
    assert np.all(reference.propensity == 0.5)
    assert not np.array_equal(data.x, reference.x)
    assert reference.ate == data.ate
    if scenario == "null":
        assert_array_equal(data.y0, data.y1)
    else:
        assert data.tau.min() < 0 < data.tau.max()


def test_backdoor_paths_and_descendant_exclusion():
    assert review() == {"measured": ["X"], "randomized": [], "hidden": None}
    with pytest.raises(ValueError):
        design(np.ones((40, 4)), False)


def test_crossfit_cannot_learn_held_out_labels():
    sample = generate(400, 29, "confounded")
    base = crossfit(sample.x, sample.t, sample.y, 3, 42)
    for fold in range(3):
        mask = base.fold == fold
        t = sample.t.copy()
        y = sample.y.copy()
        t[mask] = 1 - t[mask]
        y[mask] = 1 - y[mask]
        changed = crossfit(sample.x, t, y, 3, 42)
        assert_array_equal(changed.e[mask], base.e[mask])
        assert_array_equal(changed.m1[mask], base.m1[mask])
        assert_array_equal(changed.m0[mask], base.m0[mask])
    with pytest.raises(ValueError):
        crossfit(sample.x, np.ones_like(sample.t), sample.y, 3, 42)


def test_hand_computed_estimator_scores():
    t = np.array([1, 0])
    y = np.array([1, 1])
    e = np.array([0.25, 0.5])
    m0, m1 = np.array([0.1, 0.4]), np.array([0.6, 0.75])
    assert_allclose(ipw(t, y, e), [4.0, -2.0])
    assert_allclose(pseudo_outcomes(t, y, e, m0, m1), [2.1, -0.85])
    with pytest.raises(ValueError):
        weights(t, np.array([1.0, 0.3]))


def test_residualized_interactions_exact_fit():
    # Effects +1 and -1. A single scalar slope would need equal overlap.
    t = np.array([1, 0, 1, 1, 0, 1, 0, 0])
    x = np.array([1, 1, 1, 1, -1, -1, -1, -1])
    z = np.column_stack((np.ones(len(x)), x))
    m0 = (x < 0).astype(float)
    m1 = 1 - m0
    y = np.where(t, m1, m0).astype(int)
    point, psi = residualize(t, y, np.where(x > 0, 0.75, 0.5), m0, m1, z)
    assert point == pytest.approx(0)
    assert_allclose(psi, x, atol=1e-12)


@pytest.mark.parametrize("scenario", ["hidden", "poor_overlap"])
def test_stop_for_invalid_identification_or_support(scenario):
    sample = generate(4000, 73, scenario)
    effects, checks, _ = adjusted(sample.x, sample.t, sample.y, 2, scenario, CONFIG)
    assert effects == {}
    if scenario == "poor_overlap":
        assert checks["tail_fraction"] > CONFIG.max_tail_fraction
        assert checks["ess"] < CONFIG.min_ess_fraction * len(sample.t)


def test_known_confounding_reduces_balance_and_is_adjustable():
    s = generate(15000, 731, "confounded")
    effects, checks, _ = adjusted(s.x, s.t, s.y, 217, "confounded", CONFIG)
    assert checks["max_smd_after"] < 0.1 < checks["max_smd_before"]
    assert abs(naive(s.t, s.y).point - s.ate) > 0.05
    for fit in effects.values():
        assert fit.se > 0
        assert abs(fit.point - s.ate) < 0.025
