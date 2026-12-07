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
