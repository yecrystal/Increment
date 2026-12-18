# Estimating heterogeneous conversion response

The training split contains 17,042 records (8,498 assigned men's email, 8,544 controls). Validation contains 6,445 records (3,214 assigned men's email, 3,231 controls). Only the eight historical fields enter the encoder. Training estimates scales and category mappings. The conversion model ignores assignment. The S-learner includes assignment and its feature interactions. The T-learner fits one logistic regression per arm. Both subtract the predicted control probability from the predicted email probability.

EconML CausalForestDML uses discrete treatment and outcome, three-fold logistic nuisance fits, 160 honest trees, minimum treatment variance fraction 0.25 and leaf sizes 80 or 200. The variance constraint applies to training and honest estimation leaves. Bound forest predictions to the feasible risk difference range from −1 to 1.

## Validation ranking

| Candidate | AUUC | Qini |
| --- | ---: | ---: |
| random | 0.002483 | 0.000000 |
| conversion | 0.002631 | 0.000148 |
| s | 0.002458 | -0.000024 |
| t | 0.002414 | -0.000068 |
| forest_80 | 0.003075 | 0.000592 |
| forest_200 | 0.003367 | 0.000884 |

The forest with minimum leaf size 200 led among forests. Validation Qini difference from S-learner had a paired 95% bootstrap interval of [-0.000429, 0.002425]. The forest needed a strictly positive lower endpoint to replace the simpler learner. The frozen candidate is **S-learner**. Selection among several candidates used the same validation data. This heuristic interval does not adjust for selection or multiplicity. It cannot establish that the selected model improves targeting.

## Independent synthetic exercise

The randomized [generator](simulation_design.md) supplied 8,000 training and 4,000 independent scoring observations with seeds 239756 and 239757. RMSE compares predicted uplift with the true conditional probability difference. The historical forest leaf choice is reused for illustration.

| Model | CATE RMSE (percentage points) |
| --- | ---: |
| s | 1.477 |
| t | 1.488 |
| forest | 2.652 |

One synthetic draw under a particular generator gives no guarantee of historical performance. See [calibration](uplift_benchmark.md) for group differences in the independent historical sample. A feature split cannot establish the causal effect of that feature.

[Frozen study](../experiments/uplift/README.md) · [Aggregate results](targeting.json) · [Source and limitations](../docs/data_sources.md)
