# Hillstrom v1 · pre-EDA protocol

Frozen locally on 2026-12-17 before computing assigned-arm outcome summaries. This is the early Phase 06 decision record required by Phase 04. The later Phase 06 design audit remains open. This retrospective exercise has no external preregistration or claim of blindness to published literature.

## Estimand and design

The target population is challenge customers with a purchase in the prior 12 months. Assume one independent customer per record, consistent campaigns, comparable follow-up, random assignment and no interference. Source data cannot verify household clustering, repeated customers, delivery or the exact randomization procedure. [Source review](data_sources.md) documents the published equal thirds and two-week follow-up. Analyze by assigned campaign regardless of receipt, opening, visit or purchase. Use only the eight historical fields in [configuration](../configs/experiment.yaml) as eligible features. Keys are for joining only.

Estimate the average two-week conversion difference under men's email assignment versus no email in eligible customers. Women's email versus no email is secondary. Use both two-sided contrasts in one Holm family at 0.05, with raw and adjusted p-values. Plan pooled two-proportion tests, two-sided Fisher tests if any expected cell is below five, and marginal 95% Newcombe score intervals for risk differences. Treat differences in mean spend per assigned customer with Welch intervals as secondary descriptive results. Visits and subgroup patterns are exploratory. No significance testing in EDA.

## Separation of samples

Use the snapshot ordinal as a proxy unit. Rank all unique positive ordinals by SHA-256 of the UTF-8 split seed, a colon and the decimal ordinal, breaking ties by ordinal. Assign consecutive blocks in configuration order using cumulative percentage cutoffs rounded down. Never use treatment, features or outcomes to choose a split or seed.

- 40% training for descriptive EDA and later model fitting.
- 15% validation for model and policy selection.
- 25% confirmatory for subsequent prespecified average effect analysis only, after design diagnostics.
- 20% policy test for final comparison of frozen models, costs, cutoffs and ties only.

These are project choices balancing development and untouched evaluation samples. They provide no guarantee of precision. Do not reroll for imbalance. Keep membership and the full local store private. Export only training rows for EDA, verify the export against the locked manifest and use an isolated in-memory connection. The notebook receives aggregates. This is software isolation on a shared local machine, not OS access control.

## Metric dictionary and quality rules

For each assigned arm let n be the number of training units. Visit and conversion rates equal their indicator sums divided by n. Spend per assigned unit equals the two-week dollar sum divided by n, including zeros. Report arm counts and numerators, Wilson 95% intervals for proportions, and approximate 95% normal intervals using sample standard errors for mean spend. Sparse, right-skewed purchases may limit the normal approximation. These marginal intervals describe arms only. Absolute lift is the arm mean minus the control mean, scaled by 100 for percentage points on rates. Relative lift divides that raw difference by the control mean. Zero denominators yield undefined values. Do not infer an effect from arm interval overlap.

Keep zeros, ties, high spends and identical feature profiles. No imputation or trimming. Inspect zero counts, the overall 99th percentile and maximum spend, and baseline category counts. Report group sizes, sample means and standardized differences for numeric covariates and each category indicator. Divide treatment minus control by the square root of the mean of both sample variances. Zero variance or fewer than two units means undefined. Flag absolute SMD at least 0.10 for investigation, never for exclusion. Any missing required field, unknown assignment, quarantine, duplicate key or failed reconciliation blocks reporting pending review. Missing exposure is structural.

## Access and amendments

Prior access was limited to source documentation, external design references, schema and precision checks, assignment counts, missingness, validation and storage reconciliation. No arm outcome comparison was run on the snapshot before this freeze. Automated validation touches outcome fields across all partitions. Treat any future unplanned outcome access as exploratory and document the scope. Record amendments in the project ledger with rationale, prior access and a new protocol version. Never replace the v1 lock to accommodate a result.

Prospective defaults are distinct from the historical design. Use a fixed horizon with proposed equal allocation, two-sided alpha 0.05 and power 0.80. Specify baseline, absolute MDE, contact budget and cost before sizing. Define complaint and opt-out guardrails with thresholds before launch, log assignment and actual exposure separately, and avoid optional stopping. No prospective campaign is underway.
