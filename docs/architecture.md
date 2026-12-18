# Architecture and evidence boundaries

## Running today

A Python 3.12 package under `src/increment/` exposes its installed version. Hatchling builds the package and uv installs it in editable mode in `.venv`. The src layout makes packaging mistakes visible during imports. `pyproject.toml` declares the supported interpreter and direct dependencies. `uv.lock` fixes the resolved runtime and development graph. Record the exact Python patch and uv version alongside run evidence.

The Makefile is the common local and CI interface. GitHub Actions uses read-only repository permissions and pinned action revisions. Tests use temporary storage and require no data access. Strict mypy currently covers the package. Ruff and pytest cover the repository's configured inputs. Future stochastic checks with many repetitions belong in a separate validation run with tolerances and Monte Carlo error.

The local path now runs from the [reviewed snapshot](data_sources.md) to the typed experiment table and the frozen training export. The EDA reader verifies the export digest and protocol hashes before opening the training file. Private snapshot, processed store and split directories use owner-only permissions on the local filesystem. The raw store and full experiment table remain accessible to the project owner, so file permissions alone cannot ensure analytical independence.

## End-to-end design

The experiment and modeling layers run locally after the data and design checks.

```mermaid
flowchart TD
    A[Approved immutable snapshot] --> B[Source adapter and private lineage]
    B --> C[Unit checks and quarantine]
    C --> D[Parquet and local DuckDB views]
    D --> E[Protocol and independent split manifest]
    E --> F[Diagnostics and randomized inference]
    E --> G[Training and validation]
    H[Synthetic generator] -->|Observed columns| G
    H -->|Truth for scoring only| I[Benchmark evaluation]
    G --> I
    G --> J[Frozen models and policies]
    J --> K[Independent policy evaluation]
    E -->|Sealed test units| K
    F --> L[Versioned aggregate results]
    I --> L
    K --> L
    L --> M[Reviewed reports and Streamlit]
```

| Boundary | Responsibility | Failure behavior |
| --- | --- | --- |
| `data/manifests/` and local `data/raw/` | Record permissions, version, retrieval date, SHA-256 and counts. Keep raw bytes immutable and private. | Halt historical ingestion if rights or provenance fail. Preserve the reason. |
| `pipelines/`, `src/increment/` and `database/` | Thin commands call reusable modules. Validate assignment, unit keys, outcomes, missingness and timing. SQL reconciles totals against typed Parquet. | Quarantine malformed rows privately, reconcile input counts and make reruns idempotent. Never deduplicate by covariate equality. |
| `configs/` and local split manifests | Version protocol, random seeds, feature allowlist and split rules. Store unit membership privately. | Reject overlapping units and unknown feature timing. Keep exposure and outcomes outside the feature set. |
| Experiment and causal modules | Separate historical estimates from simulation. Use identical target definitions, cross-fitted nuisance predictions and fold-local preprocessing. | Block unsupported contrasts and record poor overlap, missing design details and identification failures. |
| Uplift and policy modules | Train on training units, select on validation, freeze scores, ties, costs and candidate policies before accessing test outcomes. | Coordinate Phases 22 and 23 so budget tuning cannot reuse final outcomes. Use fresh independent evaluation for changed rules. |
| `reports/` and future UI | Read versioned, reviewed summaries with denominators and uncertainty. | Show missing or invalid evidence explicitly. Never silently refit or expose customer records. |

One analysis row per declared unit should link experiment, source version, unit key, assignment, optional exposure, outcomes and pre-treatment features. A source row key may establish record identity only. If customer identity is unavailable, document the resulting limitations on independence and leakage checks.

## Compute and reproducibility

The initialization host is Apple silicon with 16 GiB RAM and about 9.4 GiB disk available at preflight. Recheck free space before downloading. Budget for original, expanded, transformed and temporary files. Use column projection and local DuckDB queries over Parquet to avoid keeping multiple full frames in memory. Measure peak memory and runtime before parallel fits or scale experiments. No resource benchmark has been run.

Each future run should bind the code revision, dependency lock hash, interpreter, source hash, configuration version, split digest, seeds and output paths. Keep raw, interim and processed data, databases, model files, private split membership and generated artifacts outside Git. Publish only reviewed summaries and safe provenance. Add ML, visualization and UI dependencies when their phases require them and recheck Python and platform compatibility then.

## Local delivery

The implemented experiment, simulation and policy pipelines write separate reviewed evidence files. The Streamlit app verifies those files against a release index and offers a prospective calculator. It has no training or raw-data entry point. See the [replay order](reproducibility.md) and [six views](demo.md). The diagram above describes this flow. Public deployment and the optional API remain outside the core release.
