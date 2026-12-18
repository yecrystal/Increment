"""Honest binary-treatment CausalForestDML with held-out effect scores."""

from typing import Any

import numpy as np
from sklearn.linear_model import LogisticRegression

from increment.uplift.meta_learners import Array, validate


def fit_forest(x: Array, t: Array, y: Array, leaf: int, trees: int, seed: int) -> Any:
    from econml.dml import CausalForestDML

    validate(x, t, y)
    model = CausalForestDML(
        model_y=LogisticRegression(max_iter=1500),
        model_t=LogisticRegression(max_iter=1500),
        discrete_treatment=True,
        discrete_outcome=True,
        cv=3,
        honest=True,
        min_samples_leaf=leaf,
        min_var_fraction_leaf=0.25,
        min_var_leaf_on_val=True,
        n_estimators=trees,
        random_state=seed,
        n_jobs=1,
        inference=False,
    )
    model.fit(y.astype(int), t.astype(int), X=x, inference=None)
    return model


def forest_scores(model: Any, x: Array) -> Array:
    return np.clip(np.asarray(model.effect(x), dtype=float).reshape(-1), -1.0, 1.0)
