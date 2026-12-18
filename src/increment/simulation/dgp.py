"""Synthetic binary responses. Fitting code receives only X, T and observed Y."""

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

Float = NDArray[np.float64]
Binary = NDArray[np.int64]
SCENARIOS = (
    "randomized",
    "confounded",
    "nonlinear",
    "null",
    "rare",
    "hidden",
    "poor_overlap",
)


@dataclass(frozen=True)
class Simulation:
    x: Float
    t: Binary
    y: Binary
    tau: Float
    ate: float
    y0: Binary
    y1: Binary
    p0: Float
    p1: Float
    propensity: Float


def generate(
    n: int, seed: int, scenario: str = "randomized", *, randomize: bool = False
) -> Simulation:
    if n < 1 or scenario not in SCENARIOS:
        raise ValueError("Require positive n and a recognized synthetic scenario")
    rng = np.random.default_rng(seed)
    x = rng.uniform(-1, 1, (n, 3))
    a, b, c = x.T
    p0 = 0.38 + 0.10 * a - 0.07 * b + 0.04 * c
    tau = 0.04 + 0.10 * a - 0.05 * b
    ate = 0.04
    logit = 1.25 * a - 0.9 * b + 0.4 * c
    if scenario == "randomized":
        logit = np.zeros(n)
    elif scenario == "poor_overlap":
        logit *= 5
    elif scenario == "nonlinear":
        curved = a * a - 1 / 3
        logit = 2.0 * curved - 0.9 * b + 0.4 * c + 0.9 * a * b
        p0 = 0.38 + 0.105 * curved - 0.06 * b + 0.04 * c + 0.05 * a * b
        tau = 0.04 + 0.10 * a * b + 0.04 * c
    elif scenario == "hidden":
        u = rng.choice([-1.0, 1.0], n)
        logit += 1.5 * u
        p0 += 0.04 * u
    elif scenario == "null":
        tau = np.zeros(n)
        ate = 0.0
    elif scenario == "rare":
        p0 *= 0.1
        tau *= 0.1
        ate *= 0.1
    p1 = p0 + tau
    if np.any((p1 < 0) | (p1 > 1) | (p0 < 0) | (p0 > 1)):
        raise ValueError("Invalid potential-outcome probability")
    if randomize:
        logit = np.zeros(n)
    propensity = 1 / (1 + np.exp(-logit))
    t = rng.binomial(1, propensity).astype(np.int64)
    draw = rng.uniform(size=n)
    y0 = (draw < p0).astype(np.int64)
    y1 = (draw < p1).astype(np.int64)
    return Simulation(x, t, t * y1 + (1 - t) * y0, tau, ate, y0, y1, p0, p1, propensity)
