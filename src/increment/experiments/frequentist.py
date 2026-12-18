"""Prespecified treatment-minus-control comparisons on assigned units."""

from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import fisher_exact, ttest_ind
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.proportion import confint_proportions_2indep, proportions_ztest

from increment.ingestion import ARMS


def contrast(
    treatment: np.ndarray[Any, Any],
    control: np.ndarray[Any, Any],
    metric: str,
    alpha: float = 0.05,
) -> dict[str, Any]:
    x, y = treatment.astype(float), control.astype(float)
    n, m = len(x), len(y)
    if min(n, m) < 2 or not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError("Need at least two complete observations per arm")
    if not 0 < alpha < 1:
        raise ValueError("Invalid alpha")
    difference = float(x.mean() - y.mean())
    if metric == "conversion":
        if not np.isin(x, [0, 1]).all() or not np.isin(y, [0, 1]).all():
            raise ValueError("Binary outcomes required")
        a, b = int(x.sum()), int(y.sum())
        pooled = (a + b) / (n + m)
        if min(n, m) * min(pooled, 1 - pooled) < 5:
            method = "Fisher"
            p = float(fisher_exact([[a, n - a], [b, m - b]]).pvalue)
        else:
            method = "Pooled z"
            p = float(proportions_ztest([a, b], [n, m])[1])
        low, high = confint_proportions_2indep(
            a, n, b, m, method="newcomb", compare="diff", alpha=alpha
        )
    elif metric == "spend":
        if np.any(x < 0) or np.any(y < 0):
            raise ValueError("Negative spend")
        if np.ptp(x) == np.ptp(y) == 0:
            raise ValueError("No within-arm variance for Welch")
        method = "Welch"
        result = ttest_ind(x, y, equal_var=False)
        p = float(result.pvalue)
        low, high = result.confidence_interval(confidence_level=1 - alpha)
    else:
        raise ValueError("Unknown outcome")
    return {
        "metric": metric,
        "method": method,
        "n_treatment": n,
        "n_control": m,
        "difference": difference,
        "low": float(low),
        "high": float(high),
        "relative": difference / float(y.mean()) if y.mean() != 0 else None,
        "p": p,
        "holm_p": None,
    }


def compare(
    data: pd.DataFrame, alpha: float = 0.05
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    groups = [data.loc[data.assignment == arm] for arm in ARMS]
    arms = [
        {
            "arm": arm,
            "n": len(g),
            "conversions": int(g.conversion.sum()),
            "conversion": float(g.conversion.mean()),
            "spend": float(g.spend.mean()),
        }
        for arm, g in zip(ARMS, groups, strict=True)
    ]
    effects = []
    for outcome in ("conversion", "spend"):
        for arm, g in zip(ARMS[1:], groups[1:], strict=True):
            stats = contrast(
                g[outcome].to_numpy(), groups[0][outcome].to_numpy(), outcome, alpha
            )
            effects.append({"arm": arm, **stats})
    adjusted = multipletests(
        [row["p"] for row in effects[:2]], alpha=alpha, method="holm"
    )[1]
    for row, adj in zip(effects[:2], adjusted, strict=True):
        row["holm_p"] = float(adj)
    return arms, effects
