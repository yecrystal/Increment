# Increment · Project status

Updated 2026-12-18. See [design review](docs/design_review.md) for the sample access policy. [Workbook v0.2](IMPLEMENTATION_WORKBOOK.md) defines scope and criteria. This ledger records execution. Dependencies are proposed implementation gates. Numbers preserve the workbook order. Paths for unstarted phases are planned destinations.

**Status key** — planned means unstarted, in progress means work or validation remains, blocked requires an unresolved prerequisite, accepted requires evidence against the criteria, and deferred excludes optional work from the MVP. Defer Criteo until the core platform works.

**Ordering constraints** — record Phase 06 decisions before Phase 04 outcome comparisons. Design and freeze Phase 23 candidates before releasing Phase 22 test outcomes. Never use final evaluation to select a policy.

## Core release · 18 December 2026

24 core phases accepted locally. Optional 05, 12 and 19 remain deferred. No commit, push, GitHub Actions result or external deployment. See the [final evaluation](reports/final_evaluation.md), [release manifest](reports/manifest.json) and [reproduction guide](docs/reproducibility.md).

The confirmatory design review preceded arm testing. No feature or policy was selected on confirmatory results. The targeting freeze used training and validation only. The first policy sample load occurred on 17 December at 20:09:04 UTC after the selection and cost grid were frozen. Subsequent clean replay used unchanged rules for reproduction. No post-test tuning or protocol amendments.

## Evidence registry

Keep one row per measured result with the workbook's evidence class (measured offline, historical randomized, synthetic, estimated policy, system test or target). This is a retrospective study with simulated benchmarks. There are no live outcomes or realized revenue claims. The phase records below hold engineering evidence.

| Metric | Definition | Source/hash | Split | N | Baseline | Result | Interval | Assumptions | Evidence class | Artifact |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Smoke tests | Passed tests | Local bootstrap, no commit | In-memory and temporary fixture | 2 tests | n/a | 2 passed | n/a | Editable install on macOS arm64 | System test | [Test source](tests/test_smoke.py) |

### Release evidence

The [final tables](reports/final_evaluation.md) provide comparison-specific denominators, intervals, assumptions and evidence links. The historical source and membership hashes are in the [split lock](data/manifests/hillstrom_split_v1.json). Seeds and run parameters are versioned under `configs/`.

| Class | Sample and reference | Result | Evidence |
| --- | --- | --- | --- |
| Historical randomized | Confirmatory, men's 67/5,326 vs control 29/5,276 | +0.708 pp [0.351, 1.084] | [ITT](reports/ab_results.md) |
| Synthetic | Confounded, 100 × 4,000, true 4 pp | DML mean 3.74 pp, 96% coverage | [Benchmark](reports/dml.md) |
| Estimated policy | Held-out men's/control, 8,524, uplift vs random at matched 1,704 contacts | $28.19 per 1,000 eligible [−68.02, 122.05] under assumed costs | [Policy](reports/policy_value.md) |
| System test | Fresh temporary export of the runnable project | 71 passed, no regenerated report differences | [Procedure](docs/reproducibility.md) |

### Acquisition and exploration · 17 December 2026

The frozen plan predates exploratory arm summaries. Prior access comprised published documentation, field checks, counts and ETL integrity tests. Only training outcomes informed exploratory analysis. The subsequent design audit authorized the confirmatory path subject to diagnostics and the validation path for model selection. The private loader log records split accesses. Reviewed a clean temporary export with a fresh virtual environment and repeated the original download, ETL, freeze, EDA and notebook. The generated report was byte-identical. At that milestone 20 tests passed with no historical data in CI. The notebook uses the optional ipykernel 7.4.0, nbclient 0.11.0 and nbformat 5.11.1 group.

## Phase 00 · Planning and feasibility

- **Status** — Accepted
- **Dependencies** — None
- **Deliverables and paths** — docs/project_scope.md · docs/architecture.md · docs/risk_register.md · PROJECT_STATUS.md · README.md
- **Validation required** — Review decision question, estimand, outcome definitions, source feasibility, baseline policies and scope.
- **Acceptance** — MVP and assumptions documented and reviewed; no fabricated business claims.
- **Outstanding** — Business assumptions and source facts still require confirmation.
- **Next** — Review proposed scope with the project owner before the next phase.

### Review evidence · 2026-12-17

Read the supplied workbook with `sed -n '1,550p'` and `sed -n '551,$p'`. Reviewed [scope](docs/project_scope.md), [architecture](docs/architecture.md), [risks](docs/risk_register.md) and [README](README.md) against Phase 00 and Appendix B.

| Review question | Finding |
| --- | --- |
| Does analysis address the send decision? | Assignment-based conversion ITT, spend with zeros and both prespecified email contrasts are explicit. |
| Is there a feasible comparison? | Random, conversion-ranked and uplift policies share a constraint. Treat-all is separate. Coverage and economics remain scenarios. |
| Can evidence be interpreted? | Historical estimates, synthetic truth and assumed value are separated. The protocol and holdout gates precede outcome comparisons. |
| Is local execution plausible? | `uname -m`, `sysctl -n hw.memsize` and `df -h .` showed arm64, 16 GiB RAM and about 9.4 GiB free at preflight. Recheck size before acquisition. Source access remains unverified. |

Technical review covers planning only. It does not establish source rights, business approval or a frozen protocol.

## Phase 01 · Repository initialization

- **Status** — Accepted (local)
- **Dependencies** — 00
- **Deliverables and paths** — AGENTS.md · README.md · PROJECT_STATUS.md · pyproject.toml · uv.lock · .python-version · .gitignore · Makefile · .env.example · .github/workflows/ci.yml · tests/test_smoke.py · .vscode/settings.json · src/increment/__init__.py · configs/, pipelines/, database/, notebooks/, reports/ and data/manifests/ README files
- **Validation required** — Locked installation, import, real fixture test, lint/format/type checks, staged-file audit; clean-copy and CI status.
- **Acceptance** — Local checks pass; clean-clone and remote CI evidence recorded when available. No private data or secrets committed.
- **Outstanding** — No remote run or committed clone yet.
- **Next** — Review the initial diff. Keep remote CI pending until an authorized push and observed run.

### Local evidence · 2026-12-17

| Command | Observed result |
| --- | --- |
| `pwd`, `git status`, `git branch --show-current`, `git remote -v` | Existing empty clone on unborn main, origin `https://github.com/yecrystal/Increment.git` for fetch and push. |
| `git ls-remote --heads origin` and `git ls-remote origin` | Both succeeded after network access was enabled. No advertised heads or refs. |
| `sw_vers`, `python3 --version`, `uv --version`, `uv python list --only-installed` | macOS 14.3.1, shell Python 3.13.2, uv 0.6.12, managed CPython 3.12.9 available. |
| `uv lock`, `uv sync --locked` | 28 packages resolved, 27 installed on this platform including the editable project. Subsequent sync audited 27. |
| `uv run python -c "import increment"` | Exit 0 on CPython 3.12.9 arm64. |
| `uv run pytest` | Two tests passed, including a temporary three-row fixture with zero, missing and positive spend and leading-zero IDs. |
| `uv run ruff check .`, `uv run ruff format --check .` | Lint passed and 15 files already formatted. |
| `uv run mypy src/increment` | No issues in one source file under strict settings. |
| `uv run python -c "import duckdb, numpy, pandas, pyarrow, scipy, statsmodels.api, yaml, platform; print(platform.python_version(),platform.machine())"`, `uv pip check` | Imports passed. All 27 installed packages compatible. |

Direct versions from `uv.lock` are DuckDB 2.0.1, NumPy 2.5.5, pandas 3.1.2, PyArrow 26.0.1, PyYAML 6.0.5, SciPy 1.18.1, statsmodels 0.15.0, mypy 2.5.0, pytest 9.2.0 and Ruff 0.17.7. The initial sync used the standard uv cache. Local rechecks used an ignored `UV_CACHE_DIR=.uv-cache` because sandboxed access to the home cache was restricted.

### Publication and clean-copy checks

- `git diff --check` passed. With an unborn branch the regular diff omits untracked files. Used `GIT_INDEX_FILE` pointing to a temporary index, `git add` with the 23 reviewed paths, `git diff --cached --check`, `git diff --cached --stat` and `git ls-files --others --exclude-standard`. Whitespace passed and no other candidate files appeared. The normal index remains empty.
- `git check-ignore -v` confirmed exclusion of sample raw, interim, processed, artifact, model, database, CSV, virtual environment and local secret paths. Inspected the file list and ran a one-off Python check over all 23 files for common credential patterns, absolute user paths, unexpected file sizes and private career notes. No matches. Only PyPI and the editable project occur as package sources. This was a scoped review, not a guarantee against every secret.
- The same check parsed the workflow YAML and VS Code JSON, resolved local Markdown links, matched all 27 phase titles and acceptance criteria, and compared the workbook from Build Protocol onward against the supplied copy. All passed. The public copy omits the introductory personal career and project comparison notes. The supplied original is unchanged.
- `make setup` and `make check` succeeded locally. Exported the temporary index with `git checkout-index --all --prefix="$copy/"` into a fresh `mktemp -d` directory without Git metadata, data or an environment. `make setup`, `make check` and `uv pip check` passed there using the shared download cache and a new virtual environment. Both tests passed, lint and formatting were clean, strict typing and import succeeded. A clean clone awaits a commit.

**GitHub Actions** — pending an authorized push and observed successful run. No remote CI result recorded.

## Phase 02 · Data acquisition and governance

- **Status** — Accepted (local)
- **Dependencies** — 00–01
- **Deliverables and paths** — src/increment/ingestion/ · pipelines/acquire.py · data/manifests/ · docs/data_sources.md
- **Validation required** — Check source rights, hashes, schema, actual counts, nulls and treatment categories.
- **Acceptance** — Permitted immutable snapshot or explicit synthetic fallback; no unauthorized redistribution.
- **Outstanding** — No general redistribution grant identified. Original HTTPS certificate failed validation.
- **Next** — Keep rows private and require the pinned checksum on replay.
- **Commands, results and validation evidence** — Reviewed [source terms](docs/data_sources.md). `uv run --locked python pipelines/acquire.py` fetched the publisher CSV and `make acquire` verified the existing receipt. Independent SHA-256 matched. [Manifest](data/manifests/hillstrom.json) records 3,964,977 bytes, 64,000 records, 12 fields without blanks, 21,307 men’s, 21,387 women’s and 21,306 no-email assignments. Tested corruption and header drift.

## Phase 03 · Data contracts and storage

- **Status** — Accepted (local)
- **Dependencies** — 02
- **Deliverables and paths** — src/increment/data/ · database/schema.sql · pipelines/etl.py · docs/data_dictionary.md
- **Validation required** — Count reconciliation, type/range tests, rerun equivalence, schema drift detection.
- **Acceptance** — One analysis row per declared unit or documented aggregation; no unexplained drops.
- **Outstanding** — No stable customer or household IDs. Row uniqueness is the strongest check available.
- **Next** — Retain the versioned ordinal and reconcile every rebuild.
- **Commands, results and validation evidence** — `make etl` twice. Both runs accepted 64,000 and rejected zero. Sorted Parquet hash 96e0feb302ce0e12d2a01e3ceef77b02aa7dc2fc044d346875d9080a1d632f24 both times. Private `data/processed/hillstrom/2008-03-20/` contains the database, Parquet, quarantine, validation and lineage. [Offline tests](tests/test_pipeline.py) cover repeated profiles, malformed records and duplicate key rejection.

## Phase 04 · Exploratory analysis and product metrics

- **Status** — Accepted (local)
- **Dependencies** — 03 and early 06 decisions
- **Deliverables and paths** — notebooks/01_eda.ipynb · database/queries/metrics.sql · reports/eda.md · versioned split manifest
- **Validation required** — Arm totals and numerators reconcile; uncertainty and denominators visible; no test-set tuning.
- **Acceptance** — Reproducible EDA; no causal conclusions from raw segment associations; confirmatory design recorded.
- **Outstanding** — Sparse outcomes and heavy right skew limit precision. Exploratory contrasts only.
- **Next** — Keep exploratory findings separate from confirmatory choices.
- **Commands, results and validation evidence** — `make freeze` reproduced the [lock](data/manifests/hillstrom_split_v1.json) before `make eda`. [Report](reports/eda.md) reconciles 25,600 assigned training records, 235 conversions and 25,365 spend zeros. No displayed absolute SMD reached 0.10. `make notebook` matched the report in a fresh kernel. No outputs persisted in the notebook.

## Phase 05 · Distributed processing (optional scale track)

- **Status** — Deferred
- **Dependencies** — 03 and approved scale source
- **Deliverables and paths** — src/increment/data/spark_etl.py · reports/scale_benchmark.md
- **Validation required** — Parity checks; partition and runtime logs; documented sample/full scope.
- **Acceptance** — Spark results match reference; no claim of distributed cluster if local mode only.
- **Outstanding** — Criteo rights and scale need unverified.
- **Next** — Revisit only after a local reference benchmark and resource review.
- **Commands, results and validation evidence** — None run. No artifacts verified.

## Phase 06 · Experimental design and estimands

- **Status** — Accepted (local)
- **Dependencies** — 00 and 02–03 for design facts
- **Deliverables and paths** — docs/experiment_protocol.md · configs/experiment.yaml · split manifest
- **Validation required** — Review estimand and timing; confirm no post-treatment features and no held-out policy outcome access.
- **Acceptance** — Protocol frozen before confirmatory evaluation; limitations and deviations stated.
- **Outstanding** — Nominal allocation from the published design, unverified clustering and missing true IDs. Prospective guardrail thresholds require approval.
- **Next** — Maintain the access log and document any future protocol amendment.
- **Commands, results and validation evidence** — [Review](docs/design_review.md) verified all four frozen definition hashes, features, labels and time order. A DuckDB membership join matched 25,600 training records with zero other partitions. `uv run --locked pytest tests/test_design.py tests/test_pipeline.py` covers design and membership checks. No test outcomes used for tuning.

## Phase 07 · Power and sample-size engine

- **Status** — Accepted (local)
- **Dependencies** — 06
- **Deliverables and paths** — src/increment/experiments/power.py · tests/test_power.py · reports/power.md
- **Validation required** — Compare against statsmodels/reference; Monte Carlo intervals; units of MDE explicit.
- **Acceptance** — Known examples match; planned assumptions documented; no retrospective observed-power interpretation.
- **Outstanding** — Planning rates and costs are illustrative.
- **Next** — Re-plan for an approved baseline and MDE.
- **Commands, results and validation evidence** — `make experiments` passed in clean replay. Conservative two-test design at 2% baseline and 0.5 pp MDE gives 16,723 per arm. 20,000 simulations gave 80.60% marginal power and 2.39% Type I error.

## Phase 08 · Assignment diagnostics and SRM

- **Status** — Accepted (local)
- **Dependencies** — 03, 06
- **Deliverables and paths** — src/increment/experiments/diagnostics.py · tests/test_assignment.py · reports/diagnostics.md
- **Validation required** — Known null and injected SRM cases; balance tables and missingness checks.
- **Acceptance** — Allocation known or SRM marked unavailable; no silent exclusions.
- **Outstanding** — Published equal thirds assumed. Exposure unobserved.
- **Next** — Retain checks on any future snapshot.
- **Commands, results and validation evidence** — `make experiments` passed in clean replay. 16,000 units. SRM p = 0.494, maximum absolute SMD 0.034, no missing required fields. Injected SRM and duplicates tested.

## Phase 09 · Frequentist A/B and multi-arm testing

- **Status** — Accepted (local)
- **Dependencies** — 04, 06, 08
- **Deliverables and paths** — src/increment/experiments/frequentist.py · reports/ab_results.md
- **Validation required** — Hand-calculated fixtures; compare scipy/statsmodels; verify sign and denominator.
- **Acceptance** — Report effects, intervals, assumptions and nonsignificant results, not only p-values.
- **Outstanding** — Shared control and marginal intervals.
- **Next** — Preserve the frozen outcome family.
- **Commands, results and validation evidence** — `make experiments` passed in clean replay. Men’s +0.708 pp [0.351, 1.084], women’s +0.395 pp [0.067, 0.734]. Both Holm-adjusted p-values below 0.05. Spend secondary.

## Phase 10 · Bootstrap and randomization inference

- **Status** — Accepted (local)
- **Dependencies** — 06, 09
- **Deliverables and paths** — src/increment/experiments/resampling.py · tests/test_resampling.py · reports/uncertainty.md
- **Validation required** — Coverage and Type I error with Monte Carlo uncertainty; reproducible seeds.
- **Acceptance** — Resampling respects independence/assignment; outputs not misrepresented as exact.
- **Outstanding** — Original blocking unknown. Sparse events give discrete tests.
- **Next** — Report Monte Carlo precision alongside results.
- **Commands, results and validation evidence** — `make experiments` passed in clean replay. 4,999 draws. Primary bootstrap interval [0.351, 1.066] pp and supplementary permutation p = 0.0004. Synthetic calibration includes small and larger arms.

## Phase 11 · CUPED and regression adjustment

- **Status** — Accepted (local)
- **Dependencies** — 09–10
- **Deliverables and paths** — src/increment/experiments/cuped.py · reports/variance_reduction.md
- **Validation required** — Null/constant-covariate tests; repeated-simulation bias/variance/coverage; actual historical effect report if applicable.
- **Acceptance** — No post-treatment inputs; precision improvement measured or negative result retained.
- **Outstanding** — Historical precision improvement negligible.
- **Next** — Keep the unadjusted contrast primary.
- **Commands, results and validation evidence** — `make experiments` passed in clean replay. CUPED conversion variance ratio 0.99944. In 500 synthetic trials at correlation 0.5 and effect 0.2, ratio 0.7362 with coverage 95.4%.

## Phase 12 · Bayesian and sequential methods (extension)

- **Status** — Deferred
- **Dependencies** — 06–10
- **Deliverables and paths** — src/increment/experiments/bayesian.py · sequential.py · reports/optional_methods.md
- **Validation required** — Prior sensitivity and simulated repeated-look error rate.
- **Acceptance** — No claim of valid stopping without calibration; clearly separate Bayesian and frequentist results.
- **Outstanding** — Priors and monitoring schedule undecided.
- **Next** — Revisit only with a prespecified calibration plan.
- **Commands, results and validation evidence** — None run. No artifacts verified.

## Phase 13 · Synthetic causal benchmark

- **Status** — Accepted (local)
- **Dependencies** — 01, 06
- **Deliverables and paths** — src/increment/simulation/dgp.py · configs/simulation.yaml · reports/simulation_design.md
- **Validation required** — Truth checks, deterministic seeds, treatment overlap and effect sign tests.
- **Acceptance** — Synthetic data isolated; benchmark can recover known truth under appropriate assumptions.
- **Outstanding** — Truth depends on the chosen generators.
- **Next** — Keep truth isolated from estimators.
- **Commands, results and validation evidence** — `make causal` passed in clean replay. Seven scenarios, two sizes, 100 repetitions. Verified seeds, potential outcomes and expected signs.

## Phase 14 · Causal DAGs and identification

- **Status** — Accepted (local)
- **Dependencies** — 06, 13
- **Deliverables and paths** — docs/causal_assumptions.md · src/increment/causal/graph.py · diagrams/causal_dag.mmd
- **Validation required** — Graph review; adjustment set and unsupported assumptions documented.
- **Acceptance** — Estimand and assumptions explicit before observational fitting; stop if not identifiable.
- **Outstanding** — DoWhy 0.12 requires NetworkX below 3.5 in this workflow.
- **Next** — Recheck identification on dependency changes.
- **Commands, results and validation evidence** — `make causal` passed in clean replay. DoWhy returned the empty set for random assignment, X for measured confounding and no supported adjustment for hidden confounding.

## Phase 15 · Observational benchmark design

- **Status** — Accepted (local)
- **Dependencies** — 13–14 and 03 for historical references
- **Deliverables and paths** — src/increment/causal/benchmark.py · reports/observational_design.md
- **Validation required** — Selection mechanism known, no outcome-dependent sampling, target/population alignment.
- **Acceptance** — Truth or reference clearly distinguished; no claim that historical individual causal effects are known.
- **Outstanding** — Synthetic comparisons do not establish historical counterfactuals.
- **Next** — Preserve common targets and independent reference.
- **Commands, results and validation evidence** — `make causal` passed in clean replay. Independent randomized reference of 12,000 for confounded comparison estimated 4.365 pp [2.611, 6.119].

## Phase 16 · Propensity scores and IPW

- **Status** — Accepted (local)
- **Dependencies** — 15
- **Deliverables and paths** — src/increment/causal/propensity.py · ipw.py · reports/overlap.md
- **Validation required** — Weights finite; balance, ESS, extremes, bias and uncertainty reported.
- **Acceptance** — No unsupported extrapolation; report failure when overlap inadequate.
- **Outstanding** — Extreme weights in poor overlap.
- **Next** — Withhold unsupported adjustments.
- **Commands, results and validation evidence** — `make causal` passed in clean replay. At N=4,000 confounded mean maximum absolute SMD changed from 0.6654 to 0.0104. ESS 3,175.7 versus 211.0 for poor overlap.

## Phase 17 · Outcome regression and doubly robust estimation

- **Status** — Accepted (local)
- **Dependencies** — 16
- **Deliverables and paths** — src/increment/causal/aipw.py · reports/doubly_robust.md
- **Validation required** — Hand-calculated pseudo-outcomes; bias, RMSE and interval coverage.
- **Acceptance** — No leakage; uncertainty validated; double robustness not treated as immunity to hidden confounding.
- **Outstanding** — Misspecifying both nuisance functions harmed coverage.
- **Next** — Retain failure scenarios.
- **Commands, results and validation evidence** — `make causal` passed in clean replay. Confounded N=4,000 AIPW mean 3.707 pp, 97% coverage. Both weak in nonlinear case gave 59% coverage.

## Phase 18 · Double Machine Learning

- **Status** — Accepted (local)
- **Dependencies** — 17
- **Deliverables and paths** — src/increment/causal/dml.py · reports/dml.md
- **Validation required** — Cross-fit fold checks; null and known-effect simulations; baseline comparison.
- **Acceptance** — Estimator targets declared quantity; no claim of universal robustness.
- **Outstanding** — Interaction basis is prespecified and generator-dependent.
- **Next** — Compare only matched estimands.
- **Commands, results and validation evidence** — `make causal` passed in clean replay. Custom cross-fitted DML estimated 3.735 pp on average versus 4 pp truth, 96% coverage in confounded N=4,000 trials.

## Phase 19 · Sensitivity analysis and quasi-experiments (extension)

- **Status** — Deferred
- **Dependencies** — 14–18 and suitable panel for DiD
- **Deliverables and paths** — src/increment/causal/sensitivity.py · reports/robustness.md
- **Validation required** — Sensitivity plots and assumption register; optional DiD known-truth check.
- **Acceptance** — Limitations visible; unsupported designs skipped.
- **Outstanding** — No panel design or approved extension.
- **Next** — Scope robustness checks separately and skip unsupported designs.
- **Commands, results and validation evidence** — None run. No artifacts verified.

## Phase 20 · Uplift baselines and meta-learners

- **Status** — Accepted (local)
- **Dependencies** — 06, 13, 15–18
- **Deliverables and paths** — src/increment/uplift/meta_learners.py · experiments/uplift/ · models/
- **Validation required** — Output bounds for probability differences; synthetic CATE error; validation AUUC/Qini.
- **Acceptance** — Models fit only training units; test held out; no individual effect truth claim.
- **Outstanding** — No observed individual uplift labels.
- **Next** — Keep model changes off the opened test sample.
- **Commands, results and validation evidence** — `make policy-freeze` passed in clean replay. 17,042 training and 6,445 validation records for the binary comparison. Trained S/T learners and conversion ranking.

## Phase 21 · Causal forests and heterogeneous effects

- **Status** — Accepted (local)
- **Dependencies** — 20
- **Deliverables and paths** — src/increment/uplift/forest.py · reports/heterogeneity.md
- **Validation required** — Support, calibration, synthetic truth error and held-out uplift metrics.
- **Acceptance** — Forest retained only if justified vs simpler learner; uncertainty and support reported.
- **Outstanding** — Validation intervals are selection heuristics.
- **Next** — Keep the simpler learner under the frozen rule.
- **Commands, results and validation evidence** — `make policy-freeze` passed in clean replay. EconML forest leaf 200 led validation but the paired Qini improvement interval included zero. Selected S. Synthetic S vs forest conditional RMSE 1.477 vs 2.652 pp.

## Phase 22 · Uplift and policy evaluation

- **Status** — Accepted (local)
- **Dependencies** — 20–21 and frozen policy definitions
- **Deliverables and paths** — src/increment/uplift/evaluate.py · reports/uplift_benchmark.md
- **Validation required** — Metric fixture checks; random policy reference; bootstrap whole independent units; held-out artifacts.
- **Acceptance** — Reproducible evaluation with known propensity or explicit limitations.
- **Outstanding** — Test sample now opened for frozen evaluation.
- **Next** — Use new data for new rules.
- **Commands, results and validation evidence** — `make evaluate` passed in clean replay. 8,524 eligible. S Qini −0.00036 [−0.00166, 0.00088]. Calibration by quintile. 1,000 paired resamples.

## Phase 23 · Budget-constrained decision optimization

- **Status** — Accepted (local)
- **Dependencies** — 22 evaluation methods
- **Deliverables and paths** — src/increment/policy/optimize.py · reports/policy_value.md
- **Validation required** — Budget feasibility, toy known optimum, estimated incremental effect and sensitivity.
- **Acceptance** — No policy exceeds budget; no simulated or estimated profit presented as realized.
- **Outstanding** — No demonstrated net advantage over either matched baseline.
- **Next** — Seek independent replication before adoption.
- **Commands, results and validation evidence** — `make evaluate` passed in clean replay. 1,704 contacts under 20% cap and assumed $0.05 cost. Paired net change vs random $0.02819 per eligible [−0.06802, 0.12205]. Nine scenarios. Integer knapsack tested.

## Phase 24 · Dashboard and analysis API

- **Status** — Accepted (local)
- **Dependencies** — 09–11, 18, 22–23
- **Deliverables and paths** — app/streamlit_app.py · api/ (optional) · docs/demo.md
- **Validation required** — UI outputs match saved report; invalid inputs and missing results tested.
- **Acceptance** — Dashboard reproducible and honest about evidence class; no fake customer traffic.
- **Outstanding** — Local dashboard only. Optional API deferred.
- **Next** — Review saved evidence and walkthrough.
- **Commands, results and validation evidence** — `streamlit run app/streamlit_app.py` on loopback. Six views rendered in headless Chromium. [Screenshots](docs/demo.md) and four AppTest/aggregate checks include missing results, invalid MDE and budget changes.

## Phase 25 · Reproducibility and engineering tests

- **Status** — Accepted (local)
- **Dependencies** — 01–04, 06–11, 13–18, 20–24
- **Deliverables and paths** — tests/ · Dockerfile (if used) · .github/workflows/ · docs/reproducibility.md
- **Validation required** — CI result, deterministic fixtures, repeat-run differences, statistical simulation checks.
- **Acceptance** — Critical failures block release; clean run regenerates report within tolerance.
- **Outstanding** — GitHub Actions pending. Dependency deprecations remain.
- **Next** — Review the initial commit before any authorized publication.
- **Commands, results and validation evidence** — `make setup`, `make check`, `make reproduce`, `make notebook` all passed in a fresh temporary Git index export without prior environment or data. All regenerated reports byte-identical. 71 tests passed. 17 local and 25 fresh-run warnings. Ruff and strict package mypy clean. `uv pip check` passed. No committed clone yet.

## Phase 26 · Final report and portfolio delivery

- **Status** — Accepted (local)
- **Dependencies** — 25 and reviewed evidence
- **Deliverables and paths** — reports/final_evaluation.md · README.md · docs/resume_bullets.md · docs/interview_guide.md
- **Validation required** — Recompute every headline metric; clean-clone review; check source rights and no restricted data.
- **Acceptance** — Evidence links resolve, negative results retained, local vs public deployment labeled.
- **Outstanding** — No commercial impact claim or external deployment.
- **Next** — Review the public candidate files before the first commit.
- **Commands, results and validation evidence** — Verified headline counts and contrasts against aggregate evidence, checked relative links and reviewed Git candidates. [Final report](reports/final_evaluation.md), [resume bullets](docs/resume_bullets.md), [interview guide](docs/interview_guide.md) and [demo](docs/demo.md) ready.
