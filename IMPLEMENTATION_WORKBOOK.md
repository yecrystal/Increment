# Increment — Technical Implementation Workbook v0.2

Customer Experimentation & Causal Intelligence Platform

27 phases | VS Code + Codex edition | December 2026

**Repository:** https://github.com/yecrystal/Increment.git

**Evidence status:** Remote existence verified 17 Dec 2026; no branches. All phases planned. No implementation, datasets, results or deployment verified.

Read this workbook together with `AGENTS.md` and `PROJECT_STATUS.md`. Start with phases 00–01 only. See Appendix D for agent rules.

## BUILD PROTOCOL — Start here: Codex execution checklist

### 1 / OPEN THE WORKSPACE

Clone https://github.com/yecrystal/Increment.git into a new folder only if no local clone exists. Open the repository root in VS Code. Remote inspected 17 Dec 2026: public, no branches, default branch main. Recheck at runtime; never overwrite local work.

### 2 / SUPPLY THE SPECIFICATION

Place IMPLEMENTATION_WORKBOOK.md at the repository root. Ask Codex to read it and implement phases 00–01 only. Create root AGENTS.md for persistent project instructions. See Appendix D for the operating contract.

### 3 / STANDARDIZE THE ENVIRONMENT

Use uv and Python 3.12 as proposed defaults; check local tools, architecture and dependency compatibility. Use one pyproject.toml and uv.lock, with a src layout and .venv. Run uv sync --locked, uv run pytest, uv run ruff check . and uv run ruff format --check . after configuration. Add mypy with a scoped check.

### 4 / DIRECTORY CONTRACT

src/increment/, configs/, pipelines/, tests/, notebooks/, reports/, docs/, database/ and local artifacts/. Ignore raw/interim/processed data, local databases, credentials and model outputs; track only safe provenance manifests and synthetic fixtures.

### 5 / EACH PHASE

Inspect state → explain plan → implement scoped files → execute tests → record evidence → review acceptance. No phase is accepted without evidence. Do not push, merge, force-update or overwrite user work without explicit approval.

### 6 / PROGRESS LEDGER

PROJECT_STATUS.md records all phases, status (planned/in progress/blocked/accepted/deferred), exact commands and results, versions, evidence paths, risks and next action. A local test pass is not a remote CI pass.

### 7 / MVP BEFORE EXTENSIONS

Core: Hillstrom, A/B, CUPED, known-truth simulation, IPW/AIPW, DML, uplift/causal forests, held-out policy value and dashboard. Defer Criteo scale, Spark, Bayesian/sequential methods and quasi-experiments. Add Make targets only when the underlying workflows exist.

## PHASE 00 / PLANNED — Planning and feasibility

### 01 / Objective

Define a decision-science product that estimates incremental impact, not ordinary conversion propensity.

### 02 / Build in this order

1. Adopt email marketing as the MVP: whether to send an email and to whom. No real campaign or customer data from an employer is required.
2. Primary outcome: user-level conversion; secondary: spend per assigned customer. Prespecify men’s email versus no email as the initial contrast, with women’s email secondary. Use ITT and confirm source timing/design.
3. Define prospective defaults (two-sided alpha 0.05, power 0.80; baseline/MDE configurable) and illustrative policy coverage of 20%, with cost/value configurable and explicitly assumed.
4. Document scope, architecture, dataset rights, local compute limits and non-goals; freeze analysis protocol and split strategy before inspecting outcome differences or tuning models.
5. Create the phase ledger and evidence registry; mark all phases planned except work actually in progress. Record assumptions as proposed until reviewed.

### Deliverables and repository paths

docs/project_scope.md; docs/architecture.md; docs/risk_register.md; PROJECT_STATUS.md; README.md

### Validation and measurable outputs

Review decision question, estimand, outcome definitions, source feasibility, baseline policies and scope.

### Acceptance criteria

MVP and assumptions documented and reviewed; no fabricated business claims.

### Learning and interview focus

Distinguish prediction, intervention effect and business decision.

## PHASE 01 / PLANNED — Repository initialization

### 01 / Objective

Establish a reproducible package and safe Git workflow in the existing GitHub repository.

### 02 / Build in this order

1. Inspect pwd, git status, git remote -v, git branch --show-current and git ls-remote --heads origin (if configured). Clone only if needed; do not nest repositories. If the clone is unborn, use local main for the bootstrap; otherwise preserve history and use a new feature branch if safe.
2. Inspect python3 --version, uname -m and uv --version. Use Python 3.12 provisionally; resolve compatible dependencies. If uv is unavailable, explain installation and request permission rather than changing system tools silently.
3. Configure pyproject.toml, uv.lock, .python-version, src/increment, dev dependencies (pytest, Ruff, mypy) and VS Code interpreter .venv. Start with NumPy, pandas, SciPy, statsmodels, DuckDB, PyArrow and PyYAML; add ML/UI packages when needed.
4. Create AGENTS.md, README, project ledger, .gitignore, .env.example, Makefile (setup/test/lint/check only initially) and GitHub Actions workflow. Track safe manifests, not raw data, databases, credentials or models.
5. Run locked install, package import, fixture test, lint, format, type and secret checks; test a clean local copy if possible. Report remote CI as pending until an authorized push and observed run. Review diff and proposed commit before pushing.

### Deliverables and repository paths

AGENTS.md; README.md; PROJECT_STATUS.md; pyproject.toml; uv.lock; .python-version; .gitignore; Makefile; .env.example; .github/workflows/ci.yml; tests/

### Validation and measurable outputs

Locked installation, import, real fixture test, lint/format/type checks, staged-file audit; clean-copy and CI status.

### Acceptance criteria

Local checks pass; clean-clone and remote CI evidence recorded when available. No private data or secrets committed.

### Learning and interview focus

Reproducibility requires data, code, configuration and environment versions.

## PHASE 02 / PLANNED — Data acquisition and governance

### 01 / Objective

Obtain real historical randomized data and explicitly labeled synthetic data.

### 02 / Build in this order

1. Review original Hillstrom dataset and reuse terms; use a permitted snapshot or adapter; inspect actual treatment labels and pre-treatment covariates. Do not assume a public download grants redistribution rights.
2. Keep Criteo as a deferred extension; verify official release/version, terms, assignment versus exposure, and resource feasibility before acquisition.
3. Write adapters preserving immutable raw files, source URL, version, retrieval date, SHA-256 and row count. Avoid copying raw data into reports or logs.
4. Map fields to a common dictionary; record unavailable IDs, costs, experiment IDs and dates rather than inventing them. Track only safe provenance manifests.
5. If rights/access fail, use a documented synthetic fixture and mark historical analysis blocked. Do not present fallback results as historical.

### Deliverables and repository paths

src/increment/ingestion/; pipelines/acquire.py; data/manifests/; docs/data_sources.md

### Validation and measurable outputs

Check source rights, hashes, schema, actual counts, nulls and treatment categories.

### Acceptance criteria

Permitted immutable snapshot or explicit synthetic fallback; no unauthorized redistribution.

### Learning and interview focus

Assignment differs from exposure; documentation is not a substitute for schema inspection.

## PHASE 03 / PLANNED — Data contracts and storage

### 01 / Objective

Build a reliable unit-level experiment table.

### 02 / Build in this order

1. Define experiment_id, unit_id (row ID if no true ID), assignment, outcome, covariates, optional exposure, source and version.

2. Write validation for arm codes, binary outcomes, nonnegative spend where defined, duplicates, missing values and known timing.

3. Load cleaned Parquet and DuckDB tables; use stable keys and quarantine malformed records.

4. Keep covariates separate from outcomes/exposure; never deduplicate different people using feature equality alone.

5. Test idempotent loads and reconcile accepted/rejected counts; retain transformation lineage.

### Deliverables and repository paths

src/increment/data/; database/schema.sql; pipelines/etl.py; docs/data_dictionary.md

### Validation and measurable outputs

Count reconciliation, type/range tests, rerun equivalence, schema drift detection.

### Acceptance criteria

One analysis row per declared unit or documented aggregation; no unexplained drops.

### Learning and interview focus

Unit-of-analysis errors can invalidate confidence intervals.

## PHASE 04 / PLANNED — Exploratory analysis and product metrics

### 01 / Objective

Understand data quality and business denominators without compromising confirmatory evaluation.

### 02 / Build in this order

1. Before comparing outcome differences, record Phase 06 protocol decisions and lock independent unit splits for later uplift/policy evaluation. Keep final policy test outcomes inaccessible to exploratory model selection.
2. Profile group sizes, pre-treatment features, missingness and outcome sparsity on permitted exploratory data; keep confirmatory contrasts prespecified.
3. Define conversion rate, visit rate, spend per assigned unit, absolute/relative lift and zero-denominator behavior. Compute arm summaries via SQL on the appropriate analysis split.
4. Check covariate balance with standardized mean differences. Inspect outliers, zero inflation, subgroup size and missing versus zero; predefine handling.
5. Record sampling limitations; freeze metric dictionary before confirmatory testing. Document any prior outcome access and label exploratory analyses accordingly.

### Deliverables and repository paths

notebooks/01_eda.ipynb; database/queries/metrics.sql; reports/eda.md; versioned split manifest

### Validation and measurable outputs

Arm totals and numerators reconcile; uncertainty and denominators visible; no test-set tuning.

### Acceptance criteria

Reproducible EDA; no causal conclusions from raw segment associations; confirmatory design recorded.

### Learning and interview focus

Revenue per visitor conditions on a post-treatment event and can bias total-effect interpretation.

## PHASE 05 / PLANNED — Distributed processing (optional scale track)

### 01 / Objective

Demonstrate Spark only where data volume justifies it.

### 02 / Build in this order

1. Start with DuckDB/Polars reference results on the same Criteo snapshot or fixed sample.

2. Configure local PySpark and Java versions; read Parquet with explicit schema and column pruning.

3. Implement groupBy, joins and window functions only for meaningful transformations; inspect explain plans and avoid unnecessary shuffles.

4. Compare row counts, arm aggregates and null behavior against reference within tolerance.

5. Benchmark runtime, memory, partition counts and hardware on identical data; keep Spark optional if it is slower or unavailable.

### Deliverables and repository paths

src/increment/data/spark_etl.py; reports/scale_benchmark.md

### Validation and measurable outputs

Parity checks; partition and runtime logs; documented sample/full scope.

### Acceptance criteria

Spark results match reference; no claim of distributed cluster if local mode only.

### Learning and interview focus

Distributed computing is a trade-off, not a guaranteed speedup.

## PHASE 06 / PLANNED — Experimental design and estimands

### 01 / Objective

Define what is being estimated before computing significance.

### 02 / Build in this order

1. Freeze the protocol before Phase 04 outcome comparisons (then verify it here): Hillstrom men’s email versus no email primary; women’s email secondary or multiplicity-adjusted. Verify actual arm labels.
2. Set primary endpoint, analysis unit, intention-to-treat (ITT), outcome window, target population and missing-data rule.
3. For prospective experiments record allocation, two-sided alpha 0.05 and power 0.80 as proposed defaults, configurable MDE/baseline, guardrails, fixed stopping and exposure logging.
4. For historical data record published design and unknown allocation or clustering; do not invent details. Keep historical analysis separate from prospective design.
5. Create versioned config and protocol. Freeze independent unit splits for model training/validation/policy evaluation; log any amendments and outcome access.

### Deliverables and repository paths

docs/experiment_protocol.md; configs/experiment.yaml; split manifest

### Validation and measurable outputs

Review estimand and timing; confirm no post-treatment features and no held-out policy outcome access.

### Acceptance criteria

Protocol frozen before confirmatory evaluation; limitations and deviations stated.

### Learning and interview focus

ITT compares assigned groups, not people who complied with assignment.

## PHASE 07 / PLANNED — Power and sample-size engine

### 01 / Objective

Calculate experiment feasibility using explicit assumptions.

### 02 / Build in this order

1. Implement independent two-proportion sample-size calculation via statsmodels or a validated formula; expose baseline rate, absolute MDE, alpha, power and allocation.

2. Add continuous-outcome Welch approximation using variance assumptions; document cluster design effect only if applicable.

3. Build power curves and test invalid rates, zero effects and extreme inputs.

4. Simulate Bernoulli experiments at proposed sample sizes to check approximate power and false positive rate.

5. Create CLI or Streamlit form; distinguish planned prospective sample size from historical sample size.

### Deliverables and repository paths

src/increment/experiments/power.py; tests/test_power.py; reports/power.md

### Validation and measurable outputs

Compare against statsmodels/reference; Monte Carlo intervals; units of MDE explicit.

### Acceptance criteria

Known examples match; planned assumptions documented; no retrospective observed-power interpretation.

### Learning and interview focus

MDE and power determine precision, not whether an observed effect is true.

## PHASE 08 / PLANNED — Assignment diagnostics and SRM

### 01 / Objective

Verify experiment integrity before effect estimation.

### 02 / Build in this order

1. Implement deterministic hash assignment for simulated/prospective trials; persist experiment salt/version and assignment logs.

2. Validate no cross-arm duplicate units; check counts against known allocation if available.

3. Implement chi-square sample ratio mismatch (SRM) for known expected proportions; use appropriate tests for small counts.

4. Measure covariate balance and missing outcomes by arm; identify exposure differences as diagnostics only.

5. Inject incorrect ratios and duplicated IDs in synthetic fixtures; block confirmatory report on unresolved design problems.

### Deliverables and repository paths

src/increment/experiments/diagnostics.py; tests/test_assignment.py; reports/diagnostics.md

### Validation and measurable outputs

Known null and injected SRM cases; balance tables and missingness checks.

### Acceptance criteria

Allocation known or SRM marked unavailable; no silent exclusions.

### Learning and interview focus

A significant SRM flags integrity problems; it is not an adjustment method.

## PHASE 09 / PLANNED — Frequentist A/B and multi-arm testing

### 01 / Objective

Estimate average randomized intervention effects with uncertainty.

### 02 / Build in this order

1. Compute ITT difference in conversion proportions and per-unit spend means; show control/treatment counts and absolute effects.

2. Implement two-proportion tests and suitable intervals; use Welch or bootstrap for continuous spend, retaining zeros.

3. For multiple email arms, predefine comparisons and Holm correction; report adjusted and unadjusted p-values.

4. Handle rare outcomes and small arms with appropriate exact or randomization-based alternatives; do not silently switch methods after observing significance.

5. Produce reproducible arm report with confidence intervals, relative lift where baseline nonzero, and business interpretation.

### Deliverables and repository paths

src/increment/experiments/frequentist.py; reports/ab_results.md

### Validation and measurable outputs

Hand-calculated fixtures; compare scipy/statsmodels; verify sign and denominator.

### Acceptance criteria

Report effects, intervals, assumptions and nonsignificant results, not only p-values.

### Learning and interview focus

Statistical significance differs from business value; randomization supports identification.

## PHASE 10 / PLANNED — Bootstrap and randomization inference

### 01 / Objective

Measure uncertainty robustly and verify estimator behavior.

### 02 / Build in this order

1. Implement seeded resampling at independent unit level (cluster level if randomized by cluster).

2. Bootstrap differences in means/proportions with documented interval method; record replicates and Monte Carlo precision.

3. Implement permutation tests that respect original assignment scheme where known; otherwise label simulated randomization test assumptions.

4. Use synthetic null/non-null data to check coverage, rejection rate and stability with sample size.

5. Compare with analytic intervals; explain discrepancies for rare/skewed outcomes.

### Deliverables and repository paths

src/increment/experiments/resampling.py; tests/test_resampling.py; reports/uncertainty.md

### Validation and measurable outputs

Coverage and Type I error with Monte Carlo uncertainty; reproducible seeds.

### Acceptance criteria

Resampling respects independence/assignment; outputs not misrepresented as exact.

### Learning and interview focus

Bootstrap and permutation answer different statistical questions.

## PHASE 11 / PLANNED — CUPED and regression adjustment

### 01 / Objective

Improve precision using only pre-treatment information.

### 02 / Build in this order

1. Select documented pre-treatment covariate such as prior spend/history if available; confirm timing and avoid visit/exposure or outcomes.

2. Estimate CUPED theta = Cov(Y,X)/Var(X) using a prespecified pooled approach or independent fitting; center X and compute adjusted outcome.

3. Compare unadjusted ITT with CUPED and regression adjustment; use appropriate standard errors and cross-fitting for learned adjustment.

4. Run repeated synthetic randomized experiments with different covariate correlations; compare bias, variance and CI coverage.

5. Estimate variance ratio and equivalent sample-size reduction under stated assumptions; do not claim observed live efficiency gains.

### Deliverables and repository paths

src/increment/experiments/cuped.py; reports/variance_reduction.md

### Validation and measurable outputs

Null/constant-covariate tests; repeated-simulation bias/variance/coverage; actual historical effect report if applicable.

### Acceptance criteria

No post-treatment inputs; precision improvement measured or negative result retained.

### Learning and interview focus

CUPED changes precision, not the causal estimand; percent variance reduction is not percent lift.

## PHASE 12 / PLANNED — Bayesian and sequential methods (extension)

### 01 / Objective

Explore alternative inference without invalid optional stopping.

### 02 / Build in this order

1. Implement beta-binomial posterior for conversion using disclosed prior; sample treatment-control differences and report credible intervals.

2. Compare sensitivity to priors, particularly rare events; distinguish posterior probability from p-value.

3. For sequential monitoring implement a documented alpha-spending/group-sequential rule with planned looks; avoid naive repeated fixed-horizon tests.

4. Simulate null and alternatives across stopping rules; record error, power and expected sample size.

5. Keep fixed-horizon analysis primary unless sequential protocol validated; skip extension if scope tight.

### Deliverables and repository paths

src/increment/experiments/bayesian.py; sequential.py; reports/optional_methods.md

### Validation and measurable outputs

Prior sensitivity and simulated repeated-look error rate.

### Acceptance criteria

No claim of valid stopping without calibration; clearly separate Bayesian and frequentist results.

### Learning and interview focus

A credible interval is not a frequentist confidence interval.

## PHASE 13 / PLANNED — Synthetic causal benchmark

### 01 / Objective

Create known counterfactual truth for estimator validation.

### 02 / Build in this order

1. Generate seeded X, potential outcomes Y0/Y1, heterogeneous tau(X), and binary treatment using randomized and confounded propensity scenarios.

2. For binary outcomes use valid probabilities and shared/independent random draws with documented target; calculate true expected ATE/CATE from generator.

3. Generate observed Y = T*Y1 + (1-T)*Y0; keep potential outcomes inaccessible to training and used only for scoring.

4. Add poor-overlap, unmeasured-confounding, rare-outcome and null scenarios; save configs and versioned seeds.

5. Compare naive estimate to known truth; repeat simulations across seeds and sample sizes.

### Deliverables and repository paths

src/increment/simulation/dgp.py; configs/simulation.yaml; reports/simulation_design.md

### Validation and measurable outputs

Truth checks, deterministic seeds, treatment overlap and effect sign tests.

### Acceptance criteria

Synthetic data isolated; benchmark can recover known truth under appropriate assumptions.

### Learning and interview focus

Counterfactual truth is available in simulation, not individual-level historical data.

## PHASE 14 / PLANNED — Causal DAGs and identification

### 01 / Objective

Formalize assumptions for observational estimates.

### 02 / Build in this order

1. Draw DAG linking pre-treatment behavior X, assignment T, outcome Y and possible unmeasured U; distinguish mediator/exposure and collider.

2. Define ATE, ATT or CATE with target population, consistency, exchangeability, positivity and interference assumptions.

3. Use DoWhy to model and identify backdoor adjustment where justified; explicitly state why identification fails with unmeasured confounding.

4. Write feature allowlist and timing table; exclude descendants of treatment and outcomes.

5. For historical randomized data use known assignment design as benchmark; do not invent observational assignment facts.

### Deliverables and repository paths

docs/causal_assumptions.md; src/increment/causal/graph.py; diagrams/causal_dag.mmd

### Validation and measurable outputs

Graph review; adjustment set and unsupported assumptions documented.

### Acceptance criteria

Estimand and assumptions explicit before observational fitting; stop if not identifiable.

### Learning and interview focus

A DAG represents assumptions; it does not prove them from data.

## PHASE 15 / PLANNED — Observational benchmark design

### 01 / Objective

Evaluate how selection bias changes causal estimates.

### 02 / Build in this order

1. Use synthetic DGP with confounding for ground truth; optionally induce covariate-dependent selection from randomized dataset without using outcomes.

2. Freeze an independent randomized holdout and define target population; if selection changes X distribution, standardize reference to the same target or label mismatch.

3. Log selection mechanism and resulting overlap; preserve original assignment probabilities where documented.

4. Split analysis/training/validation by independent units; ensure no duplicate leaks across subsets.

5. Compare naive contrasts and adjusted estimates, reporting benchmark sampling uncertainty and simulation truth separately.

### Deliverables and repository paths

src/increment/causal/benchmark.py; reports/observational_design.md

### Validation and measurable outputs

Selection mechanism known, no outcome-dependent sampling, target/population alignment.

### Acceptance criteria

Truth or reference clearly distinguished; no claim that historical individual causal effects are known.

### Learning and interview focus

A randomized reference estimate has sampling error and may target a different population.

## PHASE 16 / PLANNED — Propensity scores and IPW

### 01 / Objective

Adjust measured confounding and diagnose overlap.

### 02 / Build in this order

1. Fit logistic propensity baseline using pre-treatment X only; compare nonlinear model on training folds if helpful.

2. Generate out-of-fold propensities; plot treatment/control distributions and check calibration/overlap.

3. Implement inverse probability weighting for ATE and optional ATT; document normalized vs unnormalized weights.

4. Calculate standardized differences and effective sample size (sum w)^2 / sum(w^2); predefine trimming/clipping sensitivity and changed estimand.

5. Compare naive, weighted and optional matched estimates on synthetic truth and target-aligned reference.

### Deliverables and repository paths

src/increment/causal/propensity.py; ipw.py; reports/overlap.md

### Validation and measurable outputs

Weights finite; balance, ESS, extremes, bias and uncertainty reported.

### Acceptance criteria

No unsupported extrapolation; report failure when overlap inadequate.

### Learning and interview focus

Propensity prediction accuracy is not the goal; balance and positivity are.

## PHASE 17 / PLANNED — Outcome regression and doubly robust

estimation

### 01 / Objective

Estimate average effects using outcome and propensity nuisance models.

### 02 / Build in this order

1. Fit separate outcome regressions m1(X), m0(X) on training folds; generate out-of-fold predictions.

2. Compute g-computation average m1-m0 and AIPW pseudo-outcome m1-m0 + T(Y-m1)/e - (1-T)(Y-m0)/(1-e).

3. Use cross-fitting so each row is predicted by models not trained on it; define propensity handling before evaluating.

4. Test correct/misspecified nuisance scenarios on synthetic benchmark, including both misspecified.

5. Estimate uncertainty using appropriate influence-function or resampling methods; report estimand, bias and overlap limitations.

### Deliverables and repository paths

src/increment/causal/aipw.py; reports/doubly_robust.md

### Validation and measurable outputs

Hand-calculated pseudo-outcomes; bias, RMSE and interval coverage.

### Acceptance criteria

No leakage; uncertainty validated; double robustness not treated as immunity to hidden confounding.

### Learning and interview focus

AIPW can be consistent under suitable conditions when one nuisance model is correct.

## PHASE 18 / PLANNED — Double Machine Learning

### 01 / Objective

Estimate effects with flexible nuisance models and orthogonal scores.

### 02 / Build in this order

1. Choose target model/estimand: partially linear constant effect or appropriate binary-treatment ATE/CATE implementation.

2. Fit treatment and outcome nuisance models using cross-fitting with reproducible folds; start with simple regressors/classifiers.

3. Implement residualization baseline or use EconML estimator with documented assumptions; compare with AIPW for matched estimands.

4. Run synthetic experiments varying nonlinearity and nuisance quality; track estimation error and coverage.

5. Record hyperparameters, model fit diagnostics and limitations; use held-out evaluation and avoid comparing unlike estimands.

### Deliverables and repository paths

src/increment/causal/dml.py; reports/dml.md

### Validation and measurable outputs

Cross-fit fold checks; null and known-effect simulations; baseline comparison.

### Acceptance criteria

Estimator targets declared quantity; no claim of universal robustness.

### Learning and interview focus

Orthogonality reduces sensitivity to nuisance errors under assumptions, not to arbitrary confounding.

## PHASE 19 / PLANNED — Sensitivity analysis and quasi-experiments

(extension)

### 01 / Objective

Evaluate robustness and learn when alternative designs apply.

### 02 / Build in this order

1. Run placebo treatment, random common cause or simulated omitted confounder sensitivity using documented DoWhy checks.

2. Vary overlap thresholds, nuisance learners and adjustment sets justified by DAG; report effect ranges.

3. For difference-in-differences use a separate suitable pre/post panel or synthetic panel, not a single cross-sectional marketing dataset.

4. Define treated/control groups, parallel trends, no anticipation and appropriate clustering; plot event-study leads/lags and check limitations.

5. Treat synthetic control or DiD as optional separate analysis; no causal assertion based solely on a failed refutation test.

### Deliverables and repository paths

src/increment/causal/sensitivity.py; reports/robustness.md

### Validation and measurable outputs

Sensitivity plots and assumption register; optional DiD known-truth check.

### Acceptance criteria

Limitations visible; unsupported designs skipped.

### Learning and interview focus

Refutation tests can reveal problems but cannot verify absence of all bias.

## PHASE 20 / PLANNED — Uplift baselines and meta-learners

### 01 / Objective

Predict heterogeneous incremental response, not raw propensity.

### 02 / Build in this order

1. Split units into train/validation/test before training; preserve treatment balance and prevent duplicate leakage.

2. Fit conversion-only baseline and S-/T-learners using logistic or gradient boosting models; compute predicted difference in potential outcomes.

3. Implement X-/R-learners only if helpful; use treatment propensities and out-of-fold nuisance models as required.

4. For Hillstrom start binary contrast; multi-arm later with separate arm effects and coherent costs.

5. Store scores and artifacts; compare validation uplift metrics rather than individual true effects on historical data.

### Deliverables and repository paths

src/increment/uplift/meta_learners.py; experiments/uplift/; models/

### Validation and measurable outputs

Output bounds for probability differences; synthetic CATE error; validation AUUC/Qini.

### Acceptance criteria

Models fit only training units; test held out; no individual effect truth claim.

### Learning and interview focus

High probability of conversion does not imply high treatment benefit.

## PHASE 21 / PLANNED — Causal forests and heterogeneous effects

### 01 / Objective

Benchmark flexible treatment-effect estimation.

### 02 / Build in this order

1. Fit EconML CausalForestDML or equivalent with discrete treatment and suitable nuisance models; confirm library contract/version.

2. Tune complexity on validation; enforce adequate treatment/control support per region and avoid post-treatment features.

3. Compare subgroup effects and calibration bins on held-out data; use honest or independent estimation where applicable.

4. On synthetic data measure PEHE/RMSE against known CATE; on randomized historical data use group-level uplift evidence and uncertainty.

5. Report feature heterogeneity descriptively, not as proven causal effect of a feature.

### Deliverables and repository paths

src/increment/uplift/forest.py; reports/heterogeneity.md

### Validation and measurable outputs

Support, calibration, synthetic truth error and held-out uplift metrics.

### Acceptance criteria

Forest retained only if justified vs simpler learner; uncertainty and support reported.

### Learning and interview focus

CATE is a conditional average, not an observed individual counterfactual.

## PHASE 22 / PLANNED — Uplift and policy evaluation

### 01 / Objective

Compare candidate targeting models on independent randomized observations.

### 02 / Build in this order

1. Freeze score models and ranking policy before opening test set; sort by predicted uplift and define tie handling.

2. Compute uplift/Qini curves and AUUC with documented convention and propensity correction when allocation unequal; compare random and conversion-only baseline.

3. Estimate held-out policy value via known assignment probabilities (IPW or cross-fit DR) and uncertainty; do not evaluate using in-sample scores.

4. For calibration, group by predicted uplift and estimate observed treatment-control contrasts with adequate counts.

5. Report sample sizes, confidence intervals, policy coverage and negative results; avoid tuning on test curves.

### Deliverables and repository paths

src/increment/uplift/evaluate.py; reports/uplift_benchmark.md

### Validation and measurable outputs

Metric fixture checks; random policy reference; bootstrap whole independent units; held-out artifacts.

### Acceptance criteria

Reproducible evaluation with known propensity or explicit limitations.

### Learning and interview focus

AUUC/Qini measure ordering; policy value answers a decision question.

## PHASE 23 / PLANNED — Budget-constrained decision optimization

### 01 / Objective

Turn treatment estimates into transparent intervention policies.

### 02 / Build in this order

1. Define assumed intervention cost and outcome value; use observed spend only where available; conversion value is not realized revenue.

2. Compute estimated incremental net benefit = value*tau - cost; choose no treatment when benefit nonpositive.

3. Compare random, treat-all (unconstrained reference), conversion ranking and uplift ranking at identical budget/coverage.

4. For equal costs, rank positive net benefit; for variable costs use explicit constrained optimization, compare a simple feasible baseline.

5. Evaluate held-out policy value with uncertainty; sweep cost and budget assumptions and report break-even points.

### Deliverables and repository paths

src/increment/policy/optimize.py; reports/policy_value.md

### Validation and measurable outputs

Budget feasibility, toy known optimum, estimated incremental effect and sensitivity.

### Acceptance criteria

No policy exceeds budget; no simulated or estimated profit presented as realized.

### Learning and interview focus

Optimization inherits uncertainty and assumptions of the causal estimates.

## PHASE 24 / PLANNED — Dashboard and analysis API

### 01 / Objective

Expose reproducible results for a business and technical audience.

### 02 / Build in this order

1. Build Streamlit pages for experiment design, diagnostics, arm results, causal estimates, uplift curves and policy value.

2. Read versioned results instead of silently fitting on test data; label historical, simulated and planned evidence.

3. Add inputs for MDE, alpha, power, budget and cost with validation; show uncertainty and denominators.

4. Optionally expose FastAPI read-only result endpoints and job status; protect raw data and secrets.

5. Create screenshots and an end-to-end demo using approved datasets/fixtures; test empty, invalid and unavailable states.

### Deliverables and repository paths

app/streamlit_app.py; api/ (optional); docs/demo.md

### Validation and measurable outputs

UI outputs match saved report; invalid inputs and missing results tested.

### Acceptance criteria

Dashboard reproducible and honest about evidence class; no fake customer traffic.

### Learning and interview focus

An experiment platform should make decision assumptions and uncertainty visible.

## PHASE 25 / PLANNED — Reproducibility and engineering tests

### 01 / Objective

Make estimators, pipelines and reports reliable.

### 02 / Build in this order

1. Track config, code SHA, data hash, split, seeds, dependency versions and estimator metrics with manifest files; MLflow is an optional extension.
2. Write unit tests for formulas, metric signs, AIPW, assignment, costs and budget constraints; include null and known-effect fixtures.
3. Add contract, integration and reproducibility tests for ETL, splits, reports and dashboard; inject missing arms/poor overlap.
4. Run repeated Monte Carlo statistical validation separately from deterministic CI; report tolerance and Monte Carlo error.
5. Build Docker image if useful, verify uv sync --locked and CI lint/tests; execute clean-clone smoke demo. Record actual CI runs only after authorized push; do not publish restricted data or artifacts.

### Deliverables and repository paths

tests/; Dockerfile (if used); .github/workflows/; docs/reproducibility.md

### Validation and measurable outputs

CI result, deterministic fixtures, repeat-run differences, statistical simulation checks.

### Acceptance criteria

Critical failures block release; clean run regenerates report within tolerance.

### Learning and interview focus

A passing test suite does not by itself establish identification or statistical validity.

## PHASE 26 / PLANNED — Final report and portfolio delivery

### 01 / Objective

Consolidate evidence and prepare two defensible resume bullets.

### 02 / Build in this order

1. Freeze final config and collect data profile, design diagnostics, experiment effects, variance reduction, causal benchmarks, uplift and policy results.

2. Build result ledger with baseline, numerator/denominator, estimate, interval, evidence class, dataset/split and artifact path.

3. Write README, architecture diagram, dataset card, methodology, limitations and quick start; include actual demo screenshots only.

4. Draft two PAR bullets: A/B testing and causal inference; insert only measured results with accurate qualifiers.

5. Rehearse explaining ITT, SRM, CUPED, DAGs, overlap, AIPW, DML, uplift, policy value and failure cases; update PROJECT_STATUS.md.

### Deliverables and repository paths

reports/final_evaluation.md; README.md; docs/resume_bullets.md; docs/interview_guide.md

### Validation and measurable outputs

Recompute every headline metric; clean-clone review; check source rights and no restricted data.

### Acceptance criteria

Evidence links resolve, negative results retained, local vs public deployment labeled.

### Learning and interview focus

Defensible decisions and limitations outweigh a long list of methods.

## APPENDIX A — Architecture and dependency gates

Approved sources
Immutable snapshots, manifests and validation


Data engineering
Typed experiment table and unit-level metrics


Core analytics
ITT, diagnostics, CUPED and causal estimation


Decision layer
Uplift ranking, budget-aware policy and held-out evaluation


Delivery
Versioned reports, Streamlit, tests and CI


Foundation / 0–4
Approved source, repeatable schema and ETL, data profile.

Core / 5–12
Optional Spark parity; protocol, diagnostics, A/B, resampling and CUPED; optional advanced inference.

Advanced / 13–18
Known-truth simulation, identification, propensity, AIPW and DML.

Delivery / 19–25
Optional robustness, uplift, policy evaluation, dashboard and CI.

Portfolio / final
Frozen evidence registry, honest resume bullets and reproducible demo.

## APPENDIX B — Evaluation and evidence rules

Randomized experiment
Primary: user-level ITT conversion difference between prespecified arms. Report assignment counts, absolute
percentage-point difference, relative lift when defined, CI and correction. Never condition ITT on exposure.

Precision and design
Power/MDE for prospective design; CUPED only with pre-treatment data. Compare repeated simulation
variance, bias, Type I error and CI coverage with Monte Carlo error.

Causal identification
Report estimand, target population, DAG, timing, consistency, exchangeability, overlap and interference.
AIPW/DML do not resolve hidden confounding.

Uplift validation
Train/validation/test separate. Use synthetic CATE truth only on synthetic data; on historical randomized test
use group uplift, AUUC/Qini with declared convention and held-out policy value.

Business evidence
Use recorded spend if available; simulated conversion values, costs and profits explicitly assumed. Compare
policies at the same budget and report uncertainty. No claim of commercial deployment or realized revenue.

Dataset limitations
Hillstrom and Criteo are historical third-party experiments. Confirm actual source versions and assignment
probabilities. Do not claim personally running live A/B tests.

Evidence ledger fields
Metric | definition | source/hash | split | N | baseline | result | interval | assumptions | evidence class | artifact path.
Use measured offline / historical randomized / synthetic / estimated policy / system test / target labels.

## APPENDIX C — Sources and resume evidence

### Historical randomized sources

Hillstrom original challenge: https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html

### Dataset catalogs

https://www.tensorflow.org/datasets/catalog/hillstrom | https://ailab.criteo.com/criteo-uplift-prediction-dataset/

### Method references

https://www.pywhy.org/dowhy/ | https://www.pywhy.org/EconML/ | https://www.statsmodels.org/ | https://spark.apache.org/docs/latest/

### Verification rule

Verify package compatibility, dataset access and reuse terms before implementation.

### Resume bullet 1 / experimentation

Analyzed historical randomized customer experiments using ITT, power analysis and CUPED, quantifying [measured effect] and [measured simulation variance reduction] with confidence intervals. Distinguish evidence types.

### Resume bullet 2 / causal ML

Benchmarked causal estimators and uplift models on [dataset/simulation], achieving [measured metric] and evaluating held-out targeting policy value at a fixed budget. Qualify synthetic and estimated results.

### Current status

Remote repository verified 17 Dec 2026; no branches. All phases remain planned. No local setup, source snapshot, live users, results or deployment verified.

### Interview rule

Explain business question, baseline, assumptions, validation, result, uncertainty, failure modes and implementation ownership.

## APPENDIX D / CODEX — Agent operating contract

### Workspace and remote

Target repository: https://github.com/yecrystal/Increment.git (public; remote had no branches at inspection). Local VS Code is the implementation environment. Codex must inspect the current checkout and remote before editing; never overwrite changes or expose credentials.

### Persistent instructions

Create root AGENTS.md with the phase workflow, test commands, statistical guardrails, data rules and the requirement to read IMPLEMENTATION_WORKBOOK.md and PROJECT_STATUS.md before work. Update the ledger after every phase.

### Execution boundaries

First session: phases 00 and 01 only. Actually edit files and run available checks. Do not implement acquisition, analysis, modeling or UI yet. Stop at phase boundaries with a summary, diff, observed tests, blockers and suggested next prompt. Request approval for pushes, merges or destructive changes; do not force-push.

### Proposed stack and dependencies

Python 3.12 + uv; NumPy/pandas/SciPy/statsmodels; DuckDB/Parquet; scikit-learn/LightGBM and EconML for causal work, DoWhy when compatible; Streamlit for dashboard; Plotly/Matplotlib for charts; pytest/Ruff/mypy and GitHub Actions. Add dependencies by phase; use lockfile, not guessed version pins. Optional: FastAPI, MLflow, Docker, Spark.

### Statistical non-negotiables

Declare estimands and feature timing; separate treatment assignment from exposure; protect held-out policy data; cross-fit nuisance models; distinguish synthetic truth from randomized reference; report confidence intervals, overlap, sample counts and limitations. Never invent metrics, rights, data or deployment.

### Phase gates and evidence

Core path 00–04, 06–11, 13–18, 20–26; execute Phase 06 protocol decisions before Phase 04 outcome comparisons. Defer 05, 12, 19 unless approved. Use planned/in progress/blocked/accepted/deferred; record local versus remote checks separately.

### Next session

After foundation review, request Phase 02 only. Each session must read the ledger, preserve accepted tests, validate actual artifacts, and stop when the requested scope is complete or a genuine blocker is reached.
