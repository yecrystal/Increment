# Hillstrom · training data profile

**Exploratory historical summary · 25,600 assigned records.** Each arm uses all its assigned records over two weeks. The remaining validation, confirmatory and policy samples are excluded.

Only 235 records (0.92%) show a purchase. Spend is zero for 25,365 (99.08%). The 99th percentile is $0.00 and the maximum is $499.00. Required fields are missing in 0 records. Keep zeros and high values in the denominator. Exposure is unavailable for everyone.

## Assigned-arm metrics

Event counts and rates include Wilson 95% intervals. Dollar means show approximate 95% normal intervals. Sparse, skewed spending limits this approximation.

| Assigned campaign | N | Purchases · conversion | Visits · visit rate | Total spend | Spend per assigned record |
| --- | ---: | --- | --- | ---: | --- |
| No E-Mail | 8,544 | 53 · 0.62% [0.47%, 0.81%] | 923 · 10.80% [10.16%, 11.48%] | $5,981.62 | $0.700 [0.442, 0.958] |
| Mens E-Mail | 8,498 | 111 · 1.31% [1.09%, 1.57%] | 1,524 · 17.93% [17.13%, 18.76%] | $13,925.31 | $1.639 [1.216, 2.062] |
| Womens E-Mail | 8,558 | 71 · 0.83% [0.66%, 1.05%] | 1,300 · 15.19% [14.45%, 15.97%] | $8,440.57 | $0.986 [0.678, 1.295] |

## Descriptive differences from no email

Absolute differences appear first, followed by relative differences. These training contrasts have no confirmatory interpretation. Arm intervals above do not quantify uncertainty in a difference.

| Campaign | Conversion (pp) | Visit (pp) | Spend ($) | Zero spend N | Spend p99 ($) | Maximum ($) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| No E-Mail | — | — | — | 8,491 | 0.00 | 444.92 |
| Mens E-Mail | +0.686 (+110.6%) | +7.131 (+66.0%) | +0.939 (+134.1%) | 8,387 | 30.01 | 499.00 |
| Womens E-Mail | +0.209 (+33.7%) | +4.388 (+40.6%) | +0.286 (+40.9%) | 8,487 | 0.00 | 499.00 |

## Pre-assignment balance

Cells show means or subgroup counts with within-arm shares. Signed standardized mean differences (SMDs) use pooled sample variance against no email. Flag |SMD| ≥ 0.10 for review. Each category has its own indicator. Preserve source spelling.

| Baseline | No email | Men's | Women's | Men's SMD | Women's SMD |
| --- | ---: | ---: | ---: | ---: | ---: |
| recency | 5.77 | 5.80 | 5.76 | +0.009 | -0.002 |
| history_segment = 1) $0 - $100 | 3,057 (35.8%) | 3,053 (35.9%) | 3,122 (36.5%) | +0.003 | +0.015 |
| history_segment = 2) $100 - $200 | 1,914 (22.4%) | 1,902 (22.4%) | 1,856 (21.7%) | -0.000 | -0.017 |
| history_segment = 3) $200 - $350 | 1,621 (19.0%) | 1,633 (19.2%) | 1,655 (19.3%) | +0.006 | +0.009 |
| history_segment = 4) $350 - $500 | 860 (10.1%) | 832 (9.8%) | 867 (10.1%) | -0.009 | +0.002 |
| history_segment = 5) $500 - $750 | 681 (8.0%) | 643 (7.6%) | 612 (7.2%) | -0.015 | -0.031 |
| history_segment = 6) $750 - $1,000 | 254 (3.0%) | 263 (3.1%) | 251 (2.9%) | +0.007 | -0.002 |
| history_segment = 7) $1,000 + | 157 (1.8%) | 172 (2.0%) | 195 (2.3%) | +0.014 | +0.031 |
| history | 241.25 | 241.57 | 242.69 | +0.001 | +0.006 |
| mens = False | 3,774 (44.2%) | 3,811 (44.8%) | 3,859 (45.1%) | +0.014 | +0.019 |
| mens = True | 4,770 (55.8%) | 4,687 (55.2%) | 4,699 (54.9%) | -0.014 | -0.019 |
| womens = False | 3,898 (45.6%) | 3,822 (45.0%) | 3,861 (45.1%) | -0.013 | -0.010 |
| womens = True | 4,646 (54.4%) | 4,676 (55.0%) | 4,697 (54.9%) | +0.013 | +0.010 |
| zip_code = Rural | 1,266 (14.8%) | 1,252 (14.7%) | 1,277 (14.9%) | -0.002 | +0.003 |
| zip_code = Surburban | 3,885 (45.5%) | 3,759 (44.2%) | 3,831 (44.8%) | -0.025 | -0.014 |
| zip_code = Urban | 3,393 (39.7%) | 3,487 (41.0%) | 3,450 (40.3%) | +0.027 | +0.012 |
| newbie = False | 4,297 (50.3%) | 4,212 (49.6%) | 4,294 (50.2%) | -0.015 | -0.002 |
| newbie = True | 4,247 (49.7%) | 4,286 (50.4%) | 4,264 (49.8%) | +0.015 | +0.002 |
| channel = Multichannel | 1,043 (12.2%) | 1,060 (12.5%) | 1,030 (12.0%) | +0.008 | -0.005 |
| channel = Phone | 3,703 (43.3%) | 3,636 (42.8%) | 3,809 (44.5%) | -0.011 | +0.024 |
| channel = Web | 3,798 (44.5%) | 3,802 (44.7%) | 3,719 (43.5%) | +0.006 | -0.020 |

## Interpretation limits

Counts, numerators, zeros and spend reconcile to the training export. The source covers prior-year buyers in one historical campaign. Record IDs cannot establish independence across customers or households. Balance alone cannot verify randomization. Avoid causal or targeting conclusions from these descriptive comparisons.

Rebuild with `make eda` after [setup](../README.md). See the [frozen protocol](../docs/experiment_protocol.md), [snapshot](../data/manifests/hillstrom.json) and [split lock](../data/manifests/hillstrom_split_v1.json).
