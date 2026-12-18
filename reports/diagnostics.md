# Assignment checks

**16,000 confirmatory records passed the release checks.** The [publisher's nominal equal thirds](../docs/data_sources.md) are the reference for the Pearson chi-square test of sample ratio mismatch (p = 0.49399, review threshold 0.01). A split-level check does not establish the original randomization process.

| Assignment | N | Incomplete | Exposure N |
| --- | ---: | ---: | ---: |
| No E-Mail | 5,276 | 0 | 0 |
| Mens E-Mail | 5,326 | 0 | 0 |
| Womens E-Mail | 5,398 | 0 | 0 |

No exclusions. The ordinal keys are distinct. The source lacks identifiers for repeated customers or linked households. Exposure differences cannot be assessed and never determine eligibility.

## Baseline means and standardized differences

Maximum absolute SMD 0.0340. Compare each email with no email using the root mean of the two sample variances as denominator. Indicators show shares. Undefined SMDs use a dash. An absolute value of 0.1 or more blocks inference pending review.

| Baseline | No email | Men's | Women's | Men's SMD | Women's SMD |
| --- | ---: | ---: | ---: | ---: | ---: |
| recency | 5.7477 | 5.7582 | 5.8094 | 0.0030 | 0.0176 |
| history_segment = 1) $0 - $100 | 0.3493 | 0.3624 | 0.3507 | 0.0273 | 0.0029 |
| history_segment = 2) $100 - $200 | 0.2318 | 0.2176 | 0.2305 | -0.0340 | -0.0032 |
| history_segment = 3) $200 - $350 | 0.1948 | 0.1956 | 0.1928 | 0.0020 | -0.0050 |
| history_segment = 4) $350 - $500 | 0.0969 | 0.0980 | 0.1034 | 0.0039 | 0.0217 |
| history_segment = 5) $500 - $750 | 0.0804 | 0.0729 | 0.0785 | -0.0283 | -0.0067 |
| history_segment = 6) $750 - $1,000 | 0.0281 | 0.0323 | 0.0280 | 0.0248 | -0.0005 |
| history_segment = 7) $1,000 + | 0.0188 | 0.0212 | 0.0161 | 0.0175 | -0.0202 |
| history | 240.1119 | 243.0484 | 239.1967 | 0.0116 | -0.0037 |
| mens = False | 0.4469 | 0.4536 | 0.4511 | 0.0135 | 0.0084 |
| mens = True | 0.5531 | 0.5464 | 0.5489 | -0.0135 | -0.0084 |
| womens = False | 0.4496 | 0.4446 | 0.4516 | -0.0100 | 0.0042 |
| womens = True | 0.5504 | 0.5554 | 0.5484 | 0.0100 | -0.0042 |
| zip_code = Rural | 0.1459 | 0.1525 | 0.1473 | 0.0183 | 0.0038 |
| zip_code = Surburban | 0.4502 | 0.4508 | 0.4539 | 0.0013 | 0.0075 |
| zip_code = Urban | 0.4039 | 0.3967 | 0.3989 | -0.0146 | -0.0103 |
| newbie = False | 0.4947 | 0.4998 | 0.4963 | 0.0102 | 0.0032 |
| newbie = True | 0.5053 | 0.5002 | 0.5037 | -0.0102 | -0.0032 |
| channel = Multichannel | 0.1264 | 0.1237 | 0.1197 | -0.0081 | -0.0205 |
| channel = Phone | 0.4342 | 0.4395 | 0.4479 | 0.0107 | 0.0276 |
| channel = Web | 0.4393 | 0.4367 | 0.4324 | -0.0053 | -0.0140 |

## Synthetic assignment check

A synthetic demo hashes a version, salt and unit key with SHA-256. Private token and arm logs are under `artifacts/assignment_demo.json`. The observed synthetic counts are Mens E-Mail 993, No E-Mail 1012, Womens E-Mail 995. Historical assignments are preserved.

Seed 7112026 · [Configuration](../configs/experiments.json) · [Aggregate evidence](experiments.json)
