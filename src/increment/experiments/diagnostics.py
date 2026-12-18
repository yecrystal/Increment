"""Randomization and quality checks before releasing any confirmatory comparison."""

import json
from collections.abc import Sequence
from hashlib import sha256
from math import isclose
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import binomtest, chisquare

from increment.eda import smd
from increment.ingestion import ARMS, BASELINE


def _probabilities(weights: Sequence[float]) -> np.ndarray[Any, Any]:
    w = np.asarray(weights, dtype=float)
    if w.ndim != 1 or w.size < 2 or not np.all(np.isfinite(w)) or np.any(w <= 0):
        raise ValueError("Expected positive finite allocation weights")
    return np.asarray(w / w.sum())


def assign(
    ids: Sequence[str], salt: str, version: str, weights: Sequence[float], log: Path
) -> list[str]:
    """Hash only synthetic/prospective IDs and write private allocation metadata."""
    if len(weights) != len(ARMS) or not salt or not version or not ids:
        raise ValueError("Provide version, salt, IDs and three weights")
    if len(ids) != len(set(ids)) or not all(ids):
        raise ValueError("Missing or duplicate unit ID")
    cutoffs = np.cumsum(_probabilities(weights))[:-1]
    entries = []
    for unit in ids:
        token = sha256(json.dumps([version, salt, unit]).encode()).hexdigest()
        u = int(token[:16], 16) / 2**64
        entries.append(
            {
                "token": token,
                "arm": ARMS[int(np.searchsorted(cutoffs, u, side="right"))],
            }
        )
    details = {
        "version": version,
        "salt": salt,
        "weights": list(weights),
        "log": entries,
    }
    payload = json.dumps(details, sort_keys=True)
    log.parent.mkdir(parents=True, exist_ok=True)
    if log.exists():
        if log.read_text() != payload:
            raise ValueError("Assignment log differs from requested design")
    else:
        with log.open("x") as stream:
            stream.write(payload)
    return [e["arm"] for e in entries]


def srm(
    counts: Sequence[int], weights: Sequence[float] | None, seed: int = 0
) -> tuple[str, float | None]:
    if weights is None:
        return "Unavailable", None
    probabilities = _probabilities(weights)
    n = sum(counts)
    if len(counts) != len(weights) or n <= 0 or min(counts) < 0:
        raise ValueError("Invalid arm counts")
    expected = n * probabilities
    if expected.min() >= 5:
        return "Pearson chi-square", float(chisquare(counts, expected).pvalue)
    if len(counts) == 2:
        return "Exact binomial", float(binomtest(counts[0], n, probabilities[0]).pvalue)
    draws = np.random.default_rng(seed).multinomial(n, probabilities, size=49999)
    observed = np.sum((counts - expected) ** 2 / expected)
    simulated = np.sum((draws - expected) ** 2 / expected, axis=1)
    p = (1 + np.count_nonzero(simulated >= observed - 1e-10)) / 50000
    return "Monte Carlo multinomial (49,999)", float(p)


def diagnose(
    data: pd.DataFrame,
    weights: Sequence[float] | None,
    seed: int,
    srm_alpha: float = 0.01,
    smd_review: float = 0.1,
) -> dict[str, Any]:
    if not 0 < srm_alpha < 1 or smd_review <= 0:
        raise ValueError("Invalid diagnostic cutoffs")
    if data.unit_id.isna().any() or data.unit_id.duplicated().any():
        raise ValueError("Missing or duplicate assignment unit")
    if set(data.assignment) != set(ARMS):
        raise ValueError("Unexpected or missing arm")
    counts = {arm: int((data.assignment == arm).sum()) for arm in ARMS}
    if min(counts.values()) < 2:
        raise ValueError("Insufficient arm support")
    method, p = srm(list(counts.values()), weights, seed)
    required = [*BASELINE, "visit", "conversion", "spend"]
    missing = {
        arm: int(data.loc[data.assignment == arm, required].isna().any(axis=1).sum())
        for arm in ARMS
    }
    exposure = {}
    for arm in ARMS:
        seen = data.loc[data.assignment == arm, "exposure"].dropna()
        exposure[arm] = {
            "known": len(seen),
            "exposed": int(seen.sum()) if len(seen) else None,
        }
    issues = []
    if p is not None and p < srm_alpha:
        issues.append("SRM")
    if sum(missing.values()):
        issues.append("Missing fields")
    if (
        not data.conversion.dropna().isin([0, 1]).all()
        or not np.isfinite(data.spend.dropna().astype(float)).all()
        or (data.spend.dropna() < 0).any()
    ):
        issues.append("Invalid outcome")
    table = []
    maximum = 0.0
    if not sum(missing.values()):
        for key in BASELINE:
            field = data[key]
            features = (
                {key: field.astype(float)}
                if key in ("history", "recency")
                else {
                    f"{key} = {value}": (field == value).astype(float)
                    for value in sorted(field.unique())
                }
            )
            for name, values in features.items():
                grouped = [values[data.assignment == arm] for arm in ARMS]
                means = [float(g.mean()) for g in grouped]
                variances = [float(g.var(ddof=1)) for g in grouped]
                scores = []
                for i in (1, 2):
                    score = smd(means[i], variances[i], means[0], variances[0])
                    if score is None and not isclose(means[i], means[0]):
                        issues.append("No shared support")
                    if score is not None:
                        maximum = max(maximum, abs(score))
                    scores.append(score)
                table.append({"feature": name, "means": means, "smd": scores})
        if maximum >= smd_review:
            issues.append("Review covariate imbalance")
    return {
        "counts": counts,
        "srm_method": method,
        "srm_p": p,
        "max_abs_smd": maximum,
        "missing": sum(missing.values()),
        "missing_by_arm": missing,
        "exposure": exposure,
        "balance": table,
        "issues": issues,
        "passed": not issues,
    }
