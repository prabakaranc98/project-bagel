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

**DABstep, scale 1** (*proposed*, in use for development only since 2026-12-08)

| Set | Use | DABstep |
|---|---|---|
| Development | What we look at while iterating | 36 questions: the benchmark's 10 with its own answers, and 26 with inferred answers, one for each question template |
| Test | Frozen | 120 questions, 20 easy and 100 hard: a seeded draw from the 413, written to `tasks/dabstep-splits.json` on 2026-12-08 before any of them was run |
| Held-out | Untouched until the final run of a frozen setting | 293 questions. Run once on 2026-12-08, with the setting that was frozen for the test set, so that the whole benchmark could be set beside outside numbers. Read as totals only |

- The benchmark does not publish answers for its 450 questions. We use the answers that MotherDuck's open project inferred from public submissions, and leave out the 5 it found to be wrong. On the 6 questions that also have an official answer, the inferred answer scores as correct.
- Harbor's DABstep dataset takes its answers another way, from public submissions the benchmark itself marked correct. Section 6 records how often the two judges agree.
- **The benchmark's own verdicts are the measure we report.** The benchmark publishes every scored submission. We folded 2,331 of them, about a million scored answers, into one table (`data/dabstep/official/`). Where a public submission gave the same answer as one of ours, its score is the benchmark's verdict on ours. Where none did, the verdict is not known, and we say how many answers that is.
- Our judge with inferred answers is lenient: it never fails an answer the benchmark passed, and of the answers it passes whose verdict is known, the benchmark failed about one in seven. Harbor's verifier agrees with ours on 239 of 240 answers, so it is as lenient.
- The judge is the benchmark's own scorer, unchanged (`harness/adapters/dabstep_scorer.py`). An expected answer is read only inside the judge and is never written to a record or a trace.
- Known weakness: held-out questions are other instances of the same 26 templates. Anything tuned on the development questions carries to them by construction. A high score after tuning on development says little about a new kind of question.
- Known weakness: 33 of the 36 development questions are hard ones, and 30 of those 33 are about fees. The split says little about simple aggregation, which is where a compiled query would be used.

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

### 5.1 How the learning experiment is judged

This protocol for `runs/learn-dabstep-1` was written while its evaluation was running, before round 3 or the hand-made reference had been scored.

1. **Learning and evaluation share no question.** There are 3 learning batches of 30 and an evaluation set of 323, drawn once with a seed. Their overlap is checked: it is 0.
2. **One change.** Every layer version is scored on the same 323 questions with the same harness version, data fingerprint, prompt, tools and limits. `changed(round-0, round-k)` lists only `brain`.
3. **Paired.** A difference is taken question by question, on the questions both runs answered, with a 95% interval from resampling questions.
4. **A range for the judge.** The low end counts only answers the benchmark itself scored right. The high end adds answers of unknown official verdict that our judge passes. A gain is claimed only if the low end's interval is above zero, so that a layer cannot gain by moving answers to where no official verdict is known.
5. **The noise floor comes from repeats.** The starting layer is run three times:
   - twice at the start;
   - once at the same time as the later rounds, to catch a model service that drifts over the hours.

   Each round is compared with the mean of the repeats, and a gain must exceed the spread between them (rule 7). The final round is also run three times (rule 3).
6. **Infrastructure errors are re-run, not scored.** A run that a dropped connection ended is run again under the same code, and only its rerun counts.
7. **Leakage is read, not assumed.** The admitted notes are read for answers, numbers or names tied to one question. On 2026-12-08 none was found: every note states a rule.
8. **Within-template transfer is reported apart.** Many DABstep questions repeat a template with other parameters. The gain is split by whether a question's template, with its numbers and names masked, appeared in a learning batch. These are totals only (rule 22).
9. **Against a reference.** The hand-improved layer (version 3) is scored on the same 323 questions, so that learning is compared with what a person did by hand from development traces.

## 6. Results log

Benchmark results only. Results on synthetic data are kept in
[workbench/README.md](workbench/README.md) and never appear in this table.

| Date | Proof | Setting | Primary | Beside it | Notes |
|------|-------|---------|---------|-----------|-------|
| 2026-12-09 | P4, self-improving (alpha A14) | DABstep, 323 questions from the test and held-out sets that the improver never read; `gpt-6-luna`; harness `6218b2a0`; the starting layer v0 and the layer after round 3, each run three times | Round 3 minus the start, by known official verdicts: +6.5 points, interval +4.1 to +9.0. The three start runs differ by 0.9 to 2.2 points | With our judge where the verdict is unknown: +12.2 (+8.8 to +15.5). Round 2, one run: +7.9 low, +13.7 high. Hand-made v3, one run: +5.5 low, +11.2 high. On question types absent from learning, round 2: +13.8 low | Protocol in section 5.1, written before round 3 was scored. `runs/learn-dabstep-1`, `notebooks/04-dabstep-learning.ipynb`. Every run that a rate limit ended was run again on the same code |

A row needs a frozen setting, at least three runs (rule 3) and questions outside development.

### 6.2 Test-set measurements, one attempt

Questions outside development, a frozen setting, and one attempt. Not yet a row above,
because rule 3 asks for three runs.

| Date | Environment | Setting | Primary | Beside it | Notes |
|------|-------------|---------|---------|-----------|-------|
| 2026-12-08 | DABstep, frozen test set of 120 (20 easy, 100 hard) | `gpt-6-luna`; no layer against the layer read; layer `semantic:51db4d1797c6` | 54 and 87 of 120 by the benchmark's verdict where known. Read minus none: +0.28, interval +0.17 to +0.38 | By our lenient judge: 59 and 95 | `runs/dabstep-test-v1`, `notebooks/03-dabstep-test-set.ipynb` |
| 2026-12-08 | DABstep, the whole benchmark: 445 of 450 questions | The same | No layer 42.0% to 43.1%. Layer 58.7% to 69.0%. Difference +0.17 to +0.26 | Hard, of 374: 128 to 133, and 200 to 246. Easy, of 71: 59 and 61. No run failed | The low figure counts answers the benchmark scored right; the high one adds 5 and 46 answers of unknown verdict that our judge passes. `runs/dabstep-heldout-v1` with the two above |
| 2026-12-09 | DABstep, frozen test set of 120 | Qwen 4 35B and Inkling Mini, no layer against layer v3 read; one attempt | Qwen 52 and 92 of 120; Inkling Mini 54 and 99, by our judge. Where the benchmark's verdict is known: Qwen 48 and 85, +0.31 (interval +0.21 to +0.41); Inkling Mini 53 and 93, +0.33 (+0.24 to +0.43) | gpt-6-luna on the same questions: 59 of 120 without the layer and 99 of 119 with v2. Runs stopped by a limit, without and with: Qwen 17 and 3, Inkling Mini 44 and 3. `runs/dabstep-test-models-v3`; trace totals in `notebooks/trace-patterns/small_models_layer.py` |
| 2026-12-09 | ADE-bench under Harbor, 48 tasks | `gpt-6-luna`; no layer, the layer found by code at setup, the documented layer, the agent-built layer, and the learned layer (33 evaluation tasks); mean pass over valid attempts | No layer 57% (115 trials). Against it, paired by task: found by code +5.7 (interval −3.6 to +15.3), documented +4.3 (−4.9 to +13.9), agent-built +2.3 (−6.6 to +12.0), learned +3.3 (−9.3 to +17.2) | No layer helped measurably. 8 of 48 tasks flip between attempts with no layer. 101 trials lost to a sleeping laptop are left out; the documented, built and learned layers have one attempt. `runs/ade-v1`, `notebooks/trace-patterns/ade_attempts.py` |

### 6.1 Development measurements

These are not results. They are what we looked at while building, on development
questions, and they are here so that a later result can be traced back.

| Date | Environment | What was compared | Numbers | Notes |
|------|-------------|-------------------|---------|-------|
| 2026-12-08 | DABstep, 36 development questions | No layer, layer read, layer read and compiled; `gpt-6-luna`; one attempt | 13, 26 and 26 of 36. Read minus none: +0.36, interval +0.17 to +0.56 | Second pass, judged again after a fix to how a final reply is read. `runs/dabstep-dev-v1`, `notebooks/01-dabstep-semantic-layer.ipynb` |
| 2026-12-08 | The same | The layer-read condition on the plain loop and on Deep Agents | 26 and 26 of 36; a third more input tokens on Deep Agents | Its own tools were never called |
| 2026-12-08 | The same, first pass | The same three conditions, before three harness fixes | 13, 24 and 26 of 36, judged again | `runs/dabstep-dev-v0`. 6 of 36 verdicts differ from the second pass in each condition |
| 2026-12-08 | DABstep under Harbor | Harbor's verifier against our judge, on the answers our runs gave | Agree on 93 of 96 | The 3 are one question, `dabstep-2762` |
| 2026-12-08 | DABstep, 36 development questions | `qwen/qwen4-35b-a3b`, no layer against the layer read | 15 and 23 of 36 by our judge; +0.22, interval +0.08 to +0.39. By the benchmark's verdict where known: 14 and 19 | 12 of 72 runs were stopped by the money limit for one question. About twice the tokens of `gpt-6-luna` |
| 2026-12-08 | DABstep, 36 development questions | Three small models, no layer against layer v3 read | By our judge: Nemotron 3 Nano 6 and 16 of 36; Qwen 4 35B 13 and 26; Inkling Mini 11 and 30. On the 26 with an official verdict where known: 3 and 9 (+0.23, interval +0.04 to +0.42); 8 and 19 (+0.42, +0.23 to +0.62); 8 and 21 (+0.50, +0.31 to +0.69) | `runs/dabstep-dev-models-v3`. Runs stopped by a limit, without and with the layer: 12 and 4, 9 and 2, 17 and 1. Only Inkling Mini read the layer first in most runs (33 of 36); Qwen did in 14, Nemotron in 7. Trace patterns in `notebooks/trace-patterns/` |
| 2026-12-08 | ADE-bench under Harbor, 10 tasks | Engineer agent, `gpt-6-luna`, no layer | 7 of 10, $0.12 in all | `ana-eng001` passed after one model call, so its check may pass without any work. `runs/ade-baseline-v0` |
| 2026-12-08 | data-eng-bench under Harbor, 5 tasks from its development subset | Engineer agent, `gpt-6-luna`, no layer | 4 of 4 finished tasks passed (easy, two medium, very hard); 15.2 model calls and $0.10 a task | The hard task, `cohort-retention-matrix`, was lost to a dropped connection that the kit did not retry. With no failures to fix, these 5 tasks leave little room for a layer to raise the pass rate. `runs/deb-baseline-v0` |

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
