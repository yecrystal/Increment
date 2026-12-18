"""Independent-unit resampling with explicit Monte Carlo uncertainty."""

from typing import Any

import numpy as np

from increment.eda import wilson


def resample(
    x: np.ndarray[Any, Any],
    y: np.ndarray[Any, Any],
    draws: int,
    rng: np.random.Generator,
    alpha: float = 0.05,
) -> dict[str, Any]:
    """x is treated. Permute fixed assignments between the two arms only."""
    n, m = len(x), len(y)
    if (
        min(n, m) < 2
        or draws < 1
        or not 0 < alpha < 1
        or x.ndim != 1
        or y.ndim != 1
        or not np.isfinite(x).all()
        or not np.isfinite(y).all()
    ):
        raise ValueError("Independent, complete univariate observations required")
    observed = float(np.mean(x) - np.mean(y))
    boot = np.empty(draws)
    pooled = np.concatenate((x, y)).astype(float)
    extreme = 0
    for i in range(0, draws, 64):
        size = min(64, draws - i)
        bx = rng.choice(x, size=(size, n)).mean(axis=1)
        by = rng.choice(y, size=(size, m)).mean(axis=1)
        boot[i : i + size] = bx - by
        shuffled = rng.permuted(np.broadcast_to(pooled, (size, m + n)), axis=1)
        null = shuffled[:, :n].mean(axis=1) - shuffled[:, n:].mean(axis=1)
        extreme += int(np.count_nonzero(np.abs(null) >= abs(observed) - 1e-12))
    low, high = np.quantile(boot, [alpha / 2, 1 - alpha / 2])
    return {
        "difference": observed,
        "low": float(low),
        "high": float(high),
        "draws": draws,
        "permutation_p": (extreme + 1) / (draws + 1),
        "mc_interval": wilson(extreme, draws),
        "bootstrap_se": float(np.std(boot, ddof=1)) if draws > 1 else None,
    }


def simulate(
    n: int,
    p0: float,
    p1: float,
    trials: int,
    draws: int,
    rng: np.random.Generator,
    alpha: float = 0.05,
) -> dict[str, Any]:
    """Binomial counts give exact bootstrap law for 0/1 units.

    Conditional on total events, the fixed-count randomization distribution of
    treated events is hypergeometric. Both shortcuts avoid row-sized replicas.
    """
    c = rng.binomial(n, p0, (trials, 1))
    t = rng.binomial(n, p1, (trials, 1))
    shape = (trials, draws)
    boot = rng.binomial(n, t / n, shape) - rng.binomial(n, c / n, shape)
    low, high = np.quantile(boot, [alpha / 2, 1 - alpha / 2], axis=1)
    target = n * (p1 - p0)
    covered = int(np.sum((low <= target + 1e-12) & (high >= target - 1e-12)))
    events = c + t
    null = rng.hypergeometric(events, 2 * n - events, n, size=shape)
    extreme = np.sum(np.abs(2 * null - events) >= np.abs(t - c), axis=1)
    rejects = int(np.sum((1 + extreme) / (1 + draws) <= alpha))
    return {
        "n_per_arm": n,
        "p0": p0,
        "p1": p1,
        "coverage": covered / trials,
        "coverage_interval": wilson(covered, trials),
        "rejection": rejects / trials,
        "rejection_interval": wilson(rejects, trials),
        "mean_width": float(np.mean(high - low) / n),
    }
