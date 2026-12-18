# Risk register

These are prospective risks. Review each at the indicated phase and record evidence or a blocker in the [ledger](../PROJECT_STATUS.md). A passing software check cannot settle a design assumption.

| Risk | Gate and signal | Response and evidence to retain |
| --- | --- | --- |
| Unclear reuse rights | 02 · source version, license or permitted use unclear | Verify provenance, access and redistribution separately. Block historical acquisition if unresolved. Record terms or an explicitly synthetic fallback. |
| Public disclosure | Every change · raw rows, signed links, secrets, small cells or embedded outputs | Inspect proposed Git files, logs, reports and notebooks. Keep sensitive material private. Withhold unsafe outputs and document remediation. |
| Local resource exhaustion | 02 onward · expanded size or peak memory unknown | Recheck disk and RAM, estimate temporary storage and stream columns. Defer Criteo and Spark until measured need and headroom. |
| Wrong unit or denominator | 03–04 · repeated units, missing identifiers, zero confused with missing, post-send filtering | Reconcile all counts and define clustering and missingness. Block unsupported customer-level claims. Retain non-buyers and non-openers. |
| Outcome leakage | Before 04 · prior contrast access, split overlap or uncertain feature timing | Freeze Phase 06 decisions early. Audit access, isolate test outcomes and allowlist baseline features. Label affected analyses exploratory. |
| Invalid randomization inference | 06–10 · allocation unknown, SRM, interference or differential attrition | Verify assignment design, investigate imbalance, mark unavailable tests and withhold unsupported confirmatory claims. |
| False discoveries or poor precision | 07–11 · rare conversions, multiple comparisons, skewed spend or weak CUPED covariate | Prespecify multiplicity and rare-event methods. Retain wide intervals and negative results. Check null behavior and coverage by simulation. |
| Unsupported causal identification | 13–18 · hidden confounding, extreme weights or target mismatch | Review DAG and overlap, report effective sample size, stress-test nuisance errors and record any target change. Stop if identification fails. |
| Optimistic policy value | 20–23 · reused test data, unknown propensities, mismatched coverage or assumed prices | Freeze candidates before scoring, require supported assignment probabilities, compare like budgets and report sensitivity. Require fresh evidence after retuning. |
| Environment drift | 01 and 25 · lock mismatch, native wheel issues or unobserved CI | Re-run locked installation in a clean copy and compare local and CI results. Validate new dependencies separately. Remote CI remains pending. |
| Overstated business impact | 24–26 · synthetic truth, historical estimates or assumed profits presented as live outcomes | Trace every claim to evidence class, baseline, population, interval and artifact. Remove unsupported claims. |
