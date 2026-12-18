"""Aggregate reports. No refits, model selection or private rows."""

from pathlib import Path

from increment.uplift.evaluate import Row


def band(r: Row, k: str, scale: float = 1) -> str:
    return (
        f"{r[k] * scale:.5f} [{r[k + '_low'] * scale:.5f}, "
        f"{r[k + '_high'] * scale:.5f}]"
    )


def support(r: Row) -> str:
    return (
        f"{r['n']:,} records ({r['n_treated']:,} assigned men's email, "
        f"{r['n_control']:,} controls)"
    )


def write_reports(root: Path, d: Row) -> None:
    folder = root / "reports"
    names = {"s": "S-learner", "t": "T-learner", "forest": "causal forest"}

    def save(name: str, lines: list[str]) -> None:
        (folder / (name + ".md")).write_text(
            "\n".join(
                lines
                + [
                    "",
                    "[Frozen study](../experiments/uplift/README.md) · "
                    "[Aggregate results](targeting.json) · "
                    "[Source and limitations](../docs/data_sources.md)",
                    "",
                ]
            )
        )

    lo, hi = d["forest_difference_ci"]
    save(
        "heterogeneity",
        [
            "# Estimating heterogeneous conversion response",
            "",
            f"The training split contains {support(d['train'])}. "
            f"Validation contains {support(d['validation_counts'])}. "
            "Only the eight historical fields enter the encoder. Training estimates "
            "scales and category mappings. The conversion model ignores assignment. "
            "The S-learner includes assignment and its feature interactions. The "
            "T-learner fits one logistic regression per arm. Both subtract the "
            "predicted control probability from the predicted email probability.",
            "",
            "EconML CausalForestDML uses discrete treatment and outcome, three-fold "
            "logistic nuisance fits, 160 honest trees, minimum treatment variance "
            "fraction 0.25 and leaf sizes 80 or 200. The variance constraint applies "
            "to training and honest estimation leaves. Bound forest predictions to "
            "the feasible risk difference range from −1 to 1.",
            "",
            "## Validation ranking",
            "",
            "| Candidate | AUUC | Qini |",
            "| --- | ---: | ---: |",
            *[
                f"| {r['model']} | {r['auuc']:.6f} | {r['qini']:.6f} |"
                for r in d["validation"]
            ],
            "",
            f"The forest with minimum leaf size {d['leaf']} led among forests. "
            f"Validation Qini difference from {names[d['best_simple']]} had a paired "
            f"95% bootstrap interval of [{lo:.6f}, {hi:.6f}]. "
            "The forest needed a strictly positive lower endpoint to replace "
            f"the simpler learner. The frozen candidate is **{names[d['selected']]}**. "
            "Selection among several candidates used the same validation data. "
            "This heuristic interval does not adjust for selection or multiplicity. "
            "It cannot establish that the selected model improves targeting.",
            "",
            "## Independent synthetic exercise",
            "",
            "The randomized [generator](simulation_design.md) supplied 8,000 training "
            "and 4,000 independent scoring observations with seeds 239756 and 239757. "
            "RMSE compares predicted uplift with the true conditional probability "
            "difference. The historical forest leaf choice is reused for illustration.",
            "",
            "| Model | CATE RMSE (percentage points) |",
            "| --- | ---: |",
            *[f"| {r['model']} | {100 * r['rmse']:.3f} |" for r in d["synthetic"]],
            "",
            "One synthetic draw under a particular generator gives no guarantee of "
            "historical performance. See [calibration](uplift_benchmark.md) for group "
            "differences in the independent historical sample. A feature split "
            "cannot establish the causal effect of that feature.",
        ],
    )
    save(
        "uplift_benchmark",
        [
            "# Uplift ranking and calibration",
            "",
            f"Historical policy holdout · {support(d)}. "
            "Only men's email and no email qualify. Ranking and tie-breaking were "
            "frozen before accessing this sample. Negative values are retained.",
            "",
            "## Ordering",
            "",
            "For assignment T, conversion Y and conditional assignment probability "
            "e = 0.5, the inverse-weighted outcome is TY/e − (1−T)Y/(1−e). "
            "The gain curve sums this quantity over the first k ranked records and "
            "divides by all eligible records N. AUUC integrates gain over k/N using "
            "all ranks and the trapezoid rule. Qini integrates the gap from the "
            "random straight line connecting the origin to full coverage. "
            "Positive Qini means better average ordering than random in this sample. "
            "The JSON displays 101 points per curve.",
            "",
            "| Score | AUUC | Qini [95% interval] |",
            "| --- | ---: | ---: |",
            *[
                f"| {r['model']} | {r['auuc']:.6f} | {band(r, 'qini')} |"
                for r in d["ranking"]
            ],
            "",
            "All fitted rankings have Qini intervals spanning zero. The frozen "
            "S-learner ranks below random on its point estimate. The forest's "
            "positive point estimate cannot justify switching after test access.",
            "",
            "Intervals use the paired unit bootstrap described in "
            "[policy value](policy_value.md). They are pointwise summaries. "
            "The random Qini is zero by definition. Keep the validation choice "
            "regardless of these test rankings.",
            "",
            "## Calibration by predicted benefit",
            "",
            "Quintile 1 contains the highest scores. Each row compares mean "
            "predicted conversion difference with the observed treated minus "
            "control rate in that group. Require at least 100 per arm. "
            "Newcombe 95% intervals use two Wilson intervals and condition on "
            "the grouping. All effects below are in percentage points.",
            "",
            "| Model | Quintile | Treated | Control | Predicted | Observed [95%] |",
            "| --- | ---: | ---: | ---: | ---: | ---: |",
            *[
                f"| {r['model']} | {r['bin']} | {r['n_treated']} | {r['n_control']} "
                f"| {100 * r['predicted']:.3f} | {100 * r['observed']:.3f} "
                f"[{100 * r['low']:.3f}, {100 * r['high']:.3f}] |"
                for r in d["calibration"]
            ],
            "",
            "The frozen S-learner's lowest predicted quintile has a larger observed "
            "difference than its highest. This nonmonotonic pattern cautions against "
            "interpreting fitted scores as calibrated benefits.",
            "",
            "Sparse purchases make group estimates noisy. The groups differ by "
            "model. Subgroup intervals do not account for multiple comparisons "
            "or rank uncertainty. There is no historical individual effect label.",
        ],
    )
    selected = [
        r for r in d["policies"] if r["cap"] == d["coverage"] and r["cost"] == d["cost"]
    ]
    uplift = next(r for r in selected if r["model"] == "uplift")
    save(
        "policy_value",
        [
            "# Budget-constrained contact decisions",
            "",
            f"**Historical offline estimates · {support(d)}.** "
            "The scenario assumes a $50 value per conversion and $0.05 per "
            "contact with an illustrative 20% coverage cap. These amounts "
            "are assumed economics. Recorded spend is a separate endpoint. "
            "No campaign was deployed or profit realized here.",
            "",
            f"Rank by {names[d['selected']]} uplift. Send up to the floor of cap × N, "
            "excluding scores with nonpositive predicted net value. Random "
            "and conversion ranking use exactly the same count. Random is the "
            "expected value over uniform draws of that size. No contact sets "
            "the zero baseline. All contact is an unconstrained reference.",
            "",
            "| Rule | Contacts | Coverage | Incremental conversion (pp) [95%] "
            "| Net dollars per eligible [95%] |",
            "| --- | ---: | ---: | ---: | ---: |",
            *[
                f"| {r['model']} | {r['k']} | {r['coverage']:.2%} "
                f"| {band(r, 'gain', 100)} | {band(r, 'net')} |"
                for r in selected
            ],
            "",
            f"The uplift rule costs ${uplift['k'] * uplift['cost']:,.2f} "
            f"against a cap of ${int(d['n'] * d['coverage']) * d['cost']:,.2f}. "
            "Paired net differences per eligible record are "
            f"{band(uplift, 'net_vs_random')} "
            f"versus random and {band(uplift, 'net_vs_conversion')} versus conversion. "
            "An interval spanning zero leaves the direction uncertain.",
            "",
            "At this coverage, both paired intervals span zero. The point "
            "estimate exceeds random and trails conversion ranking. The data "
            "do not support adopting the uplift rule on evidence of superior net "
            "value. Seek independent validation before changing the contact policy.",
            "",
            "## Prespecified sensitivity grid",
            "",
            "Break-even cost per send equals assumed conversion value times "
            "estimated incremental conversions divided by contacts. It holds "
            "the indicated cohort fixed. A new price can change eligibility. "
            "A dash means no sends.",
            "",
            "| Cap | Cost | Uplift sends | Net dollars per eligible [95%] "
            "| Break-even dollars per send |",
            "| --- | ---: | ---: | ---: | ---: |",
            *[
                f"| {r['cap']:.0%} | {r['cost']:.2f} | {r['k']} | {band(r, 'net')} | "
                + ("—" if r["break_even"] is None else f"{r['break_even']:.3f}")
                + " |"
                for r in d["policies"]
                if r["model"] == "uplift"
            ],
            "",
            "## Estimation and uncertainty",
            "",
            "Incremental conversion versus no contact uses inverse-weighted "
            "[gain](uplift_benchmark.md) summed over selected records and divided "
            "by N. Net per eligible equals 50 × gain minus cost × coverage. "
            "Conditional assignment probability 0.5 follows from the published "
            "equal-thirds design after restricting to two arms. Deviations from "
            "that mechanism can bias these estimates.",
            "",
            "Resample whole records jointly for all rules 1,000 times with seed "
            "239814, keeping duplicate records adjacent in rank order and "
            "reapplying budget and positivity thresholds. Percentile 95% "
            "intervals condition on fitted models, chosen rules and assumed "
            "economics. They omit training and selection uncertainty and "
            "multiplicity corrections. Unobserved clustering could invalidate "
            "them. Never select a new scenario using this grid.",
            "",
            "The variable-cost solver uses exact integer-budget dynamic "
            "programming for small portfolios. Its test fixture reaches 220 "
            "net cents versus 160 using greedy net value per cent at a 50-cent "
            "budget. Historical contact costs were unavailable.",
        ],
    )
