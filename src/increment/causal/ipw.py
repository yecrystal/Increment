"""Overlap checks and Horvitz–Thompson inverse weighting."""

import numpy as np

from increment.simulation.dgp import Binary, Float


def weights(t: Binary, e: Float) -> Float:
    if (
        t.shape != e.shape
        or not np.isfinite(e).all()
        or np.any((e <= 0) | (e >= 1))
        or set(np.unique(t)) != {0, 1}
    ):
        raise ValueError("Both arms and strictly interior scores required")
    w = np.where(t == 1, 1 / e, 1 / (1 - e))
    if not np.isfinite(w).all():
        raise ValueError("Nonfinite weight")
    return np.asarray(w)


def ipw(t: Binary, y: Binary, e: Float) -> Float:
    return np.asarray((2 * t - 1) * weights(t, e) * y)


def ipw_influence(t: Binary, y: Binary, e: Float, z: Float) -> Float:
    """Adjust HT influence for first-order logistic score estimation."""
    raw = ipw(t, y, e)
    scores = z * (t - e)[:, None]
    fisher = z.T @ (z * (e * (1 - e))[:, None])
    deriv = z.T @ (y * (t * (1 - e) / e + (1 - t) * e / (1 - e)))
    return np.asarray(raw - raw.mean() - scores @ np.linalg.solve(fisher, deriv))


def smd(z: Float, t: Binary, w: Float) -> float:
    means = []
    variances = []
    for v in (0, 1):
        arm = t == v
        mean = np.average(z[arm], weights=w[arm], axis=0)
        means.append(mean)
        variances.append(np.average((z[arm] - mean) ** 2, weights=w[arm], axis=0))
    denominator = np.sqrt((variances[0] + variances[1]) / 2)
    if np.any(denominator == 0):
        raise ValueError("Degenerate baseline for SMD")
    return float(np.max(np.abs(means[1] - means[0]) / denominator))


def overlap(t: Binary, e: Float, z: Float, min_support: float) -> dict[str, float]:
    w = weights(t, e)
    return {
        "ess": float(w.sum() ** 2 / (w @ w)),
        "max_weight": float(w.max()),
        "min_p": float(e.min()),
        "max_p": float(e.max()),
        "tail_fraction": float(np.mean((e < min_support) | (e > 1 - min_support))),
        "max_smd_before": smd(z, t, np.ones_like(e)),
        "max_smd_after": smd(z, t, w),
        "propensity_brier": float(np.mean((e - t) ** 2)),
    }
