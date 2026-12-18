"""Cross-fitting over disjoint unit indices with fixed feature bases."""

from dataclasses import dataclass

import numpy as np

from increment.simulation.dgp import Binary, Float


@dataclass(frozen=True)
class Predictions:
    e: Float
    m0: Float
    m1: Float
    fold: Binary


def design(x: Float, curved: bool) -> Float:
    if x.ndim != 2 or x.shape[1] != 3 or not np.isfinite(x).all():
        raise ValueError("Expected three finite pre-assignment covariates")
    z = np.column_stack((np.ones(len(x)), x))
    if curved:
        z = np.column_stack((z, x[:, 0] ** 2 - 1 / 3, x[:, 0] * x[:, 1]))
    return z


def logistic(z: Float, t: Binary, holdout: Float) -> Float:
    """Unpenalized logistic MLE with Newton steps in a low-dimensional basis."""
    beta = np.zeros(z.shape[1])
    for _ in range(40):
        q = 1 / (1 + np.exp(-np.clip(z @ beta, -35, 35)))
        information = z.T @ (z * (q * (1 - q))[:, None])
        step = np.linalg.solve(information, z.T @ (t - q))
        beta += step
        if np.max(np.abs(step)) < 1e-9:
            return np.asarray(1 / (1 + np.exp(-np.clip(holdout @ beta, -35, 35))))
    raise ValueError("Propensity fit failed to converge")


def scores(z: Float, t: Binary, folds: int, seed: int) -> tuple[Float, Binary]:
    n = len(z)
    if not 2 <= folds <= n or t.shape != (n,) or set(np.unique(t)) != {0, 1}:
        raise ValueError("Check folds and both assignment arms")
    labels = np.random.default_rng(seed).permutation(n) % folds
    e = np.empty(n)
    for fold in range(folds):
        test = labels == fold
        train = ~test
        if len(np.unique(t[train])) != 2:
            raise ValueError("Insufficient arm support")
        e[test] = logistic(z[train], t[train], z[test])
    return e, labels


def crossfit(
    x: Float, t: Binary, y: Binary, folds: int, seed: int, curved: bool = False
) -> Predictions:
    z = design(x, curved)
    n = len(z)
    if (
        not 2 <= folds <= n
        or t.shape != (n,)
        or y.shape != (n,)
        or not np.isin(t, [0, 1]).all()
        or not np.isin(y, [0, 1]).all()
    ):
        raise ValueError("Check folds, assignment and binary outcomes")
    e, labels = scores(z, t, folds, seed)
    m0, m1 = np.empty((2, n))
    for fold in range(folds):
        test = labels == fold
        train = ~test
        for group, out in enumerate((m0, m1)):
            arm = train & (t == group)
            if arm.sum() <= z.shape[1]:
                raise ValueError("Insufficient arm support in a training fold")
            beta, _, rank, _ = np.linalg.lstsq(z[arm], y[arm], rcond=None)
            if rank < z.shape[1]:
                raise ValueError("Singular outcome model")
            out[test] = z[test] @ beta
    return Predictions(e, m0, m1, labels)
