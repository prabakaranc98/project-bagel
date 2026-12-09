# The story, on one page

State on 2026-12-09. This page says what we show, what we measure, and with which models.
The detail is in the files it points to. Anything not yet decided is marked *proposed*.

## The story in six lines

1. **An agent that works on an organization's data has to know what the data means.** Which table, which key, which join, and how the organization defines its own terms.
2. **A semantic layer is the lean place to start.** It sits on the data that already exists, in an open format, and every part of it can be tested against the data.
3. **We built one stack to study it,** from open parts: DuckDB, Apache Ossie, LangChain with Deep Agents, and Harbor for sandboxes and judges. Our own part is small: the tools between the layer and the model, and the traces.
4. **We measure it at three scales,** on analytics questions and on analytics-engineering work, with cheap models first.
5. **The layer helps when it holds the rule the task needs, and not when it holds only structure.** On DABstep one fee rule, written down and checked, took the same agent from 43% to 64–80%, and brought two small open models within 7 points of a larger one. On ADE-bench's dbt tasks, layers of tables, keys and the project's own documentation showed no clear gain.
6. **Agents can build and improve the layer if every part is checked; finding the rules is the hard part.** Learning from 90 answered questions matched the layer we improved by hand. Agents with skills, a critic and a Python sandbox built layers for six dbt projects for $0.33. They found structure easily, but not yet the rules the failed tasks turned on.

## The threads we show

| # | Thread | The question | What we show | What we measure | State |
|---|---|---|---|---|---|
| 1 | **A basic semantic layer** | What does one look like in a standard format, and can it be trusted? | The Ossie file for DABstep: 5 datasets, 43 fields, 5 keys, 2 joins, 6 metrics | Parts that pass a check against the data: 61 of 61. What the format cannot hold: the fee rule | Built |
| 2 | **The semantic bridge** | How does a model use a semantic layer? | An outline in the first message; a tool to read any part; a compiler from metric names to SQL that refuses a join that would inflate a sum | Which parts of the layer each run read and used, from the trace | Built |
| 3 | **Analytics questions** | Does the layer help an agent answer, on questions it was not written against? | The whole of DABstep, with and without the layer, beside outside agents on the same questions | Without the layer 42% to 43% right. With version 0, written before any question was read, 59% to 69%. With version 2, where the fee rule became tested datasets, 64% to 80%, at half the cost a question. All the gain is on hard questions | Measured on 445 of the 450 questions, one attempt, one model. Not an official score |
| 4 | **Analytics engineering** | Can the agent build, in several steps, in a sandbox, with the organization's definitions? | One script for each task: tables, two-step pipelines, charts from their own tables, data-quality reports. The four hard ones need the fee rule | Hard tasks: 1 of 4 built right without the layer, 4 of 4 with it, in half the model calls. Simple tasks: 7 of 7 either way | Measured on seven tasks of our own: 7 of 7 built right in every condition. With the layer, 3.6 to 3.9 shell commands a task against 6.0, at about a third of a cent a task. The tasks are too easy to separate the conditions |
| 5 | **Harness engineering** | Does the agent use its tools and the layer rightly? | The same agent on the plain loop and on Deep Agents. What traces showed | Tool use from traces. The compiler was called 4 times in the first 36 runs where it was on offer, and never in the 43 since. Four faults in our own harness, found and fixed | Measured |
| 6 | **Sandbox and judge** | Is the work checked by something the agent cannot see? | Harbor's containers; hidden deterministic tests; our agents running inside | Harbor's verifier and our judge agree on 93 of 96 answers | Built |
| 7 | **Scale** | What changes with hundreds of tables? | data-eng-bench: 579 source tables, 8,347 columns, 2,914 models built on them | Plain profiling proposes 3,141 keys and 516,111 join tests. Structure brings that to 264 tests | Counted. No task run |
| 8 | **Building and upgrading the layer** | Who writes the layer when no person can? | A closed loop: code for what code can decide, agents where judgement is needed, a critic, a check on every part, Ossie as the contract, one skill for each stage | Parts kept and refuted; coverage of what tasks touch; effect on ADE-bench; cost | Built 2026-12-09: proposers with five skills, a critic, checks, a Python sandbox; layers for six projects. On ADE-bench no clear gain (see below) |
| 9 | **The brain** | What does the layer not hold, and what keeps it right? | The prose rule that nothing tests; statements that each carry a check; one brain for discovery, engineering and inquiry | Not measured yet | Core built. Shown as where this leads |

Threads 1 to 6 are what we can show now. Thread 7 is a first measurement. Threads 8 and 9
are where it goes.

## Results added on 2026-12-09

| Thread | What we did | Result | State |
|---|---|---|---|
| Small models | Qwen 4 35B and Inkling Mini on DABstep's frozen test set of 120, without and with the layer | 43% → 77% and 45% → 82%; `gpt-6-luna` 49% → 83%. Known verdicts: +31 and +33 points | Measured, one attempt |
| Why they gain | Their traces, read as totals | Without the layer, Inkling Mini ran out of budget in 37% of runs and misread the fee rule in 46%; with it, 3% and 7% | Measured |
| A layer that learns | Three batches of 30 answered questions; 323 questions it never read; start and final round run three times | +7.9 points (+5.6 to +10.4, known verdicts) against our hand-made layer's +5.5. Larger on question types it never saw | Measured; the first row of EVAL's results log |
| dbt work, ADE-bench | 48 tasks under Harbor: no layer, a layer found by code, the project's documentation, an agent-built layer, a learned one | Every interval includes zero (+2 to +6 points). The tasks fail on meaning such as running totals and row grain, which those layers did not hold | Measured. A fair layer for each task, built in its own container, is being run |
| Programmatic discovery | The builder's agents given a Python sandbox | 3× the joins and 2.5× the notes, at $0.33 for six projects | Measured on the layers; not yet on tasks |

## Outside numbers, on the same questions

The benchmark's own scores for public agents, on the 445 questions we ran.

| Agent | Right |
|---|---|
| The benchmark's baseline, GPT-5.4 | 32% |
| **Ours, `gpt-6-luna`, no layer** | **42% to 43%** |
| A public agent named `Hermes_luna` | 54% |
| **Ours, `gpt-6-luna`, with the layer, version 0** | **59% to 69%** |
| **Ours, `gpt-6-luna`, with the layer, version 2** | **64% to 80%** |
| A public agent on Haiku 4.5 | 75% |
| MotherDuck, a layer tuned on the questions, Gemini 3 Flash | 100% of its cleaned set, as it reports |

## Where we stand against the mark at scale 1

| | MotherDuck, as its README reports | Ours today |
|---|---|---|
| The layer | An always-on skill and 27 context items, improved from run logs on 26 template questions | One Ossie file, version 0, written before any question was read |
| The 26 template questions | 100% is its stated target | 19 of 26 with the layer |
| The whole benchmark | 419 of 419 on its cleaned set | 59% to 69% of 445 with the layer; 42% to 43% without |
| Model | `gemini-3-flash` | `gpt-6-luna` |
| Cost a question | About $0.019 | About $0.006 |

The gap is what a closed loop has to close: the fee rules as tested parts and not as
prose, rules for how an answer is written, and upgrades from development traces.

## What we measure

| Measure | How | Where it is recorded |
|---|---|---|
| Correctness | The benchmark's own scorer for questions; a hidden deterministic check for build work | `record.json` for each run |
| Cost | Model calls, tool calls, tokens in and out, seconds, dollars. Capped for each task and each model | The meter, and the record |
| Use of tools | Every call in order, with its arguments and what came back | `trace.jsonl` for each run |
| Use of the layer | Parts read, queries compiled, SQL taken from the compiler, raw SQL that went around it | The trace |
| Quality of the layer | The share of its datasets, fields, keys, joins and metrics that pass a check | `bh semantic check` |
| Quality of the data | Named checks with the rows that fail each: duplicates, missing values, rows with no parent | The data-quality build task |
| Variation | The same setting run again. Two passes so far: 6 of 36 verdicts moved | `EVAL.md` section 6.1 |
| Fairness of a comparison | Two settings are compared only when they differ in one part | `changed(a, b)` |

## Models

| Model | Role | State |
|---|---|---|
| `gpt-6-luna` (OpenAI) | The cheap model for the whole benchmark and the build tasks | In use. $9 cap, $8.11 spent |
| `qwen/qwen4-35b-a3b`, through OpenRouter | A small open model: does the layer carry over? | Run on the 36 development questions: 15 right without the layer, 23 with it, by our judge. It used about twice the tokens of `gpt-6-luna` |
| `nvidia/nemotron-3-nano-30b-a3b`, `thinkingmachines/inkling-2-mini`, through OpenRouter | Two more small open models | *Proposed* choice. Not run: the OpenRouter key has about $0.30 of credit left |
| A larger model | A reference point for what the cheap ones miss | Not chosen |
| Gemini 3 Flash | What MotherDuck reports using for its DABstep result | Theirs, not run by us |

## What we do not claim

- **That a semantic layer helps on analytics questions.** That is published. We repeated it to learn the setup.
- **An official score.** We ran the whole benchmark and judged our answers by the benchmark's own verdicts wherever a public submission gave the same answer. For 64 of the layer's answers that verdict is not known, so we give a range. Only a submission to the benchmark gives one number.
- **Anything about the brain yet.** Its core is built and its case is made by what the layer cannot hold.

## Where each thing is

| For | Read |
|---|---|
| The numbers and how they were made | `notebooks/01-dabstep-semantic-layer.ipynb`, `notebooks/02-dabstep-build-tasks.ipynb` |
| The stack, the runs, the faults, the larger estate | `DESIGN.md` sections 20 and 21 |
| The semantic layer | `brains/dabstep/` |
| The build tasks | `workbench/README.md` |
| What is decided and what is open | `DECISIONS.md` |
| The talk | `presentation/` |
