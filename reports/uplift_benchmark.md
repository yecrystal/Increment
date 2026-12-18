# Uplift ranking and calibration

Historical policy holdout · 8,524 records (4,269 assigned men's email, 4,255 controls). Only men's email and no email qualify. Ranking and tie-breaking were frozen before accessing this sample. Negative values are retained.

## Ordering

For assignment T, conversion Y and conditional assignment probability e = 0.5, the inverse-weighted outcome is TY/e − (1−T)Y/(1−e). The gain curve sums this quantity over the first k ranked records and divides by all eligible records N. AUUC integrates gain over k/N using all ranks and the trapezoid rule. Qini integrates the gap from the random straight line connecting the origin to full coverage. Positive Qini means better average ordering than random in this sample. The JSON displays 101 points per curve.

| Score | AUUC | Qini [95% interval] |
| --- | ---: | ---: |
| random | 0.003871 | 0.00000 [0.00000, 0.00000] |
| conversion | 0.004564 | 0.00069 [-0.00051, 0.00196] |
| s | 0.003513 | -0.00036 [-0.00166, 0.00088] |
| t | 0.003405 | -0.00047 [-0.00177, 0.00077] |
| forest | 0.004644 | 0.00077 [-0.00028, 0.00192] |

All fitted rankings have Qini intervals spanning zero. The frozen S-learner ranks below random on its point estimate. The forest's positive point estimate cannot justify switching after test access.

Intervals use the paired unit bootstrap described in [policy value](policy_value.md). They are pointwise summaries. The random Qini is zero by definition. Keep the validation choice regardless of these test rankings.

## Calibration by predicted benefit

Quintile 1 contains the highest scores. Each row compares mean predicted conversion difference with the observed treated minus control rate in that group. Require at least 100 per arm. Newcombe 95% intervals use two Wilson intervals and condition on the grouping. All effects below are in percentage points.

| Model | Quintile | Treated | Control | Predicted | Observed [95%] |
| --- | ---: | ---: | ---: | ---: | ---: |
| s | 1 | 852 | 853 | 1.162 | 1.057 [-0.017, 2.244] |
| s | 2 | 864 | 841 | 0.770 | 0.453 [-0.350, 1.338] |
| s | 3 | 855 | 850 | 0.604 | 0.114 [-0.692, 0.942] |
| s | 4 | 815 | 890 | 0.491 | 0.665 [-0.268, 1.732] |
| s | 5 | 883 | 821 | 0.352 | 1.577 [0.703, 2.667] |
| t | 1 | 853 | 852 | 1.201 | 1.054 [-0.020, 2.240] |
| t | 2 | 868 | 837 | 0.786 | 0.444 [-0.428, 1.377] |
| t | 3 | 844 | 861 | 0.613 | 0.126 [-0.605, 0.899] |
| t | 4 | 829 | 876 | 0.500 | 0.756 [-0.201, 1.840] |
| t | 5 | 875 | 829 | 0.335 | 1.479 [0.626, 2.552] |
| forest | 1 | 865 | 840 | 1.093 | 0.911 [-0.038, 1.973] |
| forest | 2 | 846 | 859 | 0.905 | 1.306 [0.359, 2.433] |
| forest | 3 | 857 | 848 | 0.725 | 0.344 [-0.564, 1.303] |
| forest | 4 | 873 | 832 | 0.591 | 0.779 [-0.153, 1.804] |
| forest | 5 | 828 | 876 | 0.474 | 0.503 [-0.287, 1.420] |

The frozen S-learner's lowest predicted quintile has a larger observed difference than its highest. This nonmonotonic pattern cautions against interpreting fitted scores as calibrated benefits.

Sparse purchases make group estimates noisy. The groups differ by model. Subgroup intervals do not account for multiple comparisons or rank uncertainty. There is no historical individual effect label.

[Frozen study](../experiments/uplift/README.md) · [Aggregate results](targeting.json) · [Source and limitations](../docs/data_sources.md)
