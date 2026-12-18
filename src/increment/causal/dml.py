"""Partialling out treatment interactions for a heterogeneous binary effect."""

import numpy as np

from increment.simulation.dgp import Binary, Float


def residualize(
    t: Binary, y: Binary, e: Float, m0: Float, m1: Float, basis: Float
) -> tuple[float, Float]:
    """ATE and influence under a correctly spanned conditional effect."""
    q = (t - e)[:, None] * basis
    residual = y - ((1 - e) * m0 + e * m1)
    beta, _, rank, _ = np.linalg.lstsq(q, residual, rcond=None)
    if rank != basis.shape[1]:
        raise ValueError("Residualized treatment has insufficient support")
    tau = basis @ beta
    direction = np.linalg.solve(q.T @ q, basis.sum(axis=0))
    influence = tau - tau.mean() + (q @ direction) * (residual - q @ beta)
    return float(tau.mean()), influence
