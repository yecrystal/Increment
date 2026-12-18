# Phase 00 · Project scope and feasibility

## Who makes which decision?

An e-commerce campaign owner must decide whether to send a promotion and which eligible customers to contact under a budget. A customer likely to purchase anyway could rank high on predicted conversion and have very little incremental response. The platform should estimate the change attributable to assignment, quantify its uncertainty and compare feasible targeting rules against simple alternatives.

The MVP is a local, reproducible analysis of a proposed historical randomized source plus controlled synthetic benchmarks. All choices below are proposed pending source and stakeholder review. This is the original planning record. See the subsequent [frozen protocol](experiment_protocol.md) for the design in use.

## Proposed estimands and measurement

| Choice | Working definition | Confirmation required |
| --- | --- | --- |
| Population | Eligible customers in the historical experiment who could have been assigned either arm of the contrast | Eligibility, sampling frame, unit identifiers, clustering and randomization design |
| Primary contrast | Assignment to men's email versus no email | Verify arm codes and probabilities. The label identifies a campaign, with no inferred restriction on customer gender |
| Secondary contrast | Assignment to women's email versus no email | Confirm comparability and prespecify the family of comparisons |
| Primary endpoint | Indicator of at least one qualifying purchase per assigned customer within a common post-assignment window | Verify event definition, observation window and completeness |
| Secondary endpoint | Total spend over the same window per assigned customer, including measured zeros | Verify currency, returns, censoring and distinction between missing and zero |
| Unit | One record per assigned customer if supported by the source | Establish the independent randomization unit before splitting or calculating uncertainty |

Let Y(a) be the potential conversion indicator under assignment a. The primary intention-to-treat (ITT) estimand is E[Y(men's email) − Y(no email)] in the target population. Report the absolute difference in percentage points and relative lift only with a nonzero control rate. Repeat the mean difference for spend in currency units. Keep assigned non-openers and non-visitors in the denominator. Preserve missing outcomes separately and prespecify handling and sensitivity analysis once their meaning is established.

For targeting, estimate the conditional mean difference given pre-assignment X in the same population. An individual's two potential outcomes cannot both be observed. Generalization to a new campaign requires evidence about population and intervention stability.

## Design decisions to freeze

- Prospective planning starts with two-sided α = 0.05 and power = 0.80. Configure baseline conversion, absolute minimum detectable effect (MDE), allocation, guardrails, fixed stopping rule and exposure logging. Baseline and MDE require external justification. Keep these inputs separate from historical design facts.
- Before Phase 04 outcome comparisons, record the Phase 06 protocol decisions and split manifest. Define eligibility, time window, primary inference, missingness, exclusions, rare-event fallback, subgroup rules and amendments. Prespecify Holm adjustment across the two email-versus-control comparisons for joint inference and report raw and adjusted results. Mark additional spend analyses exploratory unless included in a declared testing family.
- Assign independent units to training, validation and sealed policy evaluation sets with a versioned seed and documented allocation. Keep linked units together. Specify the sample for confirmatory ITT separately and prevent any use of sealed outcomes during development. Record prior access and label post hoc findings exploratory.
- Causal interpretation requires well-defined assignment, consistent outcomes, no relevant interference, support for each arm and credible randomization. For observational benchmarks, justify conditional exchangeability with a DAG and measured pre-treatment covariates. Unobserved common causes may prevent identification.

## Functional requirements and evaluation

| Capability | Decision evidence required |
| --- | --- |
| Source and measurement | Trace permitted snapshots to counts and hashes. Reconcile accepted and rejected units. Confirm assignment, feature timing and denominators. |
| Design and diagnostics | Check prospective power by simulation. Inspect duplicates, missingness and standardized differences. Run sample ratio mismatch (SRM) checks only against known expected allocation. Resolve integrity failures before inference. |
| Average effects | Report arm counts, conversion differences and spend means with 95% intervals under the proposed α. Compare analytic, independent-unit bootstrap and design-respecting randomization inference. Preserve nonsignificant findings. |
| Precision | Compare unadjusted ITT, CUPED and regression adjustment using verified pre-treatment information. Assess bias, variance, Type I error and interval coverage across seeded trials with Monte Carlo uncertainty. |
| Causal validation | Separate randomized and confounded simulations. Compare naive, inverse probability weighted, outcome regression, doubly robust (AIPW) and double machine learning estimates on matched targets. Report overlap, effective sample size, bias, RMSE and coverage, including failure scenarios. |
| Targeting | Compare S-/T-learners and causal forests. Score conditional effect error against synthetic truth. Use supported group contrasts, calibration, AUUC and Qini with declared conventions on randomized holdout data. |
| Decision support | Freeze policies before final evaluation. Estimate incremental value against no contact with assignment-aware weighting or cross-fitted doubly robust evaluation, independent-unit uncertainty and cost sensitivity. Surface evidence and limitations in reports and Streamlit. |

## Budget and business interpretation

Start with illustrative **20% coverage**. Coverage, total budget, per-contact cost and value per conversion are configurable assumptions. No business requirement or price has been verified. Compare random selection, conversion ranking and uplift ranking at the same feasible spend or coverage. Show no contact and unconstrained treat-all separately. Specify ties and treatment probabilities for the selected two-arm population before evaluation.

For equal costs, rank by assumed value per conversion × predicted conversion effect − contact cost. Allow unused budget when net benefit is nonpositive. For variable costs, enforce the total budget explicitly and compare against a feasible baseline. Report realized coverage of the rule, estimated incremental conversions, uncertainty and break-even scenarios. Keep measured spend separate from assumed margins or conversion value. No offline estimate establishes realized profit.

## Feasibility and milestones

| Phases | Exit milestone |
| --- | --- |
| 00–04 | Reviewed scope, repeatable environment, permitted Hillstrom snapshot or explicit synthetic fallback, unit contract and reproducible profile after protocol decisions |
| 06–11 | Verified protocol, power checks, assignment diagnostics, randomized effects, resampling and precision assessment |
| 13–18 | Known-truth simulations, identification review and target-aligned causal benchmarks |
| 20–23 | Candidate policies frozen and evaluated together under comparable constraints on a protected sample |
| 24–26 | Streamlit reports, repeatable validation and traceable portfolio evidence |

The [original Hillstrom challenge](https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html) is a source lead from the workbook. See the [source review](data_sources.md) for the verified local snapshot and limits on reuse. If permission is unclear, block historical work and proceed only with clearly labeled synthetic fixtures. See [risks](risk_register.md) and [local resource limits](architecture.md).

The MVP excludes live campaigns, employer data, production serving, cloud infrastructure and claims of realized revenue. Defer Criteo, distributed processing (05), Bayesian and sequential analysis (12), and sensitivity extensions and quasi-experiments (19). Revisit added complexity only with a specific use case and evidence of feasibility.
