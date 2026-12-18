# Local demonstration

From the repository root run `make setup` then `make demo`. Visit [the local dashboard](http://127.0.0.1:8501). Use Control-C to stop it. This demo reads reviewed aggregate JSON and requires no historical download.

| View | Walkthrough |
| --- | --- |
| [Experiment](screenshots/experiment.png) | Switch from conversion to spend. Compare the shared control and inspect marginal intervals. |
| [Design](screenshots/design.png) | Change the absolute MDE or comparison count. A zero MDE triggers validation. |
| [Diagnostics](screenshots/diagnostics.png) | Inspect nominal allocation, imbalance and the role of each split. |
| [Causal models](screenshots/causal_models.png) | Compare the confounded and hidden scenarios. Unsupported adjusted estimates are withheld. |
| [Uplift](screenshots/uplift.png) | Switch to gain above random. Compare the chosen learner's uncertainty with its point estimate. |
| [Policy](screenshots/policy.png) | Compare the three frozen contact caps and prices. The actual contact count can fall below budget. |

Each screenshot came from a local browser run. The app checks the [release manifest](../reports/manifest.json) before rendering saved estimates. Missing or changed evidence triggers an unavailable message. Investigate drift before regenerating the manifest. Prospective design calculations remain independent of the saved experiment results.
