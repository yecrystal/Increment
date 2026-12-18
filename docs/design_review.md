# Phase 06 · design review, 17 December 2026

The [v1 protocol](experiment_protocol.md), [configuration](../configs/experiment.yaml) and [split lock](../data/manifests/hillstrom_split_v1.json) remain unchanged. This review records the design in force before opening the confirmatory partition. This local freeze is not an external preregistration.

## Historical question

Among the challenge's prior-year buyers, how does assignment to a particular promotion change the chance of purchasing over the following two weeks? Compare Mens E-Mail with No E-Mail first, then Womens E-Mail with No E-Mail. Use all assigned units for each pair, including non-visitors. The names describe merchandise. They do not define customer gender. Estimate assignment effects only. Delivery, opening, exact campaign dates, costs and household clusters are unknown.

The [publisher's description](https://blog.minethatdata.com/2008/03/) supports nominal random assignment in thirds. Counts need not be equal. No assignment log independently verifies realized randomization, blocking or independence. Conditioning on the men's and control arms implies a nominal probability of one half given membership in that pair. This probability is a design assumption for later policy evaluation.

Preserve the two-member Holm family for conversion. Label the marginal 95% score intervals and spend comparisons separately from familywise tests. An unresolved integrity failure blocks confirmatory interpretation. Assess possible precision gains using the same assigned population. Never condition on visit, purchase, spend, delivery or opening. The eight verified pre-assignment features match the [dictionary](data_dictionary.md). Exclude identifiers and the campaign label from baseline features.

## Audit trail

- At 19:49 UTC the configuration and protocol were on disk, before the first training report at 19:50 UTC. The checksum, schema, field completeness, range and storage checks had touched all rows. No arm outcome comparison had been run by this project.
- Recomputed all four definition digests, the private membership digest, configured arm labels and the baseline allowlist. Joined only the exported training keys to the private membership table. All 25,600 matched train, with zero unmatched records. The complete membership table had 64,000 distinct keys across 64,000 rows. No validation, confirmatory or policy outcomes were used in the EDA.
- The remaining 9,600 validation, 16,000 confirmatory and 12,800 final policy records have distinct roles. Disjointness is verifiable at the record level. The absence of source person identifiers prevents deduplication across records or verification of person-level independence.
- No amendments at the design gate. Subsequent analysis access through the sample loader is recorded under the private split directory. See the [ledger](../PROJECT_STATUS.md) for stage-level access. The loader records workflow use, not arbitrary access by the machine owner.

## Future trial, separate from retrospective evidence

Before enrollment, define consent and suppression rules, approve the contact cap, baseline, minimum meaningful absolute change and safety thresholds. Start with 1:1:1 allocation, two-sided family alpha 0.05 and target power 0.80. Allocate error across contrasts explicitly when sizing. Use an independent persistent customer identifier, store the assignment and treatment version before sending, and log delivery, bounces and exposure separately.

Set a fixed sample size and close the two-week window for the last participant before the single planned efficacy read. Monitor complaints, opt-outs, delivery failures and overlapping campaigns against approved operational thresholds. Pause for safety or data loss and report deviations. Do not reinterpret an unplanned early stop as a successful efficacy test. Costs, thresholds and baseline inputs require business approval. No prospective experiment has been run.
