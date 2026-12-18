import numpy as np
import pandas as pd
import pytest
from scipy.stats import chi2_contingency, fisher_exact, ttest_ind

from increment.experiments.frequentist import compare, contrast
from increment.ingestion import ARMS


def test_hand_calculated_and_holm():
    rows = [
        (arm, i < k, 20 * (i < k))
        for arm, k in zip(ARMS, [10, 20, 8], strict=True)
        for i in range(100)
    ]
    frame = pd.DataFrame(rows, columns=["assignment", "conversion", "spend"])
    arms, effects = compare(frame)
    assert arms[0]["n"] == 100 and arms[0]["spend"] == 2
    first, second, spend, _ = effects
    assert first["difference"] == pytest.approx(0.1)
    assert first["relative"] == pytest.approx(1)
    assert first["p"] == pytest.approx(
        chi2_contingency([[20, 80], [10, 90]], correction=False).pvalue
    )
    assert first["holm_p"] == pytest.approx(2 * first["p"])
    assert second["difference"] < 0
    assert second["holm_p"] == pytest.approx(second["p"])
    assert spend["holm_p"] is None and spend["difference"] == 2


def test_small_counts_and_zero_baseline():
    result = contrast(np.array([1, 1, 0, 0]), np.zeros(4), "conversion")
    assert result["method"] == "Fisher" and result["relative"] is None
    assert result["p"] == pytest.approx(fisher_exact([[2, 2], [0, 4]]).pvalue)
    assert result["low"] < 0 < result["high"]
    with pytest.raises(ValueError):
        contrast(np.array([1, 2]), np.zeros(2), "conversion")


def test_welch_zeros_retained():
    x = np.array([0.0, 0.0, 5.0, 3.0])
    y = np.array([0.0, 0.0, 2.0, 0.0, 0.0])
    r = contrast(x, y, "spend")
    assert r["difference"] == pytest.approx(1.6)
    ref = ttest_ind(x, y, equal_var=False)
    assert r["p"] == pytest.approx(ref.pvalue)
    assert (r["low"], r["high"]) == pytest.approx(ref.confidence_interval())
