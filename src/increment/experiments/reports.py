"""Generate reviewable aggregate summaries from versioned experiment evidence."""

from typing import Any

from increment.ingestion import ARMS

Payload = dict[str, Any]


def _mc(rate: float, interval: list[float]) -> str:
    return f"{rate:.2%} [{interval[0]:.2%}, {interval[1]:.2%}]"


def _ci(row: Payload) -> str:
    scale = 100 if row["metric"] == "conversion" else 1
    return (
        f"{row['difference'] * scale:+.3f} "
        f"[{row['low'] * scale:+.3f}, {row['high'] * scale:+.3f}]"
    )


def power_report(data: Payload) -> list[str]:
    p = data["power"]
    nc, nt = p["welch_counts"]
    lines = [
        "# Prospective sample size",
        f"Assume {p['baseline']:.2%} baseline conversion and a "
        f"{100 * p['mde']:.2f} percentage point absolute minimum detectable increase. "
        f"At {p['power']:.0%} marginal power and two-sided α = {p['alpha']}, plan "
        f"**{p['n_control']:,} controls and {p['n_treatment']:,} per email arm**. "
        "A shared control and two equally allocated emails require "
        f"{p['n_control'] + 2 * p['n_treatment']:,} assignments. These are example "
        "assumptions independent of the historical sample.",
        "The design conservatively uses the first Holm threshold for each comparison "
        "in a family of two at 5%. This targets each contrast individually, with "
        "no guarantee of rejecting both. Use independent units and fixed follow-up. "
        "Replan if assignment is clustered. The CLI takes absolute probability units "
        "and a treatment/control allocation ratio.",
        "```sh\nuv run --locked python -m increment.experiments.power "
        f"--baseline {p['baseline']} --mde {p['mde']} --alpha {p['alpha']} "
        f"--power {p['power']} --ratio {p['ratio']}\n```",
        "## Power curve",
        "Inversion of statsmodels' two-sided normal approximation uses pooled null "
        "variance and separate alternative proportions. Check sparse settings by "
        "simulation before use.",
        "| Control N | Treatment N | Power |\n| ---: | ---: | ---: |\n"
        + "\n".join(
            f"| {r['n_control']:,} | {r['n_treatment']:,} | {r['power']:.3%} |"
            for r in p["curve"]
        ),
        "## Bernoulli simulation",
        f"Each scenario uses {p['simulations']:,} independent binomial count pairs at "
        "the designed sizes and a pooled two-sided z test. Brackets give Wilson 95% "
        "Monte Carlo intervals for the rejection probability.",
    ]
    for name, row in p["synthetic"].items():
        lines.append(
            f"- {name.title()} · {row['rejected']:,} rejections, "
            + _mc(row["rate"], row["mc_interval"])
        )
    lines.extend(
        [
            "The analytical target is approximate. Sampling error, discrete "
            "counts and the pooled test's estimated standard error can shift "
            "the simulated rate.",
            "## Separate continuous endpoint",
            f"For control and treatment SDs of {p['sd_control']} and "
            f"{p['sd_treatment']} and a mean increase of {p['mean_mde']} "
            f"in the same units, allow {nc:,} controls and {nt:,} treated "
            "units at the same alpha and power. This uses a noncentral t "
            "approximation with Welch–Satterthwaite degrees of freedom. "
            "Recheck assumptions if spending has a large zero mass.",
        ]
    )
    return lines


def diagnostic_report(data: Payload) -> list[str]:
    d = data["diagnostics"]
    lines = [
        "# Assignment checks",
        f"**{data['n']:,} confirmatory records passed the release checks.** "
        "The [publisher's nominal equal thirds](../docs/data_sources.md) are the "
        f"reference for the {d['srm_method']} test of sample ratio mismatch "
        f"(p = {d['srm_p']:.5f}, review threshold {data['settings']['srm_alpha']}). "
        "A split-level check does not establish the original randomization process.",
        "| Assignment | N | Incomplete | Exposure N |\n| --- | ---: | ---: | ---: |\n"
        + "\n".join(
            f"| {arm} | {d['counts'][arm]:,} | {d['missing_by_arm'][arm]} | "
            f"{d['exposure'][arm]['known']} |"
            for arm in ARMS
        ),
        "No exclusions. The ordinal keys are distinct. The source lacks identifiers "
        "for repeated customers or linked households. Exposure differences cannot "
        "be assessed and never determine eligibility.",
        "## Baseline means and standardized differences",
        f"Maximum absolute SMD {d['max_abs_smd']:.4f}. Compare each email with no "
        "email using the root mean of the two sample variances as denominator. "
        "Indicators show shares. Undefined SMDs use a dash. An absolute value of "
        f"{data['settings']['smd_review']} or more blocks inference pending review.",
        "| Baseline | No email | Men's | Women's | Men's SMD | Women's SMD |\n"
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for r in d["balance"]:
        cells = [r["feature"]] + [
            f"{v:.4f}" if v is not None else "—" for v in r["means"] + r["smd"]
        ]
        lines[-1] += "\n| " + " | ".join(cells) + " |"
    lines.extend(
        [
            "## Synthetic assignment check",
            "A synthetic demo hashes a version, salt and unit key with SHA-256. "
            "Private token and arm logs are under `artifacts/assignment_demo.json`. "
            "The observed synthetic counts are "
            + ", ".join(f"{k} {v}" for k, v in sorted(data["assignment_demo"].items()))
            + ". Historical assignments are preserved.",
        ]
    )
    return lines


def ab_report(data: Payload) -> list[str]:
    lines = [
        "# Two-week intention-to-treat results",
        "The historical comparison uses all assigned records from the confirmatory "
        "sample after [diagnostics](diagnostics.md). Men's versus no email is primary. "
        "Women's versus no email is secondary. Both comparisons share the control.",
        "| Assignment | N | Purchases | Conversion | Mean spend ($) |\n"
        "| --- | ---: | ---: | ---: | ---: |\n"
        + "\n".join(
            f"| {a['arm']} | {a['n']:,} | {a['conversions']} | "
            f"{a['conversion']:.3%} | {a['spend']:.3f} |"
            for a in data["arms"]
        ),
        "Differences subtract no email. Conversion uses percentage points and "
        "Newcombe 95% intervals. Spend per assignment includes zeros and uses "
        "Welch intervals in dollars. Relative changes divide by the control mean. "
        "Intervals are marginal. Holm correction applies to the two conversion "
        "tests only. Spend comparisons are descriptive.",
        "| Email | Outcome | Difference [95% CI] | Relative | Method | p | Holm p |\n"
        "| --- | --- | ---: | ---: | --- | ---: | ---: |",
    ]
    for r in data["effects"]:
        holm = "—" if r["holm_p"] is None else f"{r['holm_p']:.6g}"
        rel = "undefined" if r["relative"] is None else f"{r['relative']:+.1%}"
        lines[-1] += f"\n| {r['arm']} | {r['metric']} | {_ci(r)} | {rel} | " + (
            f"{r['method']} | {r['p']:.6g} | {holm} |"
        )
    primary = data["effects"][0]
    lines.append(
        f"The primary point estimate corresponds to "
        f"{primary['difference'] * 1000:+.1f} purchases per 1,000 assigned records "
        "relative to no email. Interpreting the contrast as an assignment effect "
        "requires the published randomization, independent records, consistent "
        "follow-up and no interference. It does not establish future profit, a direct "
        "comparison of emails or an effect among openers. The low control rate "
        "magnifies relative changes."
    )
    lines.append(
        "The [frozen protocol](../docs/experiment_protocol.md) uses "
        "two-sided pooled z tests unless an expected cell is below five, in which "
        "case it specifies a two-sided Fisher test."
    )
    return lines


def uncertainty_report(data: Payload) -> list[str]:
    cfg = data["settings"]["resampling"]
    r = cfg["replicates"]
    lines = [
        "# Uncertainty checks",
        f"Each historical comparison uses {r:,} independent-unit draws within each "
        "arm for percentile intervals. The separate two-sided permutation test "
        "shuffles labels between the compared arms at fixed counts under a sharp "
        "null of no unit effect. Exchangeability is assumed because blocking and "
        "household structure are unknown. These simulated p-values are supplementary.",
        "Conversion differences use percentage points and spend uses dollars. "
        "Bootstrap and analytical intervals are marginal 95%. The permutation "
        "estimate adds one to exceedances and draws. Its brackets show Wilson 95% "
        "Monte Carlo uncertainty on the underlying tail probability. Bootstrap "
        f"tail probability MC standard error near 2.5% is "
        f"{(0.025 * 0.975 / r) ** 0.5:.4f}.",
        "| Campaign | Metric | Analytical | Percentile bootstrap | Permutation p |\n"
        "| --- | --- | ---: | ---: | ---: |",
    ]
    for row, ref in zip(data["resampling"], data["effects"], strict=True):
        lo, hi = row["mc_interval"]
        lines[-1] += (
            f"\n| {row['arm']} | {row['metric']} | {_ci(ref)} | {_ci(row)} | "
            f"{row['permutation_p']:.5f} [{lo:.5f}, {hi:.5f}] |"
        )
    lines.extend(
        [
            "Rare conversions make the bootstrap discrete. A few large "
            "spend values can shift percentile limits asymmetrically relative "
            "to symmetric Welch limits. Both assume independent records.",
            "## Synthetic Bernoulli trials",
            f"{cfg['simulation_trials']} trials per row use {cfg['simulation_draws']} "
            "resamples each. Binomial counts implement within-arm bootstrap draws and "
            "hypergeometric counts implement label permutations. Widths are in pp. "
            "Brackets are Wilson 95% Monte Carlo intervals across trials. Rejection "
            "at equal probabilities estimates Type I error. Discrete ties can make "
            "the small-sample test conservative.",
            "| N per arm | Control | Email | Coverage | Width | Rejection at 5% |\n"
            "| ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    for s in data["synthetic"]["resampling"]:
        lines[-1] += (
            f"\n| {s['n_per_arm']} | {s['p0']:.1%} | {s['p1']:.1%} | "
            f"{_mc(s['coverage'], s['coverage_interval'])} | "
            f"{100 * s['mean_width']:.2f} | "
            f"{_mc(s['rejection'], s['rejection_interval'])} |"
        )
    return lines


def precision_report(data: Payload) -> list[str]:
    cfg = data["settings"]["adjustment"]
    lines = [
        "# Precision and baseline adjustment",
        "The [unadjusted prespecified tests](ab_results.md) remain primary. "
        "This supplemental design was set after training EDA and before the "
        "confirmatory sample was opened. For each pair, CUPED subtracts "
        "θ × (history − pooled mean history) from the outcome, where θ is the "
        "pooled covariance divided by history variance. The prespecified linear "
        "regression interacts assignment with centered prior spend and recency. "
        "Only pre-campaign fields enter either adjustment. No learned nuisance "
        "models or feature searches are used.",
        "All three rows per endpoint use marginal normal intervals with HC2 robust "
        "standard errors for a fixed covariate mix. Estimating the common CUPED slope "
        "is first-order negligible under random assignment. Conversion differences "
        "are in pp and spend differences in dollars. θ is per dollar in raw units. "
        "The variance ratio compares squared SEs against unadjusted ITT.",
        "| Email | Outcome | Estimator | Difference [95% CI] | θ | Variance ratio |\n"
        "| --- | --- | --- | ---: | ---: | ---: |",
    ]
    for r in data["adjustment"]:
        theta = "—" if r["theta"] is None else f"{r['theta']:.5g}"
        lines[-1] += (
            f"\n| {r['arm']} | {r['metric']} | {r['method']} | {_ci(r)} "
            f"| {theta} | {r['variance_ratio']:.5f} |"
        )
    change = 1 - data["adjustment"][1]["variance_ratio"]
    lines.extend(
        [
            f"Primary conversion variance reduction with CUPED is estimated at "
            f"{change:.3%}. This single-sample estimate gives little evidence of a "
            "practically useful precision gain. It is neither conversion lift nor "
            "a demonstrated reduction in campaign costs.",
            "## Synthetic randomized trials",
            f"Each setting averages {cfg['simulation_trials']} independent experiments "
            f"with {cfg['n_per_arm']} units per group. Independent standard normal "
            "features and noise give untreated outcomes ρX₁ + √(1−ρ²)ε. Add a "
            "constant effect to treated outcomes. Fixed balanced labels on independent "
            "draws are equivalent in law to complete randomization. CUPED uses X₁. "
            "OLS includes irrelevant X₂. Bias parentheses show Monte Carlo "
            "standard errors. Brackets show Wilson 95% intervals for coverage. "
            "Equivalent reduction is one minus the empirical variance ratio, "
            "assuming variance scales inversely with N and design conditions persist. "
            "Negative values represent losses.",
            "| ρ | Effect | Estimator | Bias (MCSE) | Variance | Coverage | Ratio "
            "| Reduction |\n| ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    for s in data["synthetic"]["adjustment"]:
        lines[-1] += (
            f"\n| {s['correlation']} | {s['effect']} | {s['method']} | "
            f"{s['bias']:+.4f} ({s['bias_mcse']:.4f}) | {s['variance']:.6f} | "
            f"{_mc(s['coverage'], s['coverage_interval'])} | "
            f"{s['variance_ratio']:.4f} | {s['equivalent_reduction']:.2%} |"
        )
    return lines


def render(data: Payload) -> dict[str, str]:
    reports = {
        "power": power_report,
        "diagnostics": diagnostic_report,
        "ab_results": ab_report,
        "uncertainty": uncertainty_report,
        "variance_reduction": precision_report,
    }
    reference = (
        f"Seed {data['seed']} · [Configuration](../configs/experiments.json) "
        "· [Aggregate evidence](experiments.json)"
    )
    return {
        key: "\n\n".join([*func(data), reference]) + "\n"
        for key, func in reports.items()
    }
