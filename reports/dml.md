# Double machine learning with treatment interactions

Target the same population risk difference as [AIPW](doubly_robust.md).
A scalar residual slope can overweight customers with variable assignment when
effects differ. Instead use a conditional effect model B(X)β with an intercept,
the three covariates and, in the nonlinear scenario, a² − 1/3 and ab.
These prespecified bases contain each generator's effect function.

1. Obtain held-out predictions from 3 folds using the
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
| randomized | 1,000 | 0.2515 | 0.2304 | 0.04% |
| randomized | 4,000 | 0.2504 | 0.2281 | 0.00% |
| confounded | 1,000 | 0.2116 | 0.2307 | 0.06% |
| confounded | 4,000 | 0.2103 | 0.2294 | 0.00% |
| nonlinear | 1,000 | 0.2168 | 0.2389 | 0.01% |
| nonlinear | 4,000 | 0.2152 | 0.2355 | 0.00% |
| null | 1,000 | 0.2112 | 0.2326 | 0.02% |
| null | 4,000 | 0.2104 | 0.2306 | 0.00% |
| rare | 1,000 | 0.2122 | 0.0396 | 8.09% |
| rare | 4,000 | 0.2106 | 0.0393 | 1.35% |

## Matched targets

| Scenario | N | Method | Truth | Mean | Bias ± MCSE | RMSE | Mean SE | Coverage ± MCSE |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| randomized | 1,000 | AIPW | 0.0400 | 0.0411 | +0.0011 ± 0.0032 | 0.0314 | 0.0306 | 95.0% ± 2.2% |
| randomized | 1,000 | DML | 0.0400 | 0.0411 | +0.0011 ± 0.0032 | 0.0314 | 0.0302 | 95.0% ± 2.2% |
| randomized | 4,000 | AIPW | 0.0400 | 0.0390 | -0.0010 ± 0.0014 | 0.0141 | 0.0152 | 97.0% ± 1.7% |
| randomized | 4,000 | DML | 0.0400 | 0.0390 | -0.0010 ± 0.0014 | 0.0141 | 0.0151 | 97.0% ± 1.7% |
| confounded | 1,000 | AIPW | 0.0400 | 0.0411 | +0.0011 ± 0.0037 | 0.0370 | 0.0342 | 94.0% ± 2.4% |
| confounded | 1,000 | DML | 0.0400 | 0.0412 | +0.0012 ± 0.0037 | 0.0373 | 0.0331 | 90.0% ± 3.0% |
| confounded | 4,000 | AIPW | 0.0400 | 0.0371 | -0.0029 ± 0.0016 | 0.0158 | 0.0168 | 97.0% ± 1.7% |
| confounded | 4,000 | DML | 0.0400 | 0.0374 | -0.0026 ± 0.0015 | 0.0154 | 0.0166 | 96.0% ± 2.0% |
| nonlinear | 1,000 | AIPW | 0.0400 | 0.0414 | +0.0014 ± 0.0038 | 0.0383 | 0.0356 | 92.0% ± 2.7% |
| nonlinear | 1,000 | DML | 0.0400 | 0.0420 | +0.0020 ± 0.0037 | 0.0367 | 0.0333 | 91.0% ± 2.9% |
| nonlinear | 1,000 | DML both weak | 0.0400 | 0.0655 | +0.0255 ± 0.0034 | 0.0425 | 0.0318 | 84.0% ± 3.7% |
| nonlinear | 4,000 | AIPW | 0.0400 | 0.0412 | +0.0012 ± 0.0017 | 0.0169 | 0.0172 | 95.0% ± 2.2% |
| nonlinear | 4,000 | DML | 0.0400 | 0.0409 | +0.0009 ± 0.0016 | 0.0159 | 0.0167 | 96.0% ± 2.0% |
| nonlinear | 4,000 | DML both weak | 0.0400 | 0.0646 | +0.0246 ± 0.0015 | 0.0289 | 0.0159 | 63.0% ± 4.8% |
| null | 1,000 | AIPW | 0.0000 | 0.0002 | +0.0002 ± 0.0030 | 0.0300 | 0.0346 | 98.0% ± 1.4% |
| null | 1,000 | DML | 0.0000 | 0.0014 | +0.0014 ± 0.0030 | 0.0294 | 0.0332 | 98.0% ± 1.4% |
| null | 4,000 | AIPW | 0.0000 | -0.0013 | -0.0013 ± 0.0017 | 0.0169 | 0.0170 | 94.0% ± 2.4% |
| null | 4,000 | DML | 0.0000 | -0.0004 | -0.0004 ± 0.0017 | 0.0164 | 0.0166 | 94.0% ± 2.4% |
| rare | 1,000 | AIPW | 0.0040 | 0.0023 | -0.0017 ± 0.0013 | 0.0132 | 0.0138 | 94.0% ± 2.4% |
| rare | 1,000 | DML | 0.0040 | 0.0026 | -0.0014 ± 0.0013 | 0.0129 | 0.0132 | 94.0% ± 2.4% |
| rare | 4,000 | AIPW | 0.0040 | 0.0052 | +0.0012 ± 0.0006 | 0.0065 | 0.0068 | 99.0% ± 1.0% |
| rare | 4,000 | DML | 0.0040 | 0.0052 | +0.0012 ± 0.0006 | 0.0062 | 0.0066 | 100.0% ± 0.0% |

All effects use probability units. Each row summarizes 100 independent
synthetic samples of size N. Coverage is the fraction of estimate ± 1.96 × SE
intervals containing the population ATE. Mean SE describes a single estimate.
MCSE describes simulation precision, computed as the sample SD of errors divided
by √repetitions or a binomial plug-in SE for coverage. At 0% or 100% this
plug-in SE is zero even though true coverage remains uncertain. No historical rows
enter this experiment.
[Full results](causal.json) · [Configuration](../configs/simulation.yaml)
