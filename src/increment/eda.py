"""Descriptive statistics on the frozen training export only."""

from decimal import Decimal
from math import sqrt
from pathlib import Path
from statistics import NormalDist
from typing import NamedTuple

import duckdb

from increment.ingestion import ARMS, BASELINE
from increment.splits import training_export

Z = NormalDist().inv_cdf(0.975)


class Arm(NamedTuple):
    assignment: str
    n: int
    visits: int
    purchases: int
    dollars: Decimal
    zeros: int
    spend_se: float
    p99: Decimal
    maximum: Decimal
    visit_rate: float
    conversion_rate: float
    mean_spend: float


def summaries(db: duckdb.DuckDBPyConnection, sql: str) -> dict[str, Arm]:
    rows = [Arm(*r) for r in db.execute(sql).fetchall()]
    totals = db.execute("""
        SELECT count(*), count(DISTINCT unit_id),
               count(*) FILTER (WHERE visit), count(*) FILTER (WHERE conversion),
               sum(spend), count(*) FILTER (WHERE spend=0)
        FROM training
    """).fetchall()[0]
    n = sum(r.n for r in rows)
    reconciled = (
        n,
        n,
        sum(r.visits for r in rows),
        sum(r.purchases for r in rows),
        sum(r.dollars for r in rows),
        sum(r.zeros for r in rows),
    )
    if (
        totals != reconciled
        or len(rows) != 3
        or {r.assignment for r in rows} != set(ARMS)
        or any(r.n < 2 for r in rows)
    ):
        raise ValueError("Arm, unit or numerator mismatch")
    return {r.assignment: r for r in rows}


def wilson(k: int, n: int) -> tuple[float, float]:
    if n <= 0 or not 0 <= k <= n:
        raise ValueError("Invalid binomial counts")
    p = k / n
    center = p + Z**2 / (2 * n)
    delta = Z * sqrt(p * (1 - p) / n + Z**2 / (4 * n * n))
    scale = 1 + Z**2 / n
    return max(0.0, (center - delta) / scale), min(1.0, (center + delta) / scale)


def rate(k: int, n: int) -> str:
    lo, hi = wilson(k, n)
    return f"{k:,} · {k / n:.2%} [{lo:.2%}, {hi:.2%}]"


def lift(value: float, reference: float, scale: int) -> str:
    delta = value - reference
    relative = f"{delta / reference:+.1%}" if reference else "undefined"
    return f"{scale * delta:+.3f} ({relative})"


def smd(mean: float, var: float, control: float, control_var: float) -> float | None:
    pooled = sqrt((var + control_var) / 2)
    return (mean - control) / pooled if pooled else None


def balance(db: duckdb.DuckDBPyConnection) -> list[str]:
    lines = []
    for name in BASELINE:
        numeric = name in ("history", "recency")
        levels = (
            [None]
            if numeric
            else [
                row[0]
                for row in db.execute(
                    f"SELECT DISTINCT {name} FROM training ORDER BY 1"
                ).fetchall()
            ]
        )
        for level in levels:
            expr = name if numeric else f"({name}=?)"
            values = db.execute(
                f"""
                WITH x AS (SELECT assignment, {expr}::DOUBLE AS v FROM training)
                SELECT assignment, avg(v), var_samp(v), sum(v)
                FROM x GROUP BY assignment
                """,
                [] if numeric else [level],
            ).fetchall()
            stats = {arm: (mean, var, total) for arm, mean, var, total in values}
            label = name if numeric else f"{name} = {level}"
            cells = [label]
            for arm in ARMS:
                mean, var, total = stats[arm]
                cells.append(
                    f"{mean:,.2f}" if numeric else f"{int(total):,} ({mean:.1%})"
                )
            for arm in ARMS[1:]:
                score = smd(*stats[arm][:2], *stats[ARMS[0]][:2])
                cells.append(
                    "undefined"
                    if score is None
                    else f"{score:+.3f}" + (" ⚠" if abs(score) >= 0.10 else "")
                )
            lines.append("| " + " | ".join(cells) + " |")
    return lines


def render(root: Path) -> str:
    export = training_export(root)
    with duckdb.connect() as db:
        db.execute("SET threads=1")
        db.read_parquet(str(export)).create_view("training")
        fields = (*BASELINE, "assignment", "visit", "conversion", "spend")
        missing = " OR ".join(f"{x} IS NULL" for x in fields)
        n, nulls, p99, maximum = db.execute(f"""
            SELECT count(*),count(*) FILTER (WHERE {missing}),
                   quantile_cont(spend,0.99),max(spend) FROM training
        """).fetchall()[0]
        if n != 25600 or nulls:
            raise ValueError("Training count or completeness failed")
        results = summaries(db, (root / "database/queries/metrics.sql").read_text())
        profiles = balance(db)
    control = results[ARMS[0]]
    zeros = sum(r.zeros for r in results.values())
    purchases = sum(r.purchases for r in results.values())
    lines = [
        "# Hillstrom · training data profile",
        "",
        f"**Exploratory historical summary · {n:,} assigned records.** "
        "Each arm uses all its assigned records over two weeks. "
        "The remaining validation, confirmatory and policy samples are excluded.",
        "",
        f"Only {purchases:,} records ({purchases / n:.2%}) show a purchase. "
        f"Spend is zero for {zeros:,} ({zeros / n:.2%}). "
        f"The 99th percentile is ${p99:,.2f} and the maximum is ${maximum:,.2f}. "
        f"Required fields are missing in {nulls} records. "
        "Keep zeros and high values in the denominator. "
        "Exposure is unavailable for everyone.",
        "",
        "## Assigned-arm metrics",
        "",
        "Event counts and rates include Wilson 95% intervals. "
        "Dollar means show approximate 95% normal intervals. "
        "Sparse, skewed spending limits this approximation.",
        "",
        "| Assigned campaign | N | Purchases · conversion | Visits · visit rate "
        "| Total spend | Spend per assigned record |",
        "| --- | ---: | --- | --- | ---: | --- |",
    ]
    for arm in ARMS:
        r = results[arm]
        margin = Z * r.spend_se
        lines.append(
            f"| {arm} | {r.n:,} | {rate(r.purchases, r.n)} | "
            f"{rate(r.visits, r.n)} | ${r.dollars:,.2f} | ${r.mean_spend:.3f} "
            f"[{r.mean_spend - margin:.3f}, {r.mean_spend + margin:.3f}] |"
        )
    lines.extend(
        [
            "",
            "## Descriptive differences from no email",
            "",
            "Absolute differences appear first, followed by relative differences. "
            "These training contrasts have no confirmatory interpretation. "
            "Arm intervals above do not quantify uncertainty in a difference.",
            "",
            "| Campaign | Conversion (pp) | Visit (pp) | Spend ($) "
            "| Zero spend N | Spend p99 ($) | Maximum ($) |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    for arm in ARMS:
        r = results[arm]
        diffs = (
            [
                lift(r.conversion_rate, control.conversion_rate, 100),
                lift(r.visit_rate, control.visit_rate, 100),
                lift(r.mean_spend, control.mean_spend, 1),
            ]
            if arm != ARMS[0]
            else ["—"] * 3
        )
        lines.append(
            f"| {arm} | "
            + " | ".join(diffs)
            + f" | {r.zeros:,} | {r.p99:.2f} | {r.maximum:.2f} |"
        )
    lines.extend(
        [
            "",
            "## Pre-assignment balance",
            "",
            "Cells show means or subgroup counts with within-arm shares. "
            "Signed standardized mean differences (SMDs) use pooled sample variance "
            "against no email. Flag |SMD| ≥ 0.10 for review. "
            "Each category has its own indicator. Preserve source spelling.",
            "",
            "| Baseline | No email | Men's | Women's | Men's SMD | Women's SMD |",
            "| --- | ---: | ---: | ---: | ---: | ---: |",
            *profiles,
            "",
            "## Interpretation limits",
            "",
            "Counts, numerators, zeros and spend reconcile to the training export. "
            "The source covers prior-year buyers in one historical campaign. "
            "Record IDs cannot establish independence across customers or households. "
            "Balance alone cannot verify randomization. Avoid causal or targeting "
            "conclusions from these descriptive comparisons.",
            "",
            "Rebuild with `make eda` after [setup](../README.md). "
            "See the [frozen protocol](../docs/experiment_protocol.md), "
            "[snapshot](../data/manifests/hillstrom.json) and "
            "[split lock](../data/manifests/hillstrom_split_v1.json).",
        ]
    )
    return "\n".join(lines) + "\n"
