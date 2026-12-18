# Interview guide

**What decision did the project change?** The historical promotion had a positive average effect, but its predicted customer ranking did not establish an advantage at equal coverage. I would test the targeting decision separately.

**Why ITT?** Opening an email or visiting the site occurs after assignment. Conditioning on either can destroy comparability. I retained every assigned record and included zero spend.

**How did you protect the analysis?** I froze row memberships before comparing outcomes. Training, model selection, average-effect inference and policy evaluation used disjoint records. Source ordinals protect against row reuse but cannot identify duplicate people.

**Why check SRM and balance?** SRM compares observed counts with the published allocation. Standardized differences describe baseline comparability. Neither establishes that the implementation was correct. Unresolved failures block interpretation.

**Why keep the CUPED result?** Historical spend was a weak precision covariate. The estimated variance reduction was only 0.056%. A near-null result shows the importance of comparing uncertainty on the same target.

**When would you refuse to estimate?** My DAG distinguishes measured confounding from an open path through an unobserved cause. Weights also require support. In the hidden and poor-overlap scenarios the system withheld adjustment.

**How does DML differ from AIPW here?** AIPW augments predicted outcomes with inverse-weighted residuals. The residualized DML implementation fits treatment interactions with cross-fitted nuisance predictions and averages the fitted conditional differences. Its basis needs to represent effect variation. Both need defensible identification.

**Why keep a simpler learner?** The forest had higher validation Qini but its paired improvement interval crossed zero. The rule favored a simpler model under uncertainty. Looking at the test results to change the winner would invalidate the evaluation.

**What did you build?** The local package, statistical pipelines, validation and Streamlit demo use third-party historical data and separate known-truth simulations. Be prepared to walk through the unit contract, selection rule, evaluation denominator, technical dependencies and AI-assisted development. No live campaign or production deployment is claimed.
