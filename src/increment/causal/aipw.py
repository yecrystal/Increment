"""Outcome regression and augmented inverse weighting."""

import numpy as np

from increment.causal.ipw import weights
from increment.simulation.dgp import Binary, Float


def pseudo_outcomes(t: Binary, y: Binary, e: Float, m0: Float, m1: Float) -> Float:
    residual = np.where(t == 1, y - m1, y - m0)
    return np.asarray(m1 - m0 + (2 * t - 1) * weights(t, e) * residual)


def or_influence(t: Binary, y: Binary, m0: Float, m1: Float, z: Float) -> Float:
    """Influence for OLS g-computation standardized over the empirical X."""
    psi = m1 - m0
    psi -= psi.mean()
    for arm, m in enumerate((m0, m1)):
        keep = t == arm
        z_arm = z[keep]
        direction = np.linalg.solve(z_arm.T @ z_arm, z.sum(axis=0))
        psi[keep] += (2 * arm - 1) * (z_arm @ direction) * (y[keep] - m[keep])
    return psi
