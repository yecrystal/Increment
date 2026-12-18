# Increment

**Customer Experimentation & Causal Intelligence Platform**

Did a promotion change purchasing? And if only one in five people can be contacted, does ranking by predicted uplift improve the decision?

In a historical email experiment, assignment to the men's campaign increased estimated two-week conversion by **0.708 percentage points** versus no email (95% CI 0.351 to 1.084). In a separate policy sample, **the evidence was insufficient to prefer uplift targeting** over random contact or conversion ranking at an illustrative 20% coverage cap.

[Final evaluation](reports/final_evaluation.md) · [Interactive demo guide](docs/demo.md) · [Reproduction](docs/reproducibility.md) · [Phase ledger](PROJECT_STATUS.md)

![Increment dashboard showing assigned-arm conversion estimates and confidence intervals](docs/screenshots/experiment.png)

## Run the offline dashboard

Use Python 3.12, uv and Make from the Git root. The reviewed aggregate reports are included. The demo and tests require no customer files, credentials or database server.

```sh
make setup
make check
make demo
```

Open [localhost:8501](http://127.0.0.1:8501). In VS Code select the project interpreter in `.venv`. The dashboard reads saved reports, verifies their checksums and performs prospective power calculations. It never trains on the policy sample.

## Evidence by decision

| Question | Approach | Evidence |
| --- | --- | --- |
| Are the data usable? | Pinned source hash, typed DuckDB and Parquet, quarantine and split checks | [Dataset card](docs/data_sources.md) · [Dictionary](docs/data_dictionary.md) · [Training EDA](reports/eda.md) |
| Did assignment change conversion? | Fixed protocol, sample ratio and balance checks, Holm-adjusted tests | [Protocol](docs/experiment_protocol.md) · [Diagnostics](reports/diagnostics.md) · [Results](reports/ab_results.md) |
| How precise are the estimates? | Prospective power, bootstrap, randomization inference and CUPED | [Planning](reports/power.md) · [Uncertainty](reports/uncertainty.md) · [Precision](reports/variance_reduction.md) |
| When can adjustment recover a known effect? | Synthetic trials, DoWhy graphs, IPW, AIPW and cross-fitted DML | [Identification](docs/causal_assumptions.md) · [Overlap](reports/overlap.md) · [AIPW](reports/doubly_robust.md) · [DML](reports/dml.md) |
| Which customers should be contacted? | Logistic S/T learners, EconML causal forests, calibration and policy value | [Model selection](reports/heterogeneity.md) · [Ranking](reports/uplift_benchmark.md) · [Budget](reports/policy_value.md) |

## Rebuild the analysis

Read the [source restrictions](docs/data_sources.md) first. The initial download uses the author's public HTTP link with an independent SHA-256 check. Never commit source data, customer-level outputs or fitted models. Run in a clean working copy because the pipelines regenerate local stores and reports.

```sh
make reproduce
make notebook
make check
```

The two [freezes](docs/design_review.md) protect the analysis protocol and [targeting decisions](experiments/uplift/README.md). Replaying frozen rules is a reproducibility check. New rules need new evaluation data.

This is a local study of a third-party historical experiment with separate synthetic benchmarks. No campaign was run and no profit was realized. See [architecture](docs/architecture.md), [risks](docs/risk_register.md), [workbook](IMPLEMENTATION_WORKBOOK.md) and [development instructions](AGENTS.md).
