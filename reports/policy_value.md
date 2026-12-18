# Budget-constrained contact decisions

**Historical offline estimates · 8,524 records (4,269 assigned men's email, 4,255 controls).** The scenario assumes a $50 value per conversion and $0.05 per contact with an illustrative 20% coverage cap. These amounts are assumed economics. Recorded spend is a separate endpoint. No campaign was deployed or profit realized here.

Rank by S-learner uplift. Send up to the floor of cap × N, excluding scores with nonpositive predicted net value. Random and conversion ranking use exactly the same count. Random is the expected value over uniform draws of that size. No contact sets the zero baseline. All contact is an unconstrained reference.

| Rule | Contacts | Coverage | Incremental conversion (pp) [95%] | Net dollars per eligible [95%] |
| --- | ---: | ---: | ---: | ---: |
| random | 1704 | 19.99% | 0.15478 [0.08443, 0.23452] | 0.06740 [0.03222, 0.10727] |
| conversion | 1704 | 19.99% | 0.30502 [0.09385, 0.54024] | 0.14252 [0.03693, 0.26012] |
| uplift | 1704 | 19.99% | 0.21117 [0.00000, 0.42234] | 0.09559 [-0.01000, 0.20117] |
| all | 8524 | 100.00% | 0.77428 [0.42234, 1.17316] | 0.33714 [0.16117, 0.53658] |
| none | 0 | 0.00% | 0.00000 [0.00000, 0.00000] | 0.00000 [0.00000, 0.00000] |

The uplift rule costs $85.20 against a cap of $85.20. Paired net differences per eligible record are 0.02819 [-0.06802, 0.12205] versus random and -0.04693 [-0.15251, 0.03549] versus conversion. An interval spanning zero leaves the direction uncertain.

At this coverage, both paired intervals span zero. The point estimate exceeds random and trails conversion ranking. The data do not support adopting the uplift rule on evidence of superior net value. Seek independent validation before changing the contact policy.

## Prespecified sensitivity grid

Break-even cost per send equals assumed conversion value times estimated incremental conversions divided by contacts. It holds the indicated cohort fixed. A new price can change eligibility. A dash means no sends.

| Cap | Cost | Uplift sends | Net dollars per eligible [95%] | Break-even dollars per send |
| --- | ---: | ---: | ---: | ---: |
| 10% | 0.05 | 852 | 0.07712 [0.00673, 0.15924] | 0.822 |
| 20% | 0.05 | 1704 | 0.09559 [-0.01000, 0.20117] | 0.528 |
| 40% | 0.05 | 3409 | 0.13251 [0.00347, 0.27329] | 0.381 |
| 10% | 0.50 | 852 | 0.03214 [-0.03824, 0.11427] | 0.822 |
| 20% | 0.50 | 1069 | 0.03115 [-0.05227, 0.12780] | 0.748 |
| 40% | 0.50 | 1069 | 0.03115 [-0.05227, 0.12780] | 0.748 |
| 10% | 1.50 | 0 | 0.00000 [0.00000, 0.00000] | — |
| 20% | 1.50 | 0 | 0.00000 [0.00000, 0.00000] | — |
| 40% | 1.50 | 0 | 0.00000 [0.00000, 0.00000] | — |

## Estimation and uncertainty

Incremental conversion versus no contact uses inverse-weighted [gain](uplift_benchmark.md) summed over selected records and divided by N. Net per eligible equals 50 × gain minus cost × coverage. Conditional assignment probability 0.5 follows from the published equal-thirds design after restricting to two arms. Deviations from that mechanism can bias these estimates.

Resample whole records jointly for all rules 1,000 times with seed 239814, keeping duplicate records adjacent in rank order and reapplying budget and positivity thresholds. Percentile 95% intervals condition on fitted models, chosen rules and assumed economics. They omit training and selection uncertainty and multiplicity corrections. Unobserved clustering could invalidate them. Never select a new scenario using this grid.

The variable-cost solver uses exact integer-budget dynamic programming for small portfolios. Its test fixture reaches 220 net cents versus 160 using greedy net value per cent at a 50-cent budget. Historical contact costs were unavailable.

[Frozen study](../experiments/uplift/README.md) · [Aggregate results](targeting.json) · [Source and limitations](../docs/data_sources.md)
