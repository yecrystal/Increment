"""Repeated independent synthetic experiments and target-aligned references."""

from collections import defaultdict
from dataclasses import asdict, dataclass
from typing import Any

import numpy as np

from increment.causal.aipw import or_influence, pseudo_outcomes
from increment.causal.dml import residualize
from increment.causal.graph import review
from increment.causal.ipw import ipw, ipw_influence, overlap
from increment.causal.propensity import crossfit, design, scores
from increment.simulation.dgp import Binary, Float, generate


@dataclass(frozen=True)
class Config:
    version: str
    seed: int
    sample_sizes: list[int]
    repetitions: int
    folds: int
    reference_seed: int
    reference_n: int
    scenarios: list[str]
    min_ess_fraction: float
    min_support: float
    max_tail_fraction: float
    clip_sensitivity: float


@dataclass(frozen=True)
class Estimate:
    point: float
    se: float


def naive(t: Binary, y: Binary) -> Estimate:
    a, b = y[t == 1], y[t == 0]
    if min(len(a), len(b)) < 2:
        raise ValueError("Too few observations per arm")
    return Estimate(
        float(a.mean() - b.mean()),
        float(np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))),
    )


def summarize(runs: list[Estimate], truth: float) -> dict[str, float]:
    estimates = np.array([r.point for r in runs])
    errors = estimates - truth
    se = np.array([r.se for r in runs])
    coverage = float(np.mean(np.abs(errors) <= 1.96 * se))
    return {
        "truth": truth,
        "estimate": float(estimates.mean()),
        "bias": float(errors.mean()),
        "rmse": float(np.sqrt(np.mean(errors**2))),
        "coverage": coverage,
        "mean_se": float(se.mean()),
        "bias_mcse": float(errors.std(ddof=1) / np.sqrt(len(runs))),
        "coverage_mcse": float(np.sqrt(coverage * (1 - coverage) / len(runs))),
    }


def influence(point: float, psi: Float) -> Estimate:
    return Estimate(float(point), float(psi.std(ddof=1) / np.sqrt(len(psi))))


def calibration(t: Binary, e: Float) -> list[dict[str, float]]:
    bins = np.minimum((10 * e).astype(int), 9)
    table = []
    for i in range(10):
        mask = bins == i
        if mask.any():
            table.append(
                {
                    "decile": i,
                    "control": int(sum(t[mask] == 0)),
                    "treated": int(t[mask].sum()),
                    "predicted": float(e[mask].mean()),
                    "observed": float(t[mask].mean()),
                }
            )
    return table


def adjusted(
    x: Float, t: Binary, y: Binary, seed: int, sc: str, cfg: Config
) -> tuple[dict[str, Estimate], dict[str, float], Float]:
    """Use observed data only. Stop for unsupported designs."""
    curved = sc == "nonlinear"
    z = design(x, curved)
    if sc in ("hidden", "poor_overlap"):
        e, _ = scores(z, t, cfg.folds, seed)
        return {}, overlap(t, e, z[:, 1:], cfg.min_support), e

    pred = crossfit(x, t, y, cfg.folds, seed, curved)
    e, a, b = pred.e, pred.m0, pred.m1
    checks = overlap(t, e, z[:, 1:], cfg.min_support)
    if (
        checks["ess"] / len(t) < cfg.min_ess_fraction
        or checks["tail_fraction"] > cfg.max_tail_fraction
    ):
        raise ValueError("Insufficient overlap. Review the design.")
    checks["outcome_mse"] = float(np.mean((y - np.where(t, b, a)) ** 2))
    checks["outside_unit_interval"] = float(
        np.mean((a < 0) | (a > 1) | (b < 0) | (b > 1))
    )
    clipped = np.clip(e, cfg.clip_sensitivity, 1 - cfg.clip_sensitivity)
    checks["clipped_ipw"] = float(ipw(t, y, clipped).mean())
    pseudo = pseudo_outcomes(t, y, e, a, b)
    fits = {
        "IPW": influence(ipw(t, y, e).mean(), ipw_influence(t, y, e, z)),
        "g-computation": influence((b - a).mean(), or_influence(t, y, a, b, z)),
        "AIPW": influence(pseudo.mean(), pseudo),
        "DML": influence(*residualize(t, y, e, a, b, z)),
    }
    if curved:
        reduced = crossfit(x, t, y, cfg.folds, seed, False)
        for tag, p, q, r in [
            ("AIPW weak e", reduced.e, a, b),
            ("AIPW weak m", e, reduced.m0, reduced.m1),
            ("AIPW both weak", reduced.e, reduced.m0, reduced.m1),
        ]:
            pseudo = pseudo_outcomes(t, y, p, q, r)
            fits[tag] = influence(pseudo.mean(), pseudo)
        fits["DML both weak"] = influence(
            *residualize(t, y, reduced.e, reduced.m0, reduced.m1, z)
        )
    return fits, checks, e


def benchmark(cfg: Config) -> dict[str, Any]:
    identified = review()
    results = []
    references = []
    diagnostics = []
    bins = {}
    for index, sc in enumerate(cfg.scenarios):
        reference = generate(
            cfg.reference_n, cfg.reference_seed + index, sc, randomize=True
        )
        contrast = naive(reference.t, reference.y)
        references.append(
            {
                "scenario": sc,
                "n": cfg.reference_n,
                "truth": reference.ate,
                "estimate": contrast.point,
                "lower": contrast.point - 1.96 * contrast.se,
                "upper": contrast.point + 1.96 * contrast.se,
            }
        )
        for n in cfg.sample_sizes:
            runs: dict[str, list[Estimate]] = defaultdict(list)
            checks: dict[str, list[float]] = defaultdict(list)
            for rep in range(cfg.repetitions):
                seeds = np.random.SeedSequence(
                    [cfg.seed, index, n, rep]
                ).generate_state(2)
                s = generate(n, int(seeds[0]), sc)
                runs["naive"].append(naive(s.t, s.y))
                fits, metrics, e = adjusted(s.x, s.t, s.y, int(seeds[1]), sc, cfg)
                for name, fit in fits.items():
                    runs[name].append(fit)
                for name, value in metrics.items():
                    checks[name].append(value)
                if rep == 0 and n == max(cfg.sample_sizes):
                    bins[sc] = calibration(s.t, e)
            for estimator, values in runs.items():
                results.append(
                    {
                        "scenario": sc,
                        "estimator": estimator,
                        "n": n,
                        "repetitions": len(values),
                        **summarize(values, reference.ate),
                    }
                )
            diagnostics.append(
                {
                    "scenario": sc,
                    "n": n,
                    "blocked": sc in ("poor_overlap", "hidden"),
                    **{k: float(np.mean(v)) for k, v in checks.items()},
                }
            )
    return {
        "config": asdict(cfg),
        "identification": identified,
        "results": results,
        "reference": references,
        "overlap": diagnostics,
        "calibration": bins,
    }
