# Evaluation spec — company brain on data-eng-bench

Status: **draft v0, 2026-12-06, proposed.** Not frozen. The framework requires this spec to be
fixed before building; thresholds marked TBD are set after the no-brain baseline and before
any brain exists. Changes after Phase 1 go in DECISIONS.md with a reason.

## Objective (proposed; PROBLEM object 6 is still open)
With a brain discovered under a fixed budget, a fixed coding agent resolves at least **X**
points more of the held-out tasks than with no brain, or the same share at no more than
**Y%** of the cost. X and Y are TBD.

A second question rides on the same runs: does an existing open-source tool already do this
well? If S3 matches S4, our own builder adds nothing and the harness is the contribution.

## Settings compared
| Setting | What the task agent gets |
|---|---|
| S0 No brain | The benchmark as shipped |
| S1 Profile cards | Mechanical statistics per table and column. No model involved |
| S2 Hand-written brain | Entries written by a person in one day |
| S3 Existing tool's brain | Context built by an open-source tool such as ktx, run as its documentation says |
| S4 Discovered brain | Entries written by our discovery loop under a fixed budget |

Same task agent, model, time limit and delivery mode in every setting.

## Metrics
| Metric | Why it reflects the objective | Pass threshold |
|--------|-------------------------------|----------------|
| Primary: share of held-out tasks resolved on one attempt, mean of 3 runs | A task counts only when every hidden assertion passes | S4 minus S0 at least X (TBD) |
| Secondary: share resolved on all 3 runs | Consistency | Reported |
| Secondary: share of assertions passed | Shows partial progress | Reported |
| Resource: cost and tokens per trial | The brain may pay off as cost before it pays off as pass rate | S4 at most Y% of S0 (TBD) |
| Resource: SQL queries before the first file edit | Direct measure of exploration saved | Reported |
| Resource: discovery cost | Paid once; reported alone and spread per task | Within the budget set in advance |
| Guardrail: brain check pass rate | An entry with a failing check is not delivered | 100% of delivered entries |
| Guardrail: no ticket-specific entries | Leakage | 0 found by lint and by review |

## Test set
- Source: the 103 tasks of data-eng-bench (65 analytics, 16 fixes, 9 dimensional modeling, 13 data engineering).
- **Development: the publisher's 30-task subset** (`configs/fast-30.txt`). Every experiment and the improvement loop use only these.
- **Held out: the other 73 tasks.** Run once per frozen setting. Their traces are never read by the improvement loop.
- Frozen on: not yet. Freeze by recording the two task lists and the benchmark revision.
- Known weakness: all tasks share one warehouse, so development and held-out tasks are not independent. A fact about the warehouse learned from a development failure may help a held-out task. That is intended. A fact about a ticket is leakage.

## Baselines
| Baseline | Description | Score |
|----------|-------------|-------|
| Trivial | S0, no brain | Not run |
| Simple credible, no model | S1, profile cards | Not run |
| Reference | S2, hand-written brain | Not run |
| Existing solution | S3, an open-source tool's brain | Not run |
| Published, for orientation only | 56.6% to 73.8% on one attempt, by model and agent (Snowflake, August 2026, all 103 tasks) | Publisher's numbers |

## Harness
Command (from the benchmark README, not yet run here):
`harbor run --config configs/data-eng-bench-duckdb.claude-code.yaml --path tasks $(sed 's/^/-i /' configs/fast-30.txt)`
Output: the runner's job folder, parsed into `runs/` as one row per trial.

## Statistics
- Compare settings task by task (paired), since the tasks are the same.
- Report an interval from resampling tasks, and the spread across the 3 runs.
- A difference smaller than the run-to-run spread is reported as no difference.

## Failure analysis plan
- Slices: task category, difficulty, source systems touched, number of models in the reference solution.
- Label each failed trial: wrong table, wrong meaning, wrong logic, gave up or timed out, infrastructure.
- For S2, S3 and S4: which entries were delivered, which were used, and whether a used entry was wrong.
- What errors cost the person relying on the result: a pipeline that runs but is wrong at the edges earns no credit here, which matches the real cost.

## Results log
| Date | System | Primary | Guardrails | Resources | Notes |
|------|--------|---------|------------|-----------|-------|
