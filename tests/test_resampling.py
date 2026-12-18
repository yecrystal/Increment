import numpy as np
import pytest

from increment.experiments.resampling import resample, simulate


def test_permutation_matches_enumerated_tail():
    # Of six choices of two treated units, only two have absolute difference 1.
    def run():
        return resample(np.ones(2), np.zeros(2), 5000, np.random.default_rng(4))

    r = run()
    assert r == run()
    assert r["low"] == r["high"] == r["difference"] == 1.0
    assert abs(r["permutation_p"] - 1 / 3) < 0.025


def test_ties_and_invalid_inputs():
    x = np.ones(5)
    rng = np.random.default_rng(12)
    assert resample(x, x, 20, rng)["permutation_p"] == 1
    with pytest.raises(ValueError):
        resample(x, x[:1], 10, rng)


def test_binary_simulation_seed():
    def trial():
        return simulate(200, 0.2, 0.2, 200, 299, np.random.default_rng(18))

    result = trial()
    assert result == trial()
    assert result["coverage"] > 0.88 and result["rejection"] < 0.12
