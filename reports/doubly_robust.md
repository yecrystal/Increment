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

| Scenario | N | Method | Truth | Mean | Bias ± MCSE | RMSE | Mean SE | Coverage ± MCSE |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| randomized | 1,000 | g-computation | 0.0400 | 0.0419 | +0.0019 ± 0.0031 | 0.0309 | 0.0304 | 95.0% ± 2.2% |
| randomized | 1,000 | AIPW | 0.0400 | 0.0411 | +0.0011 ± 0.0032 | 0.0314 | 0.0306 | 95.0% ± 2.2% |
| randomized | 4,000 | g-computation | 0.0400 | 0.0387 | -0.0013 ± 0.0014 | 0.0139 | 0.0151 | 98.0% ± 1.4% |
| randomized | 4,000 | AIPW | 0.0400 | 0.0390 | -0.0010 ± 0.0014 | 0.0141 | 0.0152 | 97.0% ± 1.7% |
| confounded | 1,000 | g-computation | 0.0400 | 0.0419 | +0.0019 ± 0.0037 | 0.0369 | 0.0333 | 91.0% ± 2.9% |
| confounded | 1,000 | AIPW | 0.0400 | 0.0411 | +0.0011 ± 0.0037 | 0.0370 | 0.0342 | 94.0% ± 2.4% |
| confounded | 4,000 | g-computation | 0.0400 | 0.0373 | -0.0027 ± 0.0015 | 0.0154 | 0.0166 | 95.0% ± 2.2% |
| confounded | 4,000 | AIPW | 0.0400 | 0.0371 | -0.0029 ± 0.0016 | 0.0158 | 0.0168 | 97.0% ± 1.7% |
| nonlinear | 1,000 | g-computation | 0.0400 | 0.0421 | +0.0021 ± 0.0037 | 0.0364 | 0.0337 | 90.0% ± 3.0% |
| nonlinear | 1,000 | AIPW | 0.0400 | 0.0414 | +0.0014 ± 0.0038 | 0.0383 | 0.0356 | 92.0% ± 2.7% |
| nonlinear | 1,000 | AIPW weak e | 0.0400 | 0.0417 | +0.0017 ± 0.0036 | 0.0362 | 0.0323 | 91.0% ± 2.9% |
| nonlinear | 1,000 | AIPW weak m | 0.0400 | 0.0403 | +0.0003 ± 0.0038 | 0.0379 | 0.0356 | 93.0% ± 2.6% |
| nonlinear | 1,000 | AIPW both weak | 0.0400 | 0.0665 | +0.0265 ± 0.0034 | 0.0429 | 0.0324 | 85.0% ± 3.6% |
| nonlinear | 4,000 | g-computation | 0.0400 | 0.0407 | +0.0007 ± 0.0016 | 0.0158 | 0.0167 | 97.0% ± 1.7% |
| nonlinear | 4,000 | AIPW | 0.0400 | 0.0412 | +0.0012 ± 0.0017 | 0.0169 | 0.0172 | 95.0% ± 2.2% |
| nonlinear | 4,000 | AIPW weak e | 0.0400 | 0.0408 | +0.0008 ± 0.0016 | 0.0159 | 0.0159 | 96.0% ± 2.0% |
| nonlinear | 4,000 | AIPW weak m | 0.0400 | 0.0406 | +0.0006 ± 0.0017 | 0.0170 | 0.0173 | 95.0% ± 2.2% |
| nonlinear | 4,000 | AIPW both weak | 0.0400 | 0.0658 | +0.0258 ± 0.0015 | 0.0300 | 0.0160 | 59.0% ± 4.9% |
| null | 1,000 | g-computation | 0.0000 | 0.0012 | +0.0012 ± 0.0029 | 0.0294 | 0.0334 | 98.0% ± 1.4% |
| null | 1,000 | AIPW | 0.0000 | 0.0002 | +0.0002 ± 0.0030 | 0.0300 | 0.0346 | 98.0% ± 1.4% |
| null | 4,000 | g-computation | 0.0000 | -0.0005 | -0.0005 ± 0.0016 | 0.0162 | 0.0166 | 94.0% ± 2.4% |
| null | 4,000 | AIPW | 0.0000 | -0.0013 | -0.0013 ± 0.0017 | 0.0169 | 0.0170 | 94.0% ± 2.4% |
| rare | 1,000 | g-computation | 0.0040 | 0.0026 | -0.0014 ± 0.0013 | 0.0130 | 0.0133 | 95.0% ± 2.2% |
| rare | 1,000 | AIPW | 0.0040 | 0.0023 | -0.0017 ± 0.0013 | 0.0132 | 0.0138 | 94.0% ± 2.4% |
| rare | 4,000 | g-computation | 0.0040 | 0.0052 | +0.0012 ± 0.0006 | 0.0062 | 0.0066 | 100.0% ± 0.0% |
| rare | 4,000 | AIPW | 0.0040 | 0.0052 | +0.0012 ± 0.0006 | 0.0065 | 0.0068 | 99.0% ± 1.0% |

All effects use probability units. Each row summarizes 100 independent
synthetic samples of size N. Coverage is the fraction of estimate ± 1.96 × SE
intervals containing the population ATE. Mean SE describes a single estimate.
MCSE describes simulation precision, computed as the sample SD of errors divided
by √repetitions or a binomial plug-in SE for coverage. At 0% or 100% this
plug-in SE is zero even though true coverage remains uncertain. No historical rows
enter this experiment.
[Full results](causal.json) · [Configuration](../configs/simulation.yaml)
