# Workbench

Our own synthetic environments, tasks and, later, simulated users. Everything here is made
by us and kept apart from benchmark material, so that work on synthetic cases can never
touch a benchmark's tasks, solutions or results.

## Why it exists

- **Free and offline.** We can develop the brain and Discover with no benchmark download and no model cost.
- **The truth is known.** We built the data, so we know which statements are true and which are false.
- **It can change.** Benchmarks stay fixed. Here we can change the data on purpose to test whether a brain notices.
- **It cannot contaminate.** Nothing in this folder is a benchmark task, so nothing learned here leaks into a benchmark result.

## What is here now

| Environment | What it is | Known truths | Known changes |
|---|---|---|---|
| `mini-shop` | Four tables: customers, products, orders, order lines | 10 statements that hold, 1 definition with no check, 2 statements that are false | Rename a join column; move a table to a legacy name |

Build it with `uv run bh mini-shop`. The file goes to `workbench/out/`, which git ignores.
The code is in `src/brainharness/workbench/mini_shop.py`.

## Build tasks on the DABstep data

DABstep asks questions. To exercise the harness on multi-step work we wrote seven tasks of
our own on the same public data. Each asks for one Python script, `/app/pipeline.py`, that
builds a small data product: tables as CSV files, a chart, or a data-quality report.

| Task | Level | What the script must build |
|---|---|---|
| `daily-volume` | easy | Payments and volume for each day of the year |
| `merchant-fraud` | easy | A fraud scorecard for each merchant, with the fraud rate as the manual defines it |
| `category-monthly` | medium | Volume by merchant category and calendar month: two joins, and a month from a day number |
| `scheme-mix` | medium | Each merchant's volume by card scheme, its share, and the domestic share as the manual defines it |
| `account-type-report` | hard | Two steps: a monthly table for each merchant, then a quarterly report for each account type built from it |
| `fraud-trend-chart` | medium | Two steps: a monthly fraud table, then a line chart drawn from it, as a Vega-Lite specification. The check reads the chart's mark, its fields and the data inside it |
| `data-quality` | medium | A data-quality report: six named checks, and for each the rows that fail it |
| `merchant-monthly-fees` | hard | What each merchant paid in fees each month, and the share of its volume. Needs the fee rule |
| `scheme-steering` | hard | Two steps: the fees each merchant would have paid on each card scheme each month, then the cheapest scheme and the saving. Needs the fee rule |
| `fee-dashboard` | hard | Two steps: monthly fees per merchant, then a stacked bar chart from that table. Needs the fee rule |
| `fee-rule-coverage` | hard | Data quality of the fee rules: payments no rule applies to, and rules that apply to no payment |

- **Each is a Harbor task.** The sandbox is Harbor's container, with the benchmark's files and the database built from them. The agent has a shell in it and nothing else.
- **The check is deterministic and hidden.** It deletes the output folder, runs the script from a clean state, and compares each file with a table computed from the database by reference SQL. No expected result is stored.
- **Every reference uses only tested parts of the semantic model.** The four hard tasks use its fee datasets, which reproduce the development answers for 10 of 12 fee questions. So they test whether an agent reaches and uses the organization's definition; they are not independent evidence that the definition is right.
- **Harbor's oracle passes all seven,** which tests the check, not the references.

```bash
uv run bh build-tasks        # writes the seven task folders to workbench/out/dabstep-build/
harbor run -p workbench/out/dabstep-build -a oracle -o runs/NAME/oracle      # the check, with the reference script
uv run --with harbor harbor run -p workbench/out/dabstep-build \
    -a brainharness.harness.harbor_agent:BrainEngineer -m gpt-6-luna --ak layer=read -o runs/NAME/harbor
uv run bh harbor-collect NAME && uv run bh results NAME
```

These tasks are ours, written by the same hands as the semantic layer. A number from them
tests our machinery. It is never mixed into a benchmark number. The benchmarks whose build
tasks and checks are other people's are ADE-bench and Spider 2.0-DBT, at scale 2.

## Tasks and results so far

Synthetic data. These numbers check our machinery. They are not evidence for any claim.

| Task | What it asks | Judged by |
|---|---|---|
| `mini-shop.recover` | Find the keys, joins and rules of the database and state each with a check | Recovery of the 10 known truths that carry a check |

| Date | Task | Setting | Seeds | Recall | Admitted, not a known truth | Cost |
|---|---|---|---|---|---|---|
| 2026-12-06 | `mini-shop.recover` | Mechanical baseline, no model | 0, 1, 2 | 0.60 on each (6 of 10) | 3 on each | 30 queries, under a second |

| 2026-12-08 | `dabstep-build`, 7 tasks | Engineer agent, `gpt-6-luna`, no layer / layer read / layer read and compiled | one attempt | 7 of 7 passed in each | - | $0.0041, $0.0032 and $0.0033 a task |

| 2026-12-08 | `dabstep-build`, the 4 hard tasks | Engineer agent, `gpt-6-luna`, layer version 3 delivered into the sandbox; no layer / read / compiled | one attempt | 1, 4 and 4 of 4 | - | $0.020, $0.007 and $0.009 a task |

- Hard tasks, found: without the layer the agent built fees wrong in three of four, the same rows wrong in every case. With the layer it passed all four in half the model calls (6.5 against 13.2). It read the manual every time either way. It used the layer's fee datasets in its scripts, and never took SQL from the compiler. The record is `runs/dabstep-build-v2`.
- Build tasks, found: all seven are at their ceiling for this model. With the layer the work took 3.6 to 3.9 shell commands a task against 6.0. The manual was read in every run. The compiler was never called. The record is `notebooks/02-dabstep-build-tasks.ipynb`.
- Found: the three single-column keys and the three joins.
- Missed: the two-column key of order lines, the meaning of status code 7, and both rules. This is what a Discover agent has to add.
- Admitted and not a known truth: `name` in customers, `name` in products, and `unit_price_cents` in products. Each is unique in the data, so the check passes. None is an identifier. A passing check shows agreement with the data, not intent.
- Run it with `uv run bh recover --seed 0`. Each run leaves a brain, a trace and a record under `runs/`, which git ignores.

## What comes later (*proposed*)

| Kind | Example | Used for |
|---|---|---|
| Larger synthetic estates | Several source systems with mismatched identifiers | Identity across systems; which source to trust |
| Rules in documents | A policy note that changes how a metric is computed | Discovery from documents |
| Drift sets | A benchmark copy changed in known ways | Self-updating (proof P4) |
| Derived tasks | Joins hidden from a project's own code | Discover without hand labels (proof P2) |
| Simulated users | A scripted person who gives a vague ticket and answers questions | Tasks where the agent must ask before acting |
| Planted findings | A known cause placed in the data | Inquiry (proof P3) |

## Rules

1. Nothing from a benchmark's `solution/` or `tests/` folder is ever copied here.
2. Every synthetic environment has a seed, and the same seed gives the same data.
3. Every synthetic environment states its known truths in code, so a result can be scored without a person.
4. A result on synthetic data is reported as such. It is never mixed into a benchmark number.
