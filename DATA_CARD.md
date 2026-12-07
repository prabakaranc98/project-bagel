# Data card — data-eng-bench retail warehouse

Status: **v0, 2026-12-06. Not downloaded.** Everything below comes from the publisher's README
and blog post and from the repository file listing. Nothing was inspected directly. This is
the *proposed* first environment; the substrate is not yet decided (see DECISIONS.md).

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
