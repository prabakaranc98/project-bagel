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

## Tasks and results so far

Synthetic data. These numbers check our machinery. They are not evidence for any claim.

| Task | What it asks | Judged by |
|---|---|---|
| `mini-shop.recover` | Find the keys, joins and rules of the database and state each with a check | Recovery of the 10 known truths that carry a check |

| Date | Task | Setting | Seeds | Recall | Admitted, not a known truth | Cost |
|---|---|---|---|---|---|---|
| 2026-12-06 | `mini-shop.recover` | Mechanical baseline, no model | 0, 1, 2 | 0.60 on each (6 of 10) | 3 on each | 30 queries, under a second |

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
