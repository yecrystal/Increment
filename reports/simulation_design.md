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

| Scenario | N | Method | Truth | Mean | Bias ± MCSE | RMSE | Mean SE | Coverage ± MCSE |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| randomized | 1,000 | naive | 0.0400 | 0.0432 | +0.0032 ± 0.0031 | 0.0311 | 0.0310 | 96.0% ± 2.0% |
| randomized | 4,000 | naive | 0.0400 | 0.0385 | -0.0015 ± 0.0014 | 0.0142 | 0.0155 | 97.0% ± 1.7% |
| confounded | 1,000 | naive | 0.0400 | 0.1255 | +0.0855 ± 0.0034 | 0.0919 | 0.0309 | 25.0% ± 4.3% |
| confounded | 4,000 | naive | 0.0400 | 0.1205 | +0.0805 ± 0.0014 | 0.0818 | 0.0155 | 0.0% ± 0.0% |
| nonlinear | 1,000 | naive | 0.0400 | 0.0874 | +0.0474 ± 0.0032 | 0.0574 | 0.0309 | 66.0% ± 4.7% |
| nonlinear | 4,000 | naive | 0.0400 | 0.0856 | +0.0456 ± 0.0014 | 0.0478 | 0.0155 | 15.0% ± 3.6% |
| null | 1,000 | naive | 0.0000 | 0.0613 | +0.0613 ± 0.0029 | 0.0676 | 0.0307 | 51.0% ± 5.0% |
| null | 4,000 | naive | 0.0000 | 0.0586 | +0.0586 ± 0.0014 | 0.0603 | 0.0153 | 2.0% ± 1.4% |
| rare | 1,000 | naive | 0.0040 | 0.0114 | +0.0074 ± 0.0013 | 0.0145 | 0.0125 | 93.0% ± 2.6% |
| rare | 4,000 | naive | 0.0040 | 0.0137 | +0.0097 ± 0.0006 | 0.0115 | 0.0063 | 65.0% ± 4.8% |
| poor_overlap | 1,000 | naive | 0.0400 | 0.2009 | +0.1609 ± 0.0030 | 0.1637 | 0.0306 | 0.0% ± 0.0% |
| poor_overlap | 4,000 | naive | 0.0400 | 0.2044 | +0.1644 ± 0.0016 | 0.1651 | 0.0153 | 0.0% ± 0.0% |
| hidden | 1,000 | naive | 0.0400 | 0.1472 | +0.1072 ± 0.0034 | 0.1124 | 0.0308 | 10.0% ± 3.0% |
| hidden | 4,000 | naive | 0.0400 | 0.1413 | +0.1013 ± 0.0016 | 0.1025 | 0.0154 | 0.0% ± 0.0% |

All effects use probability units. Each row summarizes 100 independent
synthetic samples of size N. Coverage is the fraction of estimate ± 1.96 × SE
intervals containing the population ATE. Mean SE describes a single estimate.
MCSE describes simulation precision, computed as the sample SD of errors divided
by √repetitions or a binomial plug-in SE for coverage. At 0% or 100% this
plug-in SE is zero even though true coverage remains uncertain. No historical rows
enter this experiment.
[Full results](causal.json) · [Configuration](../configs/simulation.yaml)
