# Two-week intention-to-treat results

The historical comparison uses all assigned records from the confirmatory sample after [diagnostics](diagnostics.md). Men's versus no email is primary. Women's versus no email is secondary. Both comparisons share the control.

| Assignment | N | Purchases | Conversion | Mean spend ($) |
| --- | ---: | ---: | ---: | ---: |
| No E-Mail | 5,276 | 29 | 0.550% | 0.604 |
| Mens E-Mail | 5,326 | 67 | 1.258% | 1.509 |
| Womens E-Mail | 5,398 | 51 | 0.945% | 1.215 |

Differences subtract no email. Conversion uses percentage points and Newcombe 95% intervals. Spend per assignment includes zeros and uses Welch intervals in dollars. Relative changes divide by the control mean. Intervals are marginal. Holm correction applies to the two conversion tests only. Spend comparisons are descriptive.

| Email | Outcome | Difference [95% CI] | Relative | Method | p | Holm p |
| --- | --- | ---: | ---: | --- | ---: | ---: |
| Mens E-Mail | conversion | +0.708 [+0.351, +1.084] | +128.9% | Pooled z | 0.000118281 | 0.000236562 |
| Womens E-Mail | conversion | +0.395 [+0.067, +0.734] | +71.9% | Pooled z | 0.017958 | 0.017958 |
| Mens E-Mail | spend | +0.905 [+0.325, +1.486] | +150.0% | Welch | 0.00225502 | — |
| Womens E-Mail | spend | +0.612 [+0.081, +1.142] | +101.3% | Welch | 0.0237683 | — |

The primary point estimate corresponds to +7.1 purchases per 1,000 assigned records relative to no email. Interpreting the contrast as an assignment effect requires the published randomization, independent records, consistent follow-up and no interference. It does not establish future profit, a direct comparison of emails or an effect among openers. The low control rate magnifies relative changes.

The [frozen protocol](../docs/experiment_protocol.md) uses two-sided pooled z tests unless an expected cell is below five, in which case it specifies a two-sided Fisher test.

Seed 7112026 · [Configuration](../configs/experiments.json) · [Aggregate evidence](experiments.json)
