import numpy as np
import pytest

from increment.experiments.cuped import adjust, cuped, simulate


def test_known_slope_and_centering():
    x = np.arange(8, dtype=float)
    y = 3 * x + 1
    transformed, theta = cuped(y, x)
    assert theta == pytest.approx(3)
    np.testing.assert_allclose(transformed, np.full(8, y.mean()))


def test_constant_history_keeps_null_contrast():
    y = np.tile([0.0, 1.0, 2.0, 3.0], 2)
    x = np.ones(8)
    transformed, theta = cuped(y, x)
    assert theta == 0
    np.testing.assert_array_equal(y, transformed)
    result = adjust(y, np.repeat([0.0, 1.0], 4), x[:, None])
    assert all(abs(row["difference"]) < 1e-12 for row in result)
    assert result[1]["variance_ratio"] == pytest.approx(1)
    with pytest.raises(ValueError):
        adjust(y, x, x[:, None])


def test_empirical_variance_reduction():
    rows = simulate(150, 100, 0.9, 0.2, np.random.default_rng(22))
    assert rows[1]["variance_ratio"] < 0.4
    assert abs(rows[1]["bias"]) < 0.04
    assert rows[1]["coverage"] > 0.85
