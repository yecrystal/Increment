# Causal identification for the synthetic benchmark

The target is the population average risk difference E[Y(1) − Y(0)] for each synthetic generator, with binary email assignment T and a binary subsequent purchase Y. The conditional contrast is E[Y(1) − Y(0) | X]. Every unit in the generated population is eligible. This analysis estimates the total assignment effect, including effects transmitted through exposure. The outcome window represents one campaign. No measured historical estimate enters these simulations.

## Graph before fitting

```mermaid
flowchart LR
    X[Prior behavior X] --> T[Assignment T]
    X --> Y[Outcome Y]
    T --> Y
    T --> V[Exposure or mediator V]
    V --> Y
    T --> S[Post-campaign selection S]
    Y --> S
    U[Hidden preference U] -.-> T
    U -.-> Y
```

The [diagram](../diagrams/causal_dag.mmd) includes illustrative descendants V and S. The generator simulates marginal potential outcomes directly. It does not require separate V or S draws. Remove the dashed arrows for the measured-confounding benchmark. Remove X → T as well for random assignment.

| Quantity | Timing | Allowed use |
| --- | --- | --- |
| X = (a, b, c) | Pre-assignment | Sole covariates. Prespecified transforms include a² − 1/3 and ab |
| U | Prior, unobserved | Generator only. Makes measured adjustment insufficient |
| T | Assignment | Treatment label for fitting and diagnostics |
| V | After assignment | Exclude. Conditioning on a mediator can remove part of the total effect |
| Y | After assignment | Outcome label on permitted folds only |
| S | Subsequent selection | Exclude. Conditioning on the collider T → S ← Y can induce association |
| True potential outcomes, probabilities and effects | Counterfactual information | Scoring only |

Require consistency of the intervention, no interference between units, conditional exchangeability given X and positive probability of both arms throughout the target population. Independent draws enforce the first two conditions by construction. Logistic assignment given X uses randomness independent of potential outcomes, except when U affects both treatment and response. With only X as common causes the backdoor formula averages E[Y | T=1,X] − E[Y | T=0,X] over the target X distribution. With hidden U the open path T ← U → Y invalidates that formula. The code verifies [DoWhy backdoor identification](https://www.pywhy.org/dowhy/) with and without U before running adjusted estimators. A positive graph result depends on the input assumptions.

## Prespecified diagnostics

Use all rows and unclipped out-of-fold scores for primary ATE estimates. Withhold adjusted estimates when identification fails, inverse-weight effective sample size falls below 40% of n, or over 5% of predicted propensities fall outside [0.01, 0.99]. These project thresholds are diagnostics, not evidence that positivity holds elsewhere. A secondary weight sensitivity clips scores to [0.15, 0.85]. This changes the estimating equation and can bias the ATE even with a correct assignment model. It does not define a new common trimmed population. A symmetric support restriction would instead target the retained subpopulation and requires a new reference distribution.

Hillstrom has its own [assignment protocol](experiment_protocol.md). Its eight permitted baseline fields are specified there. The historical source describes random allocation in thirds. No observational selection mechanism, individual effect truth or actual exposure is assumed for that source.
