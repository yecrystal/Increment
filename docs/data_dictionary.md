# Data dictionary · Hillstrom v1

The [publisher's March 20 field definitions](https://blog.minethatdata.com/2008/03/) establish the timing below. The declared unit is one CSV record representing a customer. The composite key uses a project namespace and the one-based data record ordinal within the verified snapshot, excluding the header. It is stable only for that release. No source customer key, household key or experiment ID is available. Repeated covariate combinations are legitimate and retained. Customer uniqueness and interference across households cannot be independently checked.

| Input → analysis column | Type and validation | Role |
| --- | --- | --- |
| Derived `experiment_id`, `unit_id` | Source plus version namespace and positive integer, unique pair | Linkage only |
| Derived `source`, `source_version` | Publisher dataset label and release date | Lineage only |
| `segment` → `assignment` | No E-Mail, Mens E-Mail or Womens E-Mail | Assigned campaign, subject to design assumption |
| Unavailable → `exposure` | Nullable boolean, always unknown | Excluded |
| `recency` | Integer 1–12 | Prior months since purchase |
| `history`, `history_segment` | Nonnegative dollars with at most two decimals and one of seven source bands | Prior year spending and band |
| `mens`, `womens`, `newbie` | 0/1 → boolean | Prior year category purchases and new customer indicator |
| `zip_code` | Rural, Urban or source spelling Surburban | Baseline area category, no individual ZIP |
| `channel` | Phone, Web or Multichannel | Prior purchasing channel |
| `visit`, `conversion` | 0/1 → boolean | Site visit and purchase in the following two weeks |
| `spend` | Nonnegative decimal dollars with at most two decimals | Two-week spend, including measured zero |

The `baseline` view excludes assignment, exposure and all outcomes. Remove both keys before fitting. Keep original categories. No clipping, imputation, deduplication by features or normalization of band labels. Actual dates, delivery, currency jurisdiction, costs and margin are unknown.

The pinned source hash, ordered header and dimensions are snapshot gates. Reject a changed file for review. Within a recognized schema the loader routes malformed records with their original ordinal and first failing field to private `quarantine.csv`. Empty source fields are missing. Declared binary, category and numeric ranges are exhaustive. A duplicate composite key fails the database load. The loader checks key uniqueness, reconciles accepted plus rejected against input, and compares both directions of the Parquet and DuckDB multiset difference. Quarantine blocks the analysis freeze until resolved.

`make etl` rebuilds derived files under `data/processed/hillstrom/2008-03-20/` in temporary storage before replacing outputs. `lineage.json` binds source, SQL, transformation and output hashes. `validation.json` records counts and failure reasons. Compare sorted logical rows on rerun because physical database bytes may change. Run one writer at a time.
