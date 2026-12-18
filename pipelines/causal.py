"""Reproduce Phases 13–18 from synthetic data only."""

import json
from pathlib import Path
from typing import Any

import matplotlib
import yaml

from increment.causal.benchmark import Config, benchmark

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"


def distribution_plot(result: dict[str, Any]) -> None:
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    matplotlib.rcParams.update(
        {
            "svg.hashsalt": "increment-v1",
            "svg.fonttype": "none",
            "font.size": 9,
            "axes.spines.top": False,
            "axes.spines.right": False,
        }
    )
    fig, axes = plt.subplots(2, 3, figsize=(10, 5.6), layout="constrained")
    for i, name in enumerate(("confounded", "poor_overlap", "hidden")):
        bins = result["calibration"][name]
        top, bottom = axes[:, i]
        for arm, color, offset in [
            ("control", "#537495", -0.021),
            ("treated", "#057268", 0.021),
        ]:
            n = sum(b[arm] for b in bins)
            top.bar(
                [(b["decile"] + 0.5) / 10 + offset for b in bins],
                [b[arm] / n for b in bins],
                width=0.041,
                color=color,
                label=arm,
            )
        top.set_title(name.replace("_", " ").title(), fontweight="bold")
        bottom.plot([0, 1], [0, 1], color="#a0b1c2", linestyle="--")
        bottom.scatter(
            [b["predicted"] for b in bins],
            [b["observed"] for b in bins],
            s=[12 + 0.04 * (b["control"] + b["treated"]) for b in bins],
            color="#963e31",
        )
        for axis in (top, bottom):
            axis.set_xlim(0, 1)
            axis.set_axisbelow(True)
            axis.grid(axis="y", alpha=0.22)
        top.set_ylim(0, 0.78)
        bottom.set_ylim(-0.03, 1.03)
        bottom.set_xlabel("Out-of-fold propensity")
    axes[0, 0].set_ylabel("Share within arm")
    axes[1, 0].set_ylabel("Observed treated fraction")
    axes[0, 0].legend(loc="upper center", frameon=False, ncol=2)
    fig.savefig(REPORTS / "overlap.svg", metadata={"Date": None})
    plt.close(fig)
    svg = REPORTS / "overlap.svg"
    svg.write_text("".join(s.rstrip() + "\n" for s in svg.read_text().splitlines()))


def table(result: dict[str, Any], methods: tuple[str, ...]) -> str:
    lines = [
        "| Scenario | N | Method | Truth | Mean | Bias ± MCSE | "
        "RMSE | Mean SE | Coverage ± MCSE |",
        "| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for row in result["results"]:
        if row["estimator"] in methods:
            lines.append(
                (
                    "| {scenario} | {n:,} | {estimator} | {truth:.4f} | {estimate:.4f} "
                    "| {bias:+.4f} ± {bias_mcse:.4f} | {rmse:.4f} | {mean_se:.4f} "
                    "| {coverage:.1%} ± {coverage_mcse:.1%} |"
                ).format(**row)
            )
    return "\n".join(lines)


def write(result: dict[str, Any]) -> None:
    cfg = Config(**result["config"])
    footer = f"""
All effects use probability units. Each row summarizes {cfg.repetitions} independent
synthetic samples of size N. Coverage is the fraction of estimate ± 1.96 × SE
intervals containing the population ATE. Mean SE describes a single estimate.
MCSE describes simulation precision, computed as the sample SD of errors divided
by √repetitions or a binomial plug-in SE for coverage. At 0% or 100% this
plug-in SE is zero even though true coverage remains uncertain. No historical rows
enter this experiment.
[Full results](causal.json) · [Configuration](../configs/simulation.yaml)
"""

    def report(file: str, body: str) -> None:
        (REPORTS / file).write_text(body.strip() + "\n" + footer)

    report(
        "simulation_design.md",
        f"""
# Synthetic assignment and response design

Draw independent a, b and c uniformly from [−1, 1]. Unless overridden,
the untreated purchase probability is 0.38 + 0.10a − 0.07b + 0.04c, the
conditional risk difference is 0.04 + 0.10a − 0.05b, and the assignment
log odds are 1.25a − 0.9b + 0.4c. Treatment adds the conditional difference
to the untreated probability. A shared independent uniform draw generates both
binary potential outcomes. This coupling does not affect their expected difference.
Observed Y selects the potential outcome corresponding to assigned T.

| Scenario | Change from confounded baseline |
| --- | --- |
| randomized | Assignment probability 0.5 for everyone |
| nonlinear | Write d = a² − 1/3. See equations below |
| null | Effect exactly zero |
| rare | Multiply both potential outcome probabilities by 0.1 |
| poor_overlap | Multiply log odds by five |
| hidden | Add 1.5U to log odds and 0.04U to both risks for independent U = ±1 |

For nonlinear assignment use log odds 2d − 0.9b + 0.4c + 0.9ab, untreated
probability 0.38 + 0.105d − 0.06b + 0.04c + 0.05ab and effect
0.04 + 0.10ab + 0.04c. Both signs of hidden U are equally likely.

All covariate terms in the effect have expectation zero. Population ATE is
0.04, except null (0) and rare (0.004). Actual sample means fluctuate.
Model fitting receives observed X, T and Y only. Scores are compared with the
analytical truth after estimation. Ground truth exists only within this generator.

## Unadjusted contrasts

The naive contrast subtracts independent group rates with an unpooled standard
error. Under confounding its confidence interval targets an association.
Coverage below measures how often it also captures the causal quantity.

{table(result, ("naive",))}
""",
    )

    reference = "\n".join(
        (
            "| {scenario} | {n:,} | {truth:.4f} | {estimate:.4f} | "
            "[{lower:.4f}, {upper:.4f}] |"
        ).format(**r)
        for r in result["reference"]
    )
    report(
        "observational_design.md",
        f"""
# Selection and randomized reference

The [synthetic generator](simulation_design.md) varies assignment without
changing the covariate distribution. Each scenario has an independently generated
randomized reference with the same covariate law, response functions and eligibility.
Assignment is Bernoulli(0.5) in that reference. No outcome-dependent selection,
row reweighting to a different population or historical sampling is used.

Reference seeds start at {cfg.reference_seed} plus the zero-based scenario index.
Each analysis replication uses two NumPy SeedSequence outputs from
[{cfg.seed}, scenario index, N, repetition index] for generation and fold assignment.
An independent permutation assigns each analysis unit to one of {cfg.folds} folds.
Each held-out fold gets predictions from all remaining folds. Hyperparameters are
fixed in advance, with no model selection or tuning on the reference. References
never enter nuisance training.

DoWhy identified an empty adjustment set for randomized assignment and X
for measured confounding. It found no backdoor adjustment with unobserved U.
See [timing and exclusions](../docs/causal_assumptions.md). No adjusted causal
interpretation is attempted for hidden U or the poor-overlap stress scenario.

## One independent randomized sample per scenario

Intervals describe sampling uncertainty in a single reference contrast.
The truth column comes from the known response equations.

| Scenario | Reference N | Truth | Reference difference | Approximate 95% CI |
| --- | ---: | ---: | ---: | ---: |
{reference}

## Comparison across replicated analysis samples

{table(result, ("naive", "AIPW"))}
""",
    )

    diagnostics = []
    nuisance = []
    for r in result["overlap"]:
        sensitivity = "withheld" if r["blocked"] else f"{r['clipped_ipw']:.4f}"
        diagnostics.append(
            (
                "| {scenario} | {n:,} | {min_p:.3f}–{max_p:.3f} "
                "| {tail_fraction:.1%} | {ess:,.1f} | {max_weight:,.1f} | "
                "{max_smd_before:.3f} → {max_smd_after:.3f} | {propensity_brier:.4f} "
                "| " + sensitivity + " |"
            ).format(**r)
        )
        if not r["blocked"]:
            nuisance.append(
                (
                    "| {scenario} | {n:,} | {propensity_brier:.4f} | "
                    "{outcome_mse:.4f} | {outside_unit_interval:.2%} |"
                ).format(**r)
            )
    report(
        "overlap.md",
        f"""
# Propensity, support and weighting

The unpenalized logistic propensity model uses an intercept and a, b and c.
In the nonlinear design it also uses a² − 1/3 and ab. Newton scoring stops at
a largest absolute coefficient step below 1e−9 or fails after 40 iterations.
All diagnostics use out-of-fold predictions. Propensities are estimated even
in the randomized simulation to check this workflow.

![Propensity histograms and calibration by scenario](overlap.svg)

The first repetition at N = {max(cfg.sample_sizes):,} illustrates ten equal-width
propensity bins. The upper panels normalize counts within arm. The lower panels
compare mean score and observed treatment frequency, with larger dots for larger
bins. The full table for all scenarios is in [calibration](causal.json).
Good measured balance can coexist with unmeasured confounding.

## Mean diagnostic across repetitions

Weight each treated unit by 1/e and control by 1/(1−e). ESS is the squared
sum of weights divided by their sum of squares. SMD is the maximum absolute
difference across nonconstant model terms, standardized by the square root of
the mean arm variance under the same weights. The range and maximum columns
average the per-sample extrema. Tail mass uses the {cfg.min_support:.0%} support margin.
Poor overlap and hidden confounding block adjusted inference. The clipped column
shows the mean IPW contrast when e is bounded to
[{cfg.clip_sensitivity:.2f}, {1 - cfg.clip_sensitivity:.2f}] for sensitivity only.
See [decision rules](../docs/causal_assumptions.md).

| Scenario | N | Scores | Tails | ESS | Max w | Max SMD | Brier | Clipped |
| --- | ---: | --- | ---: | ---: | ---: | --- | ---: | ---: |
{chr(10).join(diagnostics)}

## Unnormalized inverse probability weighting

Average TY/e − (1−T)Y/(1−e) over all assigned units. The influence function for
the Horvitz–Thompson mean subtracts the fitted logistic score contribution using
the inverse Fisher information. This approximation assumes correct propensity
specification and balanced cross-fitting folds.

{table(result, ("naive", "IPW"))}
""",
    )
    dr = ("g-computation", "AIPW", "AIPW weak e", "AIPW weak m", "AIPW both weak")
    report(
        "doubly_robust.md",
        f"""
# Outcome regression and doubly robust estimation

Fit separate ordinary least squares regressions in each arm on training folds
using the same feature basis as the [propensity model](overlap.md). Standardize
the difference m1 − m0 over observed X. The regression influence function adds
the signed arm-specific OLS coefficient contributions to the centered predicted
difference. This linear probability model can extrapolate outside [0, 1]. The
[outcome diagnostics](dml.md) record how often that happens.

AIPW averages m1 − m0 + T(Y − m1)/e − (1 − T)(Y − m0)/(1 − e). Its SE is
the sample SD of these out-of-fold scores divided by √N. The nonlinear stress
test removes a² − 1/3 and ab from propensity (weak e), outcome models (weak m),
or both. With sufficient support and valid identification one correct nuisance
can protect consistency. A nominal interval still needs rate and regularity
conditions. The misspecified-model coverage is an empirical stress test.
No method here removes hidden confounding.

{table(result, dr)}
""",
    )
    report(
        "dml.md",
        f"""
# Double machine learning with treatment interactions

Target the same population risk difference as [AIPW](doubly_robust.md).
A scalar residual slope can overweight customers with variable assignment when
effects differ. Instead use a conditional effect model B(X)β with an intercept,
the three covariates and, in the nonlinear scenario, a² − 1/3 and ab.
These prespecified bases contain each generator's effect function.

1. Obtain held-out predictions from {cfg.folds} folds using the
   [logistic and OLS models](overlap.md). Use ℓ = (1−e)m0 + e m1 as E[Y | X].
2. Fit Y − ℓ on Q = (T − e)B by least squares. The moment Q(Y − ℓ − Qβ)
   is orthogonal to first-order changes in the two conditional means at truth.
3. Average Bβ over the target sample. The influence function combines centered
   fitted effects with mean(B) times inverse mean(QᵀQ) times the residual score.
   Estimate SE as the sample SD divided by √N.

This is a finite-basis extension of [partialling out](https://docs.doubleml.org/stable/guide/models.html).
Identification additionally requires a valid effect basis and nonsingular
residual design. Weak DML removes nonlinear features from both nuisance
regressions while keeping the effect basis fixed. Inspect the resulting bias
and coverage before interpreting orthogonality as protection.

## Out-of-fold diagnostics

Mean squared errors use observed treatment and observed outcome respectively.
The final column counts units with either predicted response outside [0, 1].

| Scenario | N | Treatment Brier | Outcome MSE | Out-of-range prediction share |
| --- | ---: | ---: | ---: | ---: |
{chr(10).join(nuisance)}

## Matched targets

{table(result, ("AIPW", "DML", "DML both weak"))}
""",
    )
    distribution_plot(result)
    (REPORTS / "causal.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    config = Config(**yaml.safe_load((ROOT / "configs/simulation.yaml").read_text()))
    write(benchmark(config))
    print("Generated synthetic diagnostics, reference and coverage reports.")
