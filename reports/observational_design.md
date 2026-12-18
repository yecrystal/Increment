# Selection and randomized reference

The [synthetic generator](simulation_design.md) varies assignment without
changing the covariate distribution. Each scenario has an independently generated
randomized reference with the same covariate law, response functions and eligibility.
Assignment is Bernoulli(0.5) in that reference. No outcome-dependent selection,
row reweighting to a different population or historical sampling is used.

Reference seeds start at 91204 plus the zero-based scenario index.
Each analysis replication uses two NumPy SeedSequence outputs from
[16087, scenario index, N, repetition index] for generation and fold assignment.
An independent permutation assigns each analysis unit to one of 3 folds.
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
| randomized | 12,000 | 0.0400 | 0.0406 | [0.0231, 0.0582] |
| confounded | 12,000 | 0.0400 | 0.0436 | [0.0261, 0.0612] |
| nonlinear | 12,000 | 0.0400 | 0.0550 | [0.0376, 0.0724] |
| null | 12,000 | 0.0000 | -0.0041 | [-0.0215, 0.0133] |
| rare | 12,000 | 0.0040 | -0.0001 | [-0.0073, 0.0071] |
| poor_overlap | 12,000 | 0.0400 | 0.0423 | [0.0249, 0.0598] |
| hidden | 12,000 | 0.0400 | 0.0445 | [0.0270, 0.0621] |

## Comparison across replicated analysis samples

| Scenario | N | Method | Truth | Mean | Bias ± MCSE | RMSE | Mean SE | Coverage ± MCSE |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| randomized | 1,000 | naive | 0.0400 | 0.0432 | +0.0032 ± 0.0031 | 0.0311 | 0.0310 | 96.0% ± 2.0% |
| randomized | 1,000 | AIPW | 0.0400 | 0.0411 | +0.0011 ± 0.0032 | 0.0314 | 0.0306 | 95.0% ± 2.2% |
| randomized | 4,000 | naive | 0.0400 | 0.0385 | -0.0015 ± 0.0014 | 0.0142 | 0.0155 | 97.0% ± 1.7% |
| randomized | 4,000 | AIPW | 0.0400 | 0.0390 | -0.0010 ± 0.0014 | 0.0141 | 0.0152 | 97.0% ± 1.7% |
| confounded | 1,000 | naive | 0.0400 | 0.1255 | +0.0855 ± 0.0034 | 0.0919 | 0.0309 | 25.0% ± 4.3% |
| confounded | 1,000 | AIPW | 0.0400 | 0.0411 | +0.0011 ± 0.0037 | 0.0370 | 0.0342 | 94.0% ± 2.4% |
| confounded | 4,000 | naive | 0.0400 | 0.1205 | +0.0805 ± 0.0014 | 0.0818 | 0.0155 | 0.0% ± 0.0% |
| confounded | 4,000 | AIPW | 0.0400 | 0.0371 | -0.0029 ± 0.0016 | 0.0158 | 0.0168 | 97.0% ± 1.7% |
| nonlinear | 1,000 | naive | 0.0400 | 0.0874 | +0.0474 ± 0.0032 | 0.0574 | 0.0309 | 66.0% ± 4.7% |
| nonlinear | 1,000 | AIPW | 0.0400 | 0.0414 | +0.0014 ± 0.0038 | 0.0383 | 0.0356 | 92.0% ± 2.7% |
| nonlinear | 4,000 | naive | 0.0400 | 0.0856 | +0.0456 ± 0.0014 | 0.0478 | 0.0155 | 15.0% ± 3.6% |
| nonlinear | 4,000 | AIPW | 0.0400 | 0.0412 | +0.0012 ± 0.0017 | 0.0169 | 0.0172 | 95.0% ± 2.2% |
| null | 1,000 | naive | 0.0000 | 0.0613 | +0.0613 ± 0.0029 | 0.0676 | 0.0307 | 51.0% ± 5.0% |
| null | 1,000 | AIPW | 0.0000 | 0.0002 | +0.0002 ± 0.0030 | 0.0300 | 0.0346 | 98.0% ± 1.4% |
| null | 4,000 | naive | 0.0000 | 0.0586 | +0.0586 ± 0.0014 | 0.0603 | 0.0153 | 2.0% ± 1.4% |
| null | 4,000 | AIPW | 0.0000 | -0.0013 | -0.0013 ± 0.0017 | 0.0169 | 0.0170 | 94.0% ± 2.4% |
| rare | 1,000 | naive | 0.0040 | 0.0114 | +0.0074 ± 0.0013 | 0.0145 | 0.0125 | 93.0% ± 2.6% |
| rare | 1,000 | AIPW | 0.0040 | 0.0023 | -0.0017 ± 0.0013 | 0.0132 | 0.0138 | 94.0% ± 2.4% |
| rare | 4,000 | naive | 0.0040 | 0.0137 | +0.0097 ± 0.0006 | 0.0115 | 0.0063 | 65.0% ± 4.8% |
| rare | 4,000 | AIPW | 0.0040 | 0.0052 | +0.0012 ± 0.0006 | 0.0065 | 0.0068 | 99.0% ± 1.0% |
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
