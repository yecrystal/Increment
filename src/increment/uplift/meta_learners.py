"""Regularized binary response and conditional risk-difference models."""

from dataclasses import dataclass
from typing import Any

import numpy as np
from numpy.typing import NDArray
from sklearn.linear_model import LogisticRegression

Array = NDArray[np.float64]
Index = NDArray[np.int64]


def validate(x: Array, t: Array, y: Array) -> None:
    if (
        x.ndim != 2
        or not np.isfinite(x).all()
        or t.shape != y.shape
        or t.shape != (len(x),)
        or set(t) != {0, 1}
    ):
        raise ValueError("Expected finite features and aligned binary assignments")
    for a in (0, 1):
        if set(y[t == a]) != {0, 1}:
            raise ValueError("Both outcomes required within each arm")


def design(x: Array, t: Array) -> Array:
    return np.column_stack([x, t, t[:, None] * x])


def logistic(x: Array, y: Array) -> Any:
    return LogisticRegression(C=1.0, max_iter=1500, tol=1e-8).fit(x, y)


@dataclass
class Learners:
    conversion: Any
    pooled: Any
    untreated: Any
    treated: Any

    @classmethod
    def fit(cls, x: Array, t: Array, y: Array) -> "Learners":
        validate(x, t, y)
        return cls(
            logistic(x, y),
            logistic(design(x, t), y),
            logistic(x[t == 0], y[t == 0]),
            logistic(x[t == 1], y[t == 1]),
        )

    def scores(self, x: Array) -> dict[str, Array]:
        p = self.pooled.predict_proba
        return {
            "conversion": self.conversion.predict_proba(x)[:, 1],
            "s": p(design(x, np.ones(len(x))))[:, 1]
            - p(design(x, np.zeros(len(x))))[:, 1],
            "t": self.treated.predict_proba(x)[:, 1]
            - self.untreated.predict_proba(x)[:, 1],
        }
