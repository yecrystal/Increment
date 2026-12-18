"""Supplementary pre-assignment adjustment for independent randomized units."""

from statistics import NormalDist
from typing import Any

import numpy as np
from statsmodels.regression.linear_model import OLS

from increment.eda import wilson

Array = np.ndarray[Any, Any]


def cuped(y: Array, x: Array) -> tuple[Array, float]:
    """Pooled slope. A constant covariate leaves the assigned outcome intact."""
    if (
        x.shape != y.shape
        or x.ndim != 1
        or not np.isfinite(x).all()
        or not np.isfinite(y).all()
    ):
        raise ValueError("Need finite, aligned outcomes and history")
    centered = x - x.mean()
    theta = (
        float(centered @ (y - y.mean()) / (centered @ centered))
        if np.ptp(x) > 0
        else 0.0
    )
    return np.asarray(y - theta * centered), theta


def adjust(y: Array, t: Array, x: Array, alpha: float = 0.05) -> list[dict[str, Any]]:
    """First x column is pre-period spend. Additional columns are for OLS."""
    if (
        x.ndim != 2
        or len(x) != len(y)
        or x.shape[1] < 1
        or t.shape != y.shape
        or not np.isfinite(x).all()
        or not np.isin(t, [0, 1]).all()
        or min(int(t.sum()), len(t) - int(t.sum())) < 3
    ):
        raise ValueError("Incomplete covariates or assignment support")
    adjusted, theta = cuped(y, x[:, 0])
    active = x[:, np.ptp(x, axis=0) > 0]
    centered = active - active.mean(axis=0)
    base = np.column_stack((np.ones(len(y)), t))
    interactions = np.column_stack((base, centered, centered * t[:, None]))
    if np.linalg.matrix_rank(interactions) < interactions.shape[1]:
        raise ValueError("Adjustment design is rank deficient")
    critical = -NormalDist().inv_cdf(alpha / 2)
    results: list[dict[str, Any]] = []
    for method, outcome, design in (
        ("ITT", y, base),
        ("CUPED", adjusted, base),
        ("Interacted OLS", y, interactions),
    ):
        fit = OLS(outcome, design).fit(cov_type="HC2")
        delta, se = float(fit.params[1]), float(fit.bse[1])
        if not np.isfinite(se):
            raise ValueError("Undefined HC2 standard error")
        results.append(
            {
                "method": method,
                "difference": delta,
                "se": se,
                "low": delta - critical * se,
                "high": delta + critical * se,
                "theta": theta if method == "CUPED" else None,
            }
        )
    for r in results:
        r["variance_ratio"] = (
            (r["se"] / results[0]["se"]) ** 2 if results[0]["se"] else None
        )
    return results


def simulate(
    n: int, trials: int, rho: float, effect: float, rng: np.random.Generator
) -> list[dict[str, Any]]:
    """Known Gaussian potential outcome model with a constant additive effect."""
    t = np.repeat([0.0, 1.0], n)
    estimates = np.empty((trials, 3))
    covered = np.zeros(3, dtype=int)
    for i in range(trials):
        x = rng.normal(size=(2 * n, 2))
        y = rho * x[:, 0] + np.sqrt(1 - rho**2) * rng.normal(size=2 * n) + effect * t
        rows = adjust(y, t, x)
        for j, row in enumerate(rows):
            estimates[i, j] = row["difference"]
            covered[j] += row["low"] <= effect <= row["high"]
    var = estimates.var(axis=0, ddof=1)
    return [
        {
            "method": r["method"],
            "correlation": rho,
            "effect": effect,
            "variance": float(var[j]),
            "variance_ratio": float(var[j] / var[0]),
            "equivalent_reduction": float(1 - var[j] / var[0]),
            "bias": float(estimates[:, j].mean() - effect),
            "bias_mcse": float(np.sqrt(var[j] / trials)),
            "coverage": int(covered[j]) / trials,
            "coverage_interval": wilson(int(covered[j]), trials),
        }
        for j, r in enumerate(rows)
    ]
