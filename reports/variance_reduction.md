# Precision and baseline adjustment

The [unadjusted prespecified tests](ab_results.md) remain primary. This supplemental design was set after training EDA and before the confirmatory sample was opened. For each pair, CUPED subtracts θ × (history − pooled mean history) from the outcome, where θ is the pooled covariance divided by history variance. The prespecified linear regression interacts assignment with centered prior spend and recency. Only pre-campaign fields enter either adjustment. No learned nuisance models or feature searches are used.

All three rows per endpoint use marginal normal intervals with HC2 robust standard errors for a fixed covariate mix. Estimating the common CUPED slope is first-order negligible under random assignment. Conversion differences are in pp and spend differences in dollars. θ is per dollar in raw units. The variance ratio compares squared SEs against unadjusted ITT.

| Email | Outcome | Estimator | Difference [95% CI] | θ | Variance ratio |
| --- | --- | --- | ---: | ---: | ---: |
| Mens E-Mail | conversion | ITT | +0.708 [+0.349, +1.068] | — | 1.00000 |
| Mens E-Mail | conversion | CUPED | +0.706 [+0.346, +1.065] | 8.9143e-06 | 0.99944 |
| Mens E-Mail | conversion | Interacted OLS | +0.708 [+0.349, +1.067] | — | 0.99797 |
| Womens E-Mail | conversion | ITT | +0.395 [+0.069, +0.721] | — | 1.00000 |
| Womens E-Mail | conversion | CUPED | +0.396 [+0.070, +0.722] | 1.0514e-05 | 0.99910 |
| Womens E-Mail | conversion | Interacted OLS | +0.400 [+0.074, +0.726] | — | 0.99661 |
| Mens E-Mail | spend | ITT | +0.905 [+0.325, +1.486] | — | 1.00000 |
| Mens E-Mail | spend | CUPED | +0.903 [+0.322, +1.484] | 0.00091926 | 0.99978 |
| Mens E-Mail | spend | Interacted OLS | +0.905 [+0.326, +1.484] | — | 0.99474 |
| Womens E-Mail | spend | ITT | +0.612 [+0.081, +1.142] | — | 1.00000 |
| Womens E-Mail | spend | CUPED | +0.612 [+0.082, +1.142] | 0.00050678 | 0.99992 |
| Womens E-Mail | spend | Interacted OLS | +0.618 [+0.088, +1.149] | — | 1.00204 |

Primary conversion variance reduction with CUPED is estimated at 0.056%. This single-sample estimate gives little evidence of a practically useful precision gain. It is neither conversion lift nor a demonstrated reduction in campaign costs.

## Synthetic randomized trials

Each setting averages 500 independent experiments with 200 units per group. Independent standard normal features and noise give untreated outcomes ρX₁ + √(1−ρ²)ε. Add a constant effect to treated outcomes. Fixed balanced labels on independent draws are equivalent in law to complete randomization. CUPED uses X₁. OLS includes irrelevant X₂. Bias parentheses show Monte Carlo standard errors. Brackets show Wilson 95% intervals for coverage. Equivalent reduction is one minus the empirical variance ratio, assuming variance scales inversely with N and design conditions persist. Negative values represent losses.

| ρ | Effect | Estimator | Bias (MCSE) | Variance | Coverage | Ratio | Reduction |
| ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 0 | 0 | ITT | -0.0030 (0.0045) | 0.010313 | 95.40% [93.19%, 96.92%] | 1.0000 | 0.00% |
| 0 | 0 | CUPED | -0.0029 (0.0045) | 0.010318 | 95.40% [93.19%, 96.92%] | 1.0004 | -0.04% |
| 0 | 0 | Interacted OLS | -0.0028 (0.0046) | 0.010434 | 95.60% [93.43%, 97.08%] | 1.0117 | -1.17% |
| 0 | 0.2 | ITT | -0.0054 (0.0045) | 0.010138 | 95.00% [92.72%, 96.59%] | 1.0000 | 0.00% |
| 0 | 0.2 | CUPED | -0.0063 (0.0045) | 0.010093 | 94.80% [92.49%, 96.43%] | 0.9956 | 0.44% |
| 0 | 0.2 | Interacted OLS | -0.0056 (0.0045) | 0.010154 | 94.40% [92.03%, 96.10%] | 1.0015 | -0.15% |
| 0.5 | 0 | ITT | -0.0094 (0.0047) | 0.010925 | 92.80% [90.19%, 94.75%] | 1.0000 | 0.00% |
| 0.5 | 0 | CUPED | -0.0071 (0.0040) | 0.007806 | 93.80% [91.33%, 95.60%] | 0.7145 | 28.55% |
| 0.5 | 0 | Interacted OLS | -0.0070 (0.0040) | 0.007933 | 94.20% [91.79%, 95.93%] | 0.7261 | 27.39% |
| 0.5 | 0.2 | ITT | -0.0017 (0.0045) | 0.010040 | 95.60% [93.43%, 97.08%] | 1.0000 | 0.00% |
| 0.5 | 0.2 | CUPED | -0.0014 (0.0038) | 0.007392 | 95.40% [93.19%, 96.92%] | 0.7362 | 26.38% |
| 0.5 | 0.2 | Interacted OLS | -0.0013 (0.0039) | 0.007451 | 95.40% [93.19%, 96.92%] | 0.7421 | 25.79% |
| 0.9 | 0 | ITT | +0.0044 (0.0045) | 0.009979 | 94.80% [92.49%, 96.43%] | 1.0000 | 0.00% |
| 0.9 | 0 | CUPED | +0.0011 (0.0019) | 0.001821 | 95.20% [92.96%, 96.75%] | 0.1825 | 81.75% |
| 0.9 | 0 | Interacted OLS | +0.0012 (0.0019) | 0.001845 | 95.20% [92.96%, 96.75%] | 0.1848 | 81.52% |
| 0.9 | 0.2 | ITT | +0.0006 (0.0044) | 0.009645 | 95.20% [92.96%, 96.75%] | 1.0000 | 0.00% |
| 0.9 | 0.2 | CUPED | +0.0014 (0.0019) | 0.001869 | 95.00% [92.72%, 96.59%] | 0.1937 | 80.63% |
| 0.9 | 0.2 | Interacted OLS | +0.0019 (0.0019) | 0.001877 | 95.20% [92.96%, 96.75%] | 0.1946 | 80.54% |

Seed 7112026 · [Configuration](../configs/experiments.json) · [Aggregate evidence](experiments.json)
