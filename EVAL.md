# Evaluation — brain harness

Status: **draft v1, 2026-12-06. Not frozen.** The framework requires this to be fixed before
building. Thresholds marked TBD are set after the first no-brain run and before any brain
exists. Changes after Phase 1 go in DECISIONS.md with a reason.

## 1. What we evaluate

![Eight things we evaluate](figures/fig11-evaluation-map.svg)

| # | Thing | Question | Measures | Judged by | When |
|---|---|---|---|---|---|
| 1 | Probe | Does the harness learn a new environment by itself? | Manual steps needed; profile errors found by hand | A person | P0 |
| 2 | Builder | How well does Discover fill the brain? | Statements kept per dollar; share rejected by checks; same result on a rerun | Checks and reruns | P2 |
| 3 | Brain itself | Is it right and complete? | Share of checks passing; known joins and keys recovered; conflicts; size | Queries on the data | P2 |
| 4 | Effect on work | Does a brain change task results? | Tasks resolved; cost; tokens; exploratory queries before the first edit | The benchmark's hidden check | P1 |
| 5 | Agent | Does the effect hold with other models? | Same brain, a smaller model, a second agent | The hidden check | After P2 |
| 6 | Transfer | Does the procedure work elsewhere, unchanged? | Gain on a new environment over gain at home | The hidden check | After P2 |
| 7 | Loops | Does the brain keep itself right? | After a planned change: stale statements caught, repaired, false alarms. After learning: gain per round on the test set, regressions, brain size | Checks, and the hidden check | P4 |
| 8 | Inquiry | Are findings true and new? | Match with planted findings; judged quality | Gold answers, then a panel of judges | P3 |

**Three kinds of judgement.** We prefer the first wherever it exists.

| Kind | Used for | How |
|---|---|---|
| Deterministic | Tasks resolved, checks, recovered joins | Code compares against a reference |
| By citation | Whether a statement's evidence supports it | The cited evidence is fetched and checked |
| By judgement | Open findings with no gold answer | At least three judges from different model families, order swapped, disagreement reported and never averaged away |

## 2. Splits

Three sets, fixed before anything is built.

| Set | Use | data-eng-bench |
|---|---|---|
| Development | What we look at while iterating | The publisher's 30-task subset |
| Test | Frozen. Tells us whether we overfit to development | 36 of the other 73 tasks |
| Held-out | Untouched until the final run of a frozen setting | The remaining 37 |

- The 73 are split by a seeded draw, balanced by category and difficulty. *Proposed.*
- Frozen on: not yet. Freezing means recording the three lists and the benchmark revision.
- Known weakness: every task shares one warehouse. A fact about the warehouse learned from a development failure may help a held-out task. That is intended. A fact about a ticket is leakage.

## 3. Rules

1. **No test item in a prompt.** No task statement, solution or check appears in any prompt or example.
2. **The builder never sees tasks.** Discover runs with no task folder mounted.
3. **Repeat every setting.** At least three runs. Report the mean and the share that passes every time.
4. **A verifying model comes from a different family** than the model whose work it checks.
5. **Declare what the agent was given:** the brain version, the prompt, the tools.
6. **The web is closed** to an agent during a task.
7. **A difference smaller than the run-to-run spread is reported as no difference.**
8. **Compare task by task.** The settings run on the same tasks, so differences are paired.

## 4. The proofs of concept

### P0 — the setup runs
- Question: does our Engineer agent complete one task end to end in our harness?
- Pass: a verdict from the hidden check, a full trace and a cost record exist. The verdict itself does not matter.

### P1 — a brain and known work
- Question: with a hand-written brain, does our Engineer agent resolve more development tasks, or the same number at lower cost?
- Settings, with the same agent, models and limits in each:

| Setting | What the agent gets |
|---|---|
| S0 No brain | The benchmark as shipped |
| S1 Profile cards | Mechanical statistics per table. No model involved |
| S2 Prose notes | The hand-written brain's content as plain text |
| S3 Hand-written brain | Typed statements, each with a check, written by a person in one day |

- Also run: one existing coding agent with no brain, as a reference for how strong our agent is.
- Primary measure: tasks resolved on one attempt, mean of 3 runs. Threshold X: TBD.
- Beside it: cost per task, tokens, exploratory queries. Threshold Y: TBD.
- Claims tested: C1 (S3 against S0) and C2 (S3 against S2), from [BRAIN.md](BRAIN.md).
- Stop rule: if S3 does not beat S0 beyond the spread on either measure, we do not build Discover on this benchmark as it stands.

### P2 — Discover builds the brain
- Question: can Discover build levels 1 to 3 at a bounded cost?
- Inside the brain: joins and keys used by the shipped code are hidden from the builder. We score the share it recovers and the share of its statements that are wrong.
- On the tasks: setting S4, a discovered brain, against S3.
- With planted errors: wrong statements are inserted, and we measure how many the checks catch.
- Claims tested: C3 and C4.

### P3 — a brain and open questions
- Question: does a brain raise the share of findings that hold up?
- Environment: not chosen. Candidates are DABstep and InsightBench.
- Claim tested: C9.

### P4 — the brain keeps itself right
- Question: after the environment changes, does the brain notice and repair itself for less than a rebuild? Does learning from development traces help on the test set?
- Self-updating: a drift set, made by changing a copy of the environment in known ways. Measures are in [BRAIN.md](BRAIN.md) section 9.5.
- Self-improving: a learning curve over rounds, scored on the test set, against no learning and against admitting every proposal.
- Claims tested: C13 and C14.

## 5. Failure analysis

- Slices: task category, difficulty, source systems touched, how much the ticket gives away.
- Label for each failed trial: wrong table, wrong meaning, wrong logic, gave up or timed out, infrastructure.
- For any setting with a brain: which statements were delivered, which were used, and whether a used statement was wrong.
- The cost of an error to the person relying on the result: a pipeline that runs but is wrong at the edges earns no credit here, which matches the real cost.

## 6. Results log

Benchmark results only. Results on synthetic data are kept in
[workbench/README.md](workbench/README.md) and never appear in this table.

| Date | Proof | Setting | Primary | Beside it | Notes |
|------|-------|---------|---------|-----------|-------|

## 7. Primitives and adapters

The code is in `src/brainharness/harness/eval/` and `src/brainharness/harness/adapters/`.

**The nouns.** Each is small and is saved as JSON.

| Noun | What it holds |
|---|---|
| Task | One thing to do in one environment: an id, the operation (discover, engineer, inquire, refresh), the statement, the split |
| Setting | Exactly what the agent was given: the agent, the brain version, how the brain was used, the model for each role, and the version of every other part of the harness that can change ([DESIGN.md](DESIGN.md) section 17.1) |
| Verdict | What the environment's own check said: passed or not, a score, the details |
| Cost | Seconds, tool calls, model calls, tokens in and out, money |
| Run facts | Seed, environment fingerprint, harness version. Together they tell a changed environment from a changed harness |
| Record | One attempt: task, setting, verdict, cost, run facts, and where its trace is |

**Scoring.** Plain functions over records: the share of attempts that passed, the share of
tasks that passed on every attempt, a paired comparison of two settings with an interval
from resampling tasks, and recovery (how many known truths a brain holds, matched on type
and on what the statement points at).

**The one-change rule, in code.** `changed(a, b)` lists what differs between two settings.
A comparison counts only when the list has one entry. This is rule 5 above made checkable.

**An adapter** stands between the harness and one environment. Every adapter answers the
same five questions.

| Question | Answer |
|---|---|
| `fingerprint()` | A value that changes when the environment's data changes |
| `probe()` | A profile: the engine, the tables with columns and row counts, whether there is code, documents or an event log, and anything that blocks use |
| `tasks()` | The tasks this environment offers |
| `query()` | A read-only query function. It is all a builder may use to look at the data |
| `verify(task, result)` | The environment's own judgement. An agent never grades itself |

- One adapter exists, for the mini-shop. The next is for data-eng-bench, where `verify` is the benchmark's hidden check run in its container and a sixth question, starting a sealed sandbox, is added.
- Found while testing: two builds of the mini-shop from one seed hold the same data and differ byte for byte. A fingerprint must be taken from the content, not from the file.
- One function runs an attempt for every way of doing Discover: probe, a new brain, the trace, the judge, the record. The mechanical baseline and a later agent go through the same function, which is what makes them comparable.
