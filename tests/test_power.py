from math import ceil, sqrt

import numpy as np
import pytest
from scipy.stats import norm
from statsmodels.stats.power import TTestIndPower

from increment.experiments.power import (
    binary_power,
    binary_size,
    simulate_rejections,
    welch_size,
)


def test_binary_size_matches_independent_normal_reference():
    p0, p1 = 0.02, 0.025
    pooled = (p0 + p1) / 2
    reference = (
        (
            norm.isf(0.025 / 2) * sqrt(2 * pooled * (1 - pooled))
            + norm.ppf(0.8) * sqrt(p0 * (1 - p0) + p1 * (1 - p1))
        )
        / (p1 - p0)
    ) ** 2
    c, t = binary_size(p0, 0.005, 0.025)
    assert c == t == ceil(reference) == 16723
    assert (
        binary_power(p0, 0.005, c - 1, t - 1, 0.025)
        < 0.8
        <= binary_power(p0, 0.005, c, t, 0.025)
    )


def test_unequal_allocation_and_tail_rates():
    c, t = binary_size(0.0001, 0.0002, ratio=2)
    assert t == 2 * c
    assert binary_power(0.0001, 0.0002, c, t) >= 0.8
    assert binary_size(0.999, 0.0005)[0] > 1000


@pytest.mark.parametrize(
    "args",
    [
        (0, 0.1),
        (0.2, 0),
        (0.99, 0.01),
        (0.2, -0.01),
        (0.3, 0.1, 0),
        (0.3, 0.1, 0.05, 1),
        (0.3, 0.1, 0.05, 0.8, 0),
        (0.5, float("nan")),
    ],
)
def test_bad_design(args):
    with pytest.raises(ValueError):
        binary_size(*args)


def test_welch_reduces_to_equal_variance_case():
    ref = TTestIndPower().solve_power(effect_size=0.4, alpha=0.05, power=0.8)
    c, t = welch_size(5, 5, 2)
    assert c == t == ceil(ref)
    with pytest.raises(ValueError):
        welch_size(1, 0, 1)


def test_seeded_power_simulation():
    c, t = binary_size(0.1, 0.05)

    def run(delta):
        return simulate_rejections(
            0.1, delta, c, t, 0.05, 5000, np.random.default_rng(11)
        )

    assert run(0.05) == run(0.05)
    assert 0.75 < run(0.05) / 5000 < 0.85
    assert 0.03 < run(0) / 5000 < 0.07
