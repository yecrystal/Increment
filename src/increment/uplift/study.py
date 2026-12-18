"""Train on development units and bind model selection before test access."""

import json
import pickle
from dataclasses import dataclass
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from increment.ingestion import BASELINE
from increment.samples import load_sample
from increment.simulation.dgp import generate
from increment.splits import LOCK, digest
from increment.uplift.evaluate import (
    Row,
    Trial,
    calibration,
    compare,
    draws,
    interval,
    metrics,
)
from increment.uplift.forest import fit_forest, forest_scores
from increment.uplift.meta_learners import Array, Index, Learners

CONFIG = "configs/targeting.json"
FREEZE = "experiments/uplift/freeze.json"
PRIVATE = "models/targeting-v1"


def population(root: Path, part: str, config: Row) -> pd.DataFrame:
    frame = load_sample(root, part)
    return frame.loc[frame.assignment.isin(config["contrast"])].copy()


def observed(frame: pd.DataFrame, config: Row) -> tuple[Index, Array, Array]:
    return (
        frame.unit_id.to_numpy(dtype=np.int64),
        (frame.assignment == config["contrast"][0]).to_numpy(dtype=float),
        frame.conversion.to_numpy(dtype=float),
    )


def counts(t: Array) -> Row:
    return dict(n=len(t), n_treated=int(t.sum()), n_control=int(len(t) - t.sum()))


@dataclass
class Candidates:
    encoder: Any
    learners: Learners
    forests: dict[int, Any]

    def predict(self, frame: pd.DataFrame) -> dict[str, Array]:
        x = self.encoder.transform(frame[list(BASELINE)])
        scores = self.learners.scores(x)
        for leaf, model in self.forests.items():
            scores[f"forest_{leaf}"] = forest_scores(model, x)
        return scores


def train(frame: pd.DataFrame, config: Row) -> Candidates:
    _, t, y = observed(frame, config)
    encoder = ColumnTransformer(
        [
            (
                "numeric",
                StandardScaler(),
                ["recency", "history", "mens", "womens", "newbie"],
            ),
            (
                "categorical",
                OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                ["history_segment", "channel", "zip_code"],
            ),
        ]
    )
    x = encoder.fit_transform(frame[list(BASELINE)])
    models = Learners.fit(x, t, y)
    forests = {
        leaf: fit_forest(x, t, y, leaf, config["trees"], config["seed"])
        for leaf in config["forest_leaves"]
    }
    return Candidates(encoder, models, forests)


def synthetic(leaf: int, config: Row) -> list[Row]:
    a, b = (
        generate(n, config["seed"] + i, "randomized") for n, i in [(8000, 1), (4000, 2)]
    )
    t, y = a.t.astype(float), a.y.astype(float)
    scores = Learners.fit(a.x, t, y).scores(b.x)
    del scores["conversion"]
    model = fit_forest(a.x, t, y, leaf, config["trees"], config["seed"])
    scores["forest"] = forest_scores(model, b.x)
    return [
        dict(model=k, rmse=float(np.sqrt(np.mean((v - b.tau) ** 2))))
        for k, v in scores.items()
    ]


def definitions(root: Path) -> Row:
    return dict(
        hashes={
            k: digest(root / k)
            for k in (
                CONFIG,
                LOCK,
                "src/increment/uplift/study.py",
                "src/increment/uplift/evaluate.py",
                "src/increment/uplift/forest.py",
                "src/increment/uplift/meta_learners.py",
                "src/increment/policy/optimize.py",
            )
        },
        versions={k: version(k) for k in ("econml", "scikit-learn", "numpy", "pandas")},
    )


def fingerprint(scores: dict[str, Array]) -> str:
    # Round only the signature inputs to tolerate numerical library noise.
    return sha256(
        json.dumps(
            {k: v.round(8).tolist() for k, v in scores.items()},
            sort_keys=True,
            allow_nan=False,
        ).encode()
    ).hexdigest()


def fit(root: Path, config: Row) -> tuple[Candidates, Trial, Row]:
    a = population(root, "train", config)
    b = population(root, "validation", config)
    if set(a.unit_id) & set(b.unit_id):
        raise ValueError("Train and validation overlap")
    models = train(a, config)
    ids, t, y = observed(b, config)
    scores = models.predict(b)
    trial = Trial.create(scores, ids, t, y, config)
    calib = calibration(
        scores, trial.ranks, t, y, config["bins"], config["min_bin_arm"]
    )
    areas = metrics(trial.cumulative(np.ones(len(ids), dtype=np.int64))[0])
    qini, _ = draws(trial, config)
    leaf = max(models.forests, key=lambda j: (areas[f"forest_{j}"][1], j))
    best = max(("s", "t"), key=lambda k: areas[k][1])
    low, high = interval(qini[f"forest_{leaf}"] - qini[best])
    summary = dict(
        train=counts(observed(a, config)[1]),
        validation_counts=counts(t),
        validation=[dict(model=k, auuc=v[0], qini=v[1]) for k, v in areas.items()],
        validation_calibration=calib,
        leaf=leaf,
        best_simple=best,
        selected="forest" if low > 0 else best,
        forest_difference_ci=[low, high],
    )
    return models, trial, summary


def write_json(path: Path, data: Row) -> None:
    path.write_text(json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n")


def freeze(root: Path) -> Row:
    path = root / FREEZE
    config = json.loads((root / CONFIG).read_text())
    models, trial, summary = fit(root, config)
    lock = dict(
        **definitions(root),
        signature=fingerprint(trial.scores),
        selected=summary["selected"],
        leaf=summary["leaf"],
    )
    if path.exists() and json.loads(path.read_text()) != lock:
        raise ValueError("Frozen decision differs. Do not reuse the policy sample.")
    folder = root / PRIVATE
    folder.mkdir(parents=True, exist_ok=True, mode=0o700)
    # Archive only. No executable serialized input is loaded by evaluation.
    (folder / "candidates.pkl").write_bytes(pickle.dumps(models))
    np.savez_compressed(
        folder / "validation.npz",
        names=list(trial.scores),
        scores=np.array(list(trial.scores.values())),
    )
    summary["synthetic"] = synthetic(summary["leaf"], config)
    write_json(folder / "validation.json", summary)
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("x") as f:
            f.write(json.dumps(lock, indent=2, sort_keys=True) + "\n")
    return summary


def evaluate(root: Path) -> Row:
    lock = json.loads((root / FREEZE).read_text())
    if any(lock[k] != v for k, v in definitions(root).items()):
        raise ValueError("Changed policy rules or environment")
    config = json.loads((root / CONFIG).read_text())
    # Refit deterministically on training only and compare validation signature.
    models, trial, summary = fit(root, config)
    if lock["signature"] != fingerprint(trial.scores) or any(
        summary[k] != lock[k] for k in ("selected", "leaf")
    ):
        raise ValueError("Model replay differs from frozen decisions")
    summary["synthetic"] = synthetic(summary["leaf"], config)
    frame = population(root, "policy_test", config)
    ids, t, y = observed(frame, config)
    scores = models.predict(frame)
    scores["forest"] = scores[f"forest_{summary['leaf']}"]
    scores = {k: scores[k] for k in ("conversion", "s", "t", "forest")}
    held = Trial.create(scores, ids, t, y, config)
    folder = root / PRIVATE
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    np.savez_compressed(
        folder / "held.npz", names=list(scores), scores=np.array(list(scores.values()))
    )
    return dict(
        **summary,
        **counts(t),
        value=config["value"],
        coverage=config["coverage"],
        cost=config["cost"],
        freeze_sha256=digest(root / FREEZE),
        calibration=calibration(
            scores, held.ranks, t, y, config["bins"], config["min_bin_arm"]
        ),
        **compare(held, config, summary["selected"]),
    )
