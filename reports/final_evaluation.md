# Increment · Final evaluation

## Decision

**There is evidence that assignment to each campaign increased conversion in this historical population. There is insufficient evidence to adopt the learned targeting rule.** These decisions use different samples. An average benefit can coexist with little evidence that a model correctly orders customers by benefit.

If a similar campaign were proposed today, run a new randomized comparison at matched contact counts. Specify current margins, consent rules, contact costs, minimum meaningful improvement and safety thresholds first. Do not promote the best-looking rule on the existing test sample.

## Historical experiment

[Hillstrom's challenge](../docs/data_sources.md) describes assignment in thirds among prior-year buyers. The [snapshot](../data/manifests/hillstrom.json) has 64,000 records, with zero rejected by the contract. The [split](../data/manifests/hillstrom_split_v1.json) reserved 25,600 for training and EDA, 9,600 for validation, 16,000 for confirmatory analysis and 12,800 for policy evaluation. Assignment, rather than opening or visiting, determines the denominator. No customer or household key independently establishes unit independence.

The confirmatory sample passed [assignment checks](diagnostics.md) with SRM p = 0.494 and maximum absolute standardized difference 0.034. Intervals below are marginal 95% intervals. Holm correction covers both conversion comparisons. The source does not support a claim that one email outperforms the other.

| Endpoint and contrast | Assigned outcomes or means | Estimate vs no email | 95% CI | Evidence |
| --- | --- | ---: | --- | --- |
| Men's conversion | 67/5,326 vs 29/5,276 | +0.708 pp | +0.351 to +1.084 | [Holm p = 0.000237](ab_results.md) |
| Women's conversion | 51/5,398 vs 29/5,276 | +0.395 pp | +0.067 to +0.734 | [Holm p = 0.01796](ab_results.md) |
| Men's spend per assigned record | $1.509 vs $0.604 | +$0.905 | +$0.325 to +$1.486 | [Descriptive Welch](ab_results.md) |
| Women's spend per assigned record | $1.215 vs $0.604 | +$0.612 | +$0.081 to +$1.142 | [Descriptive Welch](ab_results.md) |

A percentage point (pp) measures the absolute change in conversion. The primary estimate corresponds to roughly seven additional purchases per 1,000 assignments. The [bootstrap](uncertainty.md) gave a similar interval of 0.351 to 1.066 pp. With 4,999 draws, the supplementary fixed-count permutation p-value was 0.0004 under the exchangeability assumption. [CUPED](variance_reduction.md) with prior spending reduced estimated primary variance by only 0.056%. The unadjusted ITT remains primary.

For a **future design**, an assumed 2% baseline and 0.5 pp MDE with 80% marginal power and two-sided per-test alpha 0.025 require [16,723 assignments per arm](power.md). This scenario says nothing about the power of the observed result.

## Known-truth validation

In [simulations](simulation_design.md) with measured confounding, 100 trials of 4,000 units had a true population effect of 4 pp. The naive estimate averaged 12.05 pp. Weighting reduced mean maximum absolute imbalance from 0.665 to 0.010, with [effective sample size](overlap.md) around 3,176. AIPW averaged 3.71 pp with 97% empirical interval coverage. DML averaged 3.74 pp with 96% coverage. These are Monte Carlo summaries. See [AIPW](doubly_robust.md) and [DML](dml.md) for errors and Monte Carlo uncertainty.

When both nuisance models were deliberately weak in the nonlinear case, AIPW coverage fell to 59%. The workflow withheld adjusted estimates under hidden confounding or poor overlap. Historical individual treatment effects remain unobserved.

## Held-out policy decision

Of the policy partition, 8,524 records belonged to the men's email or control arm. The [frozen S-learner](heterogeneity.md) was retained because the validation forest improvement interval included zero. Its test [Qini](uplift_benchmark.md) was −0.00036 (95% interval −0.00166 to 0.00088). Test rankings did not change the selection.

At the illustrative 20% cap, each constrained policy contacted 1,704 of 8,524 eligible records. At an assumed $50 per conversion and $0.05 per contact the contact budget was $85.20. Inverse weighting assumes assignment probability 0.5 within this pair. The following are estimated dollar differences per 1,000 **eligible** records, with paired bootstrap intervals conditional on the fitted rules.

| Contrast | Net estimate | 95% interval |
| --- | ---: | ---: |
| Uplift vs no contact | $95.59 | −$10.00 to $201.17 |
| Uplift vs random | $28.19 | −$68.02 to $122.05 |
| Uplift vs conversion ranking | −$46.93 | −$152.51 to $35.49 |

All three intervals span zero. [Sensitivity analysis](policy_value.md) shows how prices change eligibility. Scenario values are assumptions. Actual margins, repeat purchase behavior and future campaign economics remain unknown.

[Release manifest](manifest.json) · [Reproduction](../docs/reproducibility.md) · [Dashboard](../docs/demo.md)
