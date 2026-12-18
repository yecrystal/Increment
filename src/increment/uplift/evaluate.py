"""IPW ranking curves and whole-unit paired bootstrap for frozen rules."""

from dataclasses import dataclass
from hashlib import sha256
from typing import Any

import numpy as np

from increment.eda import wilson
from increment.policy.optimize import slots
from increment.uplift.meta_learners import Array, Index

Row = dict[str, Any]


def transformed(t: Array, y: Array, e: float) -> Array:
    if (
        not 0 < e < 1
        or t.ndim != 1
        or t.shape != y.shape
        or set(t) != {0, 1}
        or not set(y) <= {0, 1}
    ):
        raise ValueError("Invalid propensity or binary outcome sample")
    return y * (t / e - (1 - t) / (1 - e))


def order(score: Array, ids: Index, seed: int) -> Index:
    if (
        score.shape != ids.shape
        or len(set(ids)) != len(ids)
        or not np.isfinite(score).all()
        or np.any(abs(score) > 1)
    ):
        raise ValueError("Expected one bounded score per unique unit")
    ties = [sha256(f"{seed}:{i}".encode()).hexdigest() for i in ids]
    return np.lexsort((ids, np.asarray(ties), -score))


def calibration(
    scores: dict[str, Array],
    ranks: dict[str, Index],
    t: Array,
    y: Array,
    bins: int,
    minimum: int,
) -> list[Row]:
    rows = []
    for name, rank in ranks.items():
        if name == "conversion":
            continue
        for i, chunk in enumerate(np.array_split(rank, bins), 1):
            a, b = (y[chunk][t[chunk] == arm] for arm in (1, 0))
            if min(len(a), len(b)) < minimum:
                raise ValueError("Insufficient calibration support")
            p, q = float(a.mean()), float(b.mean())
            l1, h1 = wilson(int(a.sum()), len(a))
            l0, h0 = wilson(int(b.sum()), len(b))
            rows.append(
                dict(
                    model=name,
                    bin=i,
                    n_treated=len(a),
                    n_control=len(b),
                    predicted=float(scores[name][chunk].mean()),
                    observed=p - q,
                    low=float(p - q - np.hypot(p - l1, h0 - q)),
                    high=float(p - q + np.hypot(h1 - p, q - l0)),
                )
            )
    return rows


@dataclass
class Trial:
    scores: dict[str, Array]
    ranks: dict[str, Index]
    z: Array

    @classmethod
    def create(
        cls, scores: dict[str, Array], ids: Index, t: Array, y: Array, config: Row
    ) -> "Trial":
        if len(ids) != len(t):
            raise ValueError("Score and assignment samples differ")
        return cls(
            scores,
            {k: order(v, ids, config["seed"]) for k, v in scores.items()},
            transformed(t, y, config["propensity"]),
        )

    def cumulative(self, counts: Index) -> tuple[dict[str, Array], dict[str, Index]]:
        """Keep duplicates adjacent in bootstrap samples. Recompute cap cutoffs."""
        n = len(self.z)
        ranked = {k: np.repeat(v, counts[v]) for k, v in self.ranks.items()}
        lines = {k: np.r_[0.0, np.cumsum(self.z[r]) / n] for k, r in ranked.items()}
        lines["random"] = np.linspace(0.0, self.z @ counts / n, n + 1)
        return lines, ranked


def metrics(lines: dict[str, Array]) -> dict[str, tuple[float, float]]:
    total = lines["random"][-1]
    areas = {"random": (float(total / 2), 0.0)}
    for name, v in lines.items():
        if name != "random":
            area = float(np.trapezoid(v, dx=1 / (len(v) - 1)))
            areas[name] = (area, float(area - total / 2))
    return areas


def curves(lines: dict[str, Array]) -> list[Row]:
    baseline = lines["random"]
    n = len(baseline) - 1
    grid = np.unique(np.linspace(0, n, 101, dtype=int))
    return [
        dict(
            model=k,
            coverage=float(i / n),
            gain=float(v[i]),
            qini=float(v[i] - baseline[i]),
        )
        for k, v in lines.items()
        for i in grid
    ]


def scenarios(
    lines: dict[str, Array], ranked_scores: Array, selected: str, config: Row
) -> list[Row]:
    n = len(ranked_scores)
    results = []
    value = config["value"]
    for cost in config["costs"]:
        for cap in config["caps"]:
            k = slots(ranked_scores, value, cost, cap)
            for model, count, gain in [
                ("random", k, lines["random"][k]),
                ("conversion", k, lines["conversion"][k]),
                ("uplift", k, lines[selected][k]),
                ("all", n, lines["random"][-1]),
                ("none", 0, 0.0),
            ]:
                fraction = count / n
                if model != "all" and fraction > cap:
                    raise ValueError("Budget violation")
                results.append(
                    dict(
                        model=model,
                        cap=cap,
                        cost=cost,
                        k=count,
                        coverage=fraction,
                        gain=float(gain),
                        net=float(value * gain - cost * fraction),
                        break_even=float(value * gain / fraction) if count else None,
                    )
                )
    return results


def draws(
    trial: Trial, config: Row, selected: str | None = None
) -> tuple[dict[str, Array], Array]:
    rng = np.random.default_rng(config["seed"] + 59)
    n = len(trial.z)
    reps = config["bootstrap"]
    integrals = {k: np.empty(reps) for k in (*trial.ranks, "random")}
    policies = []
    for i in range(reps):
        count = np.bincount(rng.integers(n, size=n), minlength=n)
        lines, ranked = trial.cumulative(count)
        for k, (_, qini) in metrics(lines).items():
            integrals[k][i] = qini
        if selected:
            rows = scenarios(
                lines, trial.scores[selected][ranked[selected]], selected, config
            )
            policies.append([[r["gain"], r["net"]] for r in rows])
    return integrals, np.array(policies)


def interval(values: Array) -> tuple[float, float]:
    lo, hi = np.quantile(values, [0.025, 0.975])
    return float(lo), float(hi)


def compare(trial: Trial, config: Row, selected: str) -> Row:
    lines, ranked = trial.cumulative(np.ones(len(trial.z), dtype=np.int64))
    qini_draws, sims = draws(trial, config, selected)
    ranking = []
    for model, (area, qini) in metrics(lines).items():
        lo, hi = interval(qini_draws[model])
        ranking.append(
            dict(model=model, auuc=area, qini=qini, qini_low=lo, qini_high=hi)
        )
    rows = scenarios(lines, trial.scores[selected][ranked[selected]], selected, config)
    for i, row in enumerate(rows):
        for j, key in enumerate(("gain", "net")):
            row[key + "_low"], row[key + "_high"] = interval(sims[:, i, j])
        if row["model"] == "uplift":
            for prior in ("random", "conversion"):
                peer = next(
                    k
                    for k, r in enumerate(rows)
                    if r["model"] == prior
                    and r["cap"] == row["cap"]
                    and r["cost"] == row["cost"]
                )
                key = "net_vs_" + prior
                row[key] = row["net"] - rows[peer]["net"]
                row[key + "_low"], row[key + "_high"] = interval(
                    sims[:, i, 1] - sims[:, peer, 1]
                )
    return dict(ranking=ranking, curves=curves(lines), policies=rows)
