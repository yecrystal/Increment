# Portfolio evidence

- Analyzed a 64,000-record historical randomized email experiment using Python, DuckDB and statsmodels. Estimated a 0.71 percentage-point conversion increase for the primary contrast (95% CI 0.35–1.08) on 16,000 reserved records and checked precision with bootstrap and CUPED.
- Built a causal ML workflow with cross-fitted AIPW and DML, logistic uplift models and EconML causal forests. Evaluated targeting on 8,524 held-out records at a 20% contact cap and found no clear net advantage over random contact.

The [experiment](../reports/ab_results.md) was conducted by a third party. [Causal estimator validation](../reports/dml.md) used synthetic data. [Policy economics](../reports/policy_value.md) were assumed. Keep these distinctions in interviews.
