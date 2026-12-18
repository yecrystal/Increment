# Uncertainty checks

Each historical comparison uses 4,999 independent-unit draws within each arm for percentile intervals. The separate two-sided permutation test shuffles labels between the compared arms at fixed counts under a sharp null of no unit effect. Exchangeability is assumed because blocking and household structure are unknown. These simulated p-values are supplementary.

Conversion differences use percentage points and spend uses dollars. Bootstrap and analytical intervals are marginal 95%. The permutation estimate adds one to exceedances and draws. Its brackets show Wilson 95% Monte Carlo uncertainty on the underlying tail probability. Bootstrap tail probability MC standard error near 2.5% is 0.0022.

| Campaign | Metric | Analytical | Percentile bootstrap | Permutation p |
| --- | --- | ---: | ---: | ---: |
| Mens E-Mail | conversion | +0.708 [+0.351, +1.084] | +0.708 [+0.351, +1.066] | 0.00040 [0.00004, 0.00113] |
| Womens E-Mail | conversion | +0.395 [+0.067, +0.734] | +0.395 [+0.074, +0.731] | 0.02100 [0.01720, 0.02514] |
| Mens E-Mail | spend | +0.905 [+0.325, +1.486] | +0.905 [+0.346, +1.485] | 0.00100 [0.00031, 0.00206] |
| Womens E-Mail | spend | +0.612 [+0.081, +1.142] | +0.612 [+0.071, +1.133] | 0.02220 [0.01829, 0.02645] |

Rare conversions make the bootstrap discrete. A few large spend values can shift percentile limits asymmetrically relative to symmetric Welch limits. Both assume independent records.

## Synthetic Bernoulli trials

500 trials per row use 499 resamples each. Binomial counts implement within-arm bootstrap draws and hypergeometric counts implement label permutations. Widths are in pp. Brackets are Wilson 95% Monte Carlo intervals across trials. Rejection at equal probabilities estimates Type I error. Discrete ties can make the small-sample test conservative.

| N per arm | Control | Email | Coverage | Width | Rejection at 5% |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | 3.0% | 3.0% | 95.00% [92.72%, 96.59%] | 9.06 | 0.60% [0.20%, 1.75%] |
| 100 | 3.0% | 5.0% | 94.00% [91.56%, 95.77%] | 10.28 | 7.00% [5.08%, 9.58%] |
| 1000 | 3.0% | 3.0% | 93.80% [91.33%, 95.60%] | 2.95 | 4.40% [2.92%, 6.57%] |
| 1000 | 3.0% | 5.0% | 95.20% [92.96%, 96.75%] | 3.39 | 63.40% [59.09%, 67.51%] |

Seed 7112026 · [Configuration](../configs/experiments.json) · [Aggregate evidence](experiments.json)
