# Reproducing Increment

## Environment

The local reference uses CPython 3.12.9, uv 0.6.12, Make and macOS arm64. The package supports Python 3.12. Install from the Git root with `make setup`. Check `uv pip check` and `make check`. On macOS, the local LightGBM dependency uses the installed OpenMP runtime. No system tools were installed by this project.

DoWhy 0.12 relies on a graph API removed in NetworkX 3.5. The lock uses NetworkX 3.4.2. Expect deprecation warnings until a compatible migration. Keep strict package typing. Third-party import overrides cover unavailable stubs. Notebook dependencies are an optional group. Use `uv sync --locked --group notebook` for VS Code and select the project kernel.

## Replay order

| Command | Inputs and check |
| --- | --- |
| `make check` | Ruff lint and format, strict package mypy, deterministic pytest and package import. Tests use synthetic records or public aggregates. |
| `make acquire` | Read [source terms](data_sources.md). Verify download hash and immutable receipt. |
| `make etl` | Reconcile unit keys, typed SQL storage, quarantine and Parquet. |
| `make freeze` | Recompute record memberships and training export. Any v1 lock drift blocks replay. |
| `make eda`, `make notebook` | Regenerate the training report and check it in a new local kernel. |
| `make experiments` | Reproduce design, diagnostics, ITT tests, resampling and adjustment with [analysis settings](../configs/experiments.json). |
| `make causal` | Run the slower [known-truth simulation grid](../configs/simulation.yaml) separately from deterministic CI. |
| `make policy-freeze` | Train and validate under the [fixed policy configuration](../configs/targeting.json). Verify the v1 selection and validation fingerprint. |
| `make evaluate` | Refit those same candidates and verify before policy sample access. Do not change the frozen code, rules or seeds after evaluation. |
| `make manifest` | Index aggregate files, configuration, implementation tree, environment, split and dependency lock. |
| `make demo` | Serve the reviewed reports on loopback. |

For full replay run `make reproduce` then `make notebook` in a separate copy. Preserve the reference reports before regenerating. Use a fresh environment and sufficient disk for native dependencies. Acquisition and package downloads need network access. The dashboard requires neither once installed.

## Release checks

The [manifest](../reports/manifest.json) records a SHA-256 over sorted paths and digests for Python and SQL sources. There is no Git commit ID in this unborn checkout. After a commit record the revision separately alongside the run. The [split lock](../data/manifests/hillstrom_split_v1.json) and [policy lock](../experiments/uplift/freeze.json) must match exactly. Raw rows, membership, access log, candidate archives and scores remain private. Pickle files are archival only and never loaded for evaluation.

Compare all three result JSON files, the EDA report and generated tables against their references. Require exact counts and selected policy. Compare numeric estimates within 1e-8 absolute tolerance for numerical library variation and inspect any drift in intervals or conclusions. A changed lock, membership, fingerprint or failed integrity gate blocks release. A new rule requires fresh independent data. Repeat runs on a fixed seed assess software reproducibility. Monte Carlo standard errors and interval coverage address statistical variation.

The GitHub workflow runs locked setup, checks and dependency validation without customer files. No remote workflow result is claimed until an authorized push and observed run. The optional Docker, MLflow, FastAPI and distributed tracks are outside the local release.
