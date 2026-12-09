# Data card — DABstep payments (in use)

Status: **v1, 2026-12-08. Downloaded, loaded, profiled and used.** Scale 1 of our three
experiments. What we know about its meaning is in `brains/dabstep/`.

| Field | Value |
|-------|-------|
| Source / publisher | Adyen, with Hugging Face |
| URL / endpoint | https://huggingface.co/datasets/adyen/DABstep |
| Catalog id (`_commons/catalog/datasets.md`) | `adyen-dabstep` |
| License / terms | CC BY 4.0 (dataset card's licence field) |
| Access method | Direct download of seven context files, about 24 MB, into `data/dabstep/context/`, which git ignores |
| Format, size | One CSV of 138,236 payments; two JSON files (1,000 fee rules, 30 merchants); two CSV lookups; a manual and a readme in Markdown |
| Time span, refresh cadence | One year, 2023. Static |
| Unit of observation (one row = ?) | One card payment (`payments`), keyed by `psp_reference`. One fee rule (`fees`), keyed by `ID` |
| Key fields | `psp_reference`; `merchant` (joins payments to merchants); `merchant_category_code` (joins merchants to category codes) |
| Contains PII? How handled? | Synthetic. It has columns shaped like personal data (email, IP and card number), as hashed strings. We do not publish rows |

## How collected
Published by the benchmark's authors as the context for 450 analysis questions. We did not
read how the data was generated.

## What ships beside the data
- 450 questions without answers, and 10 development questions with answers. The benchmark's scorer, which we use unchanged.
- Answers for the 450 are not published. Two outside sources infer them: MotherDuck's open project, from public submissions; and Harbor's DABstep dataset, from submissions the benchmark marked correct.

## Known issues
- The readme lists values for `card_scheme` and `acquirer_country` that the data does not have.
- The category code is text in the lookup file and a number in the others. Our loader makes it a number.
- Only 5 of the 30 merchants have payments.
- A fee rule matches a payment through nine conditions with wildcards. No join states it, and the semantic layer holds it as prose.
- The two sources of expected answers disagree on at least one question we ran, `dabstep-2762`.
- The benchmark is public, so models may have seen it.

## Splits
*Proposed*, in `EVAL.md` section 2: 36 development questions, 413 held out, 5 left out.
Test set frozen on: not yet

## Pipeline
`uv run bh dabstep` builds `data/dabstep/dabstep.duckdb` with `src/brainharness/harness/adapters/dabstep.py`.
The same build runs inside Harbor's containers, and gives the same content fingerprint.

---

# Data card — data-eng-bench retail warehouse

Status: **v0.1, 2026-12-08. The database file is downloaded and counted. Nothing else is.**
Only `base-image/database/retail.duckdb` was fetched, into `data/data-eng-bench/`, which
git ignores. No task, solution or test was fetched. Counted directly: 20 schemas; 579 source
tables in 19 of them, with 8,347 columns; 2,914 models in `main` (2,690 views and 224
tables); 40,539 columns and 883,537 rows in all; 164 declared primary keys. The rest of this
card still comes from the publisher's README, its blog post and the repository listing.
This is scale 3 of our three experiments (`DESIGN.md` sections 20 and 21).

| Field | Value |
|-------|-------|
| Source / publisher | Snowflake Labs with Bespoke Labs |
| URL / endpoint | https://github.com/Snowflake-Labs/data-eng-bench |
| Catalog id (`_commons/catalog/datasets.md`) | `snowflake-data-eng-bench-retail` |
| License / terms | Apache-2.0 (repository) |
| Access method | Bulk download: git clone, then Git LFS for the database file |
| Format, size | One DuckDB file, `base-image/database/retail.duckdb`, about 489 MB |
| Time span, refresh cadence | Not checked. Static per benchmark revision |
| Unit of observation (one row = ?) | No single unit: 579 source tables in 19 schemas, about 8,000 columns (publisher's figures) |
| Key fields | Not inspected |
| Contains PII? How handled? | Not checked. Whether the data is synthetic is not stated in what was read |

## How collected
Not read. The publisher describes it as a retail warehouse spanning orders, finance,
procurement, marketing and inventory. The shipped project's staging folders name these
source systems: analytics, audit, customer, digital, finance, ga, hr, inventory, legacy,
marketing, orders, payments, pos, procurement, product, raw_pos, reference, sap, sfdc, wms.

## What ships beside the data
- A dbt project: 1,526 staging, 41 intermediate, 786 mart and 3 data-quality SQL files (counted from the repository listing), with schema and source description files.
- 103 tasks. Each has an instruction, a sandbox definition, a reference solution (`solution/solve.sh`) and tests (`tests/test_outputs.py`).
- No documents, glossary, query logs or event logs.

## Known issues
- None inspected yet.
- Reference solutions and tests are in the same repository as the data. Anything that builds the brain must be kept away from them.
- The benchmark is public, so models may have seen it.

## Splits
Proposed in EVAL.md: the publisher's 30-task subset for development, and the other 73 tasks
divided into a test set of 36 and a held-out set of 37.
Test set frozen on: not yet

## Pipeline
Not built. What the setup needs is in DESIGN.md section 12. The fetch and run commands are in
the benchmark's own README.
