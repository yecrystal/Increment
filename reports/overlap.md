# Propensity, support and weighting

The unpenalized logistic propensity model uses an intercept and a, b and c.
In the nonlinear design it also uses a² − 1/3 and ab. Newton scoring stops at
a largest absolute coefficient step below 1e−9 or fails after 40 iterations.
All diagnostics use out-of-fold predictions. Propensities are estimated even
in the randomized simulation to check this workflow.

![Propensity histograms and calibration by scenario](overlap.svg)

The first repetition at N = 4,000 illustrates ten equal-width
propensity bins. The upper panels normalize counts within arm. The lower panels
compare mean score and observed treatment frequency, with larger dots for larger
bins. The full table for all scenarios is in [calibration](causal.json).
Good measured balance can coexist with unmeasured confounding.

## Mean diagnostic across repetitions

Weight each treated unit by 1/e and control by 1/(1−e). ESS is the squared
sum of weights divided by their sum of squares. SMD is the maximum absolute
difference across nonconstant model terms, standardized by the square root of
the mean arm variance under the same weights. The range and maximum columns
average the per-sample extrema. Tail mass uses the 1% support margin.
Poor overlap and hidden confounding block adjusted inference. The clipped column
shows the mean IPW contrast when e is bounded to
[0.15, 0.85] for sensitivity only.
See [decision rules](../docs/causal_assumptions.md).

| Scenario | N | Scores | Tails | ESS | Max w | Max SMD | Brier | Clipped |
| --- | ---: | --- | ---: | ---: | ---: | --- | ---: | ---: |
| randomized | 1,000 | 0.404–0.595 | 0.0% | 993.7 | 2.6 | 0.084 → 0.006 | 0.2515 | 0.0419 |
| randomized | 4,000 | 0.449–0.550 | 0.0% | 3,994.4 | 2.3 | 0.040 → 0.001 | 0.2504 | 0.0389 |
| confounded | 1,000 | 0.086–0.913 | 0.0% | 785.7 | 10.5 | 0.668 → 0.024 | 0.2116 | 0.0432 |
| confounded | 4,000 | 0.081–0.918 | 0.0% | 3,175.7 | 11.4 | 0.665 → 0.010 | 0.2103 | 0.0387 |
| nonlinear | 1,000 | 0.116–0.954 | 0.0% | 786.9 | 13.9 | 0.543 → 0.038 | 0.2168 | 0.0480 |
| nonlinear | 4,000 | 0.117–0.963 | 0.0% | 3,211.1 | 17.7 | 0.531 → 0.016 | 0.2152 | 0.0470 |
| null | 1,000 | 0.083–0.914 | 0.0% | 779.0 | 10.8 | 0.672 → 0.026 | 0.2112 | 0.0024 |
| null | 4,000 | 0.079–0.919 | 0.0% | 3,181.5 | 11.3 | 0.664 → 0.010 | 0.2104 | 0.0000 |
| rare | 1,000 | 0.087–0.911 | 0.0% | 784.3 | 10.6 | 0.658 → 0.027 | 0.2122 | 0.0025 |
| rare | 4,000 | 0.081–0.920 | 0.0% | 3,179.4 | 11.5 | 0.660 → 0.011 | 0.2106 | 0.0054 |
| poor_overlap | 1,000 | 0.000–1.000 | 35.7% | 103.6 | 346.1 | 1.646 → 0.502 | 0.0766 | withheld |
| poor_overlap | 4,000 | 0.000–1.000 | 34.8% | 211.0 | 651.9 | 1.638 → 0.315 | 0.0763 | withheld |
| hidden | 1,000 | 0.168–0.829 | 0.0% | 903.8 | 5.8 | 0.448 → 0.011 | 0.2321 | withheld |
| hidden | 4,000 | 0.171–0.829 | 0.0% | 3,651.3 | 5.7 | 0.447 → 0.005 | 0.2312 | withheld |

## Unnormalized inverse probability weighting

Average TY/e − (1−T)Y/(1−e) over all assigned units. The influence function for
the Horvitz–Thompson mean subtracts the fitted logistic score contribution using
the inverse Fisher information. This approximation assumes correct propensity
specification and balanced cross-fitting folds.

| Scenario | N | Method | Truth | Mean | Bias ± MCSE | RMSE | Mean SE | Coverage ± MCSE |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| randomized | 1,000 | naive | 0.0400 | 0.0432 | +0.0032 ± 0.0031 | 0.0311 | 0.0310 | 96.0% ± 2.0% |
| randomized | 1,000 | IPW | 0.0400 | 0.0419 | +0.0019 ± 0.0031 | 0.0314 | 0.0305 | 95.0% ± 2.2% |
| randomized | 4,000 | naive | 0.0400 | 0.0385 | -0.0015 ± 0.0014 | 0.0142 | 0.0155 | 97.0% ± 1.7% |
| randomized | 4,000 | IPW | 0.0400 | 0.0389 | -0.0011 ± 0.0014 | 0.0141 | 0.0151 | 97.0% ± 1.7% |
| confounded | 1,000 | naive | 0.0400 | 0.1255 | +0.0855 ± 0.0034 | 0.0919 | 0.0309 | 25.0% ± 4.3% |
| confounded | 1,000 | IPW | 0.0400 | 0.0402 | +0.0002 ± 0.0037 | 0.0371 | 0.0344 | 95.0% ± 2.2% |
| confounded | 4,000 | naive | 0.0400 | 0.1205 | +0.0805 ± 0.0014 | 0.0818 | 0.0155 | 0.0% ± 0.0% |
| confounded | 4,000 | IPW | 0.0400 | 0.0364 | -0.0036 ± 0.0016 | 0.0159 | 0.0170 | 96.0% ± 2.0% |
| nonlinear | 1,000 | naive | 0.0400 | 0.0874 | +0.0474 ± 0.0032 | 0.0574 | 0.0309 | 66.0% ± 4.7% |
| nonlinear | 1,000 | IPW | 0.0400 | 0.0398 | -0.0002 ± 0.0039 | 0.0387 | 0.0358 | 91.0% ± 2.9% |
| nonlinear | 4,000 | naive | 0.0400 | 0.0856 | +0.0456 ± 0.0014 | 0.0478 | 0.0155 | 15.0% ± 3.6% |
| nonlinear | 4,000 | IPW | 0.0400 | 0.0400 | +0.0000 ± 0.0018 | 0.0179 | 0.0176 | 94.0% ± 2.4% |
| null | 1,000 | naive | 0.0000 | 0.0613 | +0.0613 ± 0.0029 | 0.0676 | 0.0307 | 51.0% ± 5.0% |
| null | 1,000 | IPW | 0.0000 | 0.0002 | +0.0002 ± 0.0031 | 0.0307 | 0.0350 | 97.0% ± 1.7% |
| null | 4,000 | naive | 0.0000 | 0.0586 | +0.0586 ± 0.0014 | 0.0603 | 0.0153 | 2.0% ± 1.4% |
| null | 4,000 | IPW | 0.0000 | -0.0018 | -0.0018 ± 0.0017 | 0.0169 | 0.0172 | 93.0% ± 2.6% |
| rare | 1,000 | naive | 0.0040 | 0.0114 | +0.0074 ± 0.0013 | 0.0145 | 0.0125 | 93.0% ± 2.6% |
| rare | 1,000 | IPW | 0.0040 | 0.0020 | -0.0020 ± 0.0013 | 0.0133 | 0.0137 | 94.0% ± 2.4% |
| rare | 4,000 | naive | 0.0040 | 0.0137 | +0.0097 ± 0.0006 | 0.0115 | 0.0063 | 65.0% ± 4.8% |
| rare | 4,000 | IPW | 0.0040 | 0.0051 | +0.0011 ± 0.0006 | 0.0064 | 0.0068 | 99.0% ± 1.0% |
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
