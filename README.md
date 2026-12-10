# Brain harness: ontology, semantic layer and discovery for agents

We are building one generic, open-source project with two components.

- **The brain** is an interoperable semantic model of an organization: what things mean, how
  they connect, what limits them and how they change. It is one portable folder.
- **The harness** uses the brain to do work. It has three operations. **Discover** fills the
  brain from evidence. **Engineer** uses it for known work. **Inquire** uses it for open
  questions. Each is proven on a benchmark.

We build our own setup on a few standards. Agents use LangGraph, LangChain and Deep Agents.
The semantic layer is in the Apache Ossie format. Tasks, sandboxes and judges follow Harbor.
The engine is DuckDB.

**The story on one page, with the threads we show, what we measure and the models: [STORY.md](STORY.md).**

![A loop from the organization through discovery to the brain, which serves engineering and inquiry](figures/fig2-generic-loop.svg)

## Where the build stands (2026-12-09)

**Every result on one page, regenerated from the records: [results/index.html](results/index.html)** (`uv run python results/make_results.py`).

Three scaled experiments on one stack ([DESIGN.md](DESIGN.md) sections 20 and 21). Every number below comes from records under `runs/`, read by a notebook or a script. "Known verdicts" means the benchmark's own verdict, taken from public scored submissions; "our judge" adds answers whose official verdict is unknown.

### At a glance: experiments

| # | Question | Setup | Result | State |
|---|---|---|---|---|
| 1 | Does a semantic layer help an agent answer analytics questions? | DABstep, 445 questions, `gpt-6-luna`; no layer, layer v0, layer v2 | 42–43% right without a layer, 59–69% with v0, 64–80% with v2. On the 413 questions never used for tuning: +22 to +37 points (v2) | Done, one attempt |
| 2 | Does it help smaller models? | DABstep's frozen test set of 120; Qwen 4 35B, Inkling Mini; no layer against v3 | Qwen 43% → 77%, Inkling Mini 45% → 82%; `gpt-6-luna` 49% → 83%. Known verdicts: +31 and +33 points | Done, one attempt |
| 3 | Why do small models gain? | Traces of experiment 2, read as totals | Without the layer, Inkling Mini was stopped by a limit in 37% of runs and misread the fee wildcard in 46%; with it, 3% and 7% | Done |
| 4 | Does it help build pipelines? | 4 hard build tasks of our own, in Harbor's containers | 1 of 4 built right without the layer, 4 of 4 with it, at half the model calls | Done; our tasks share the layer's fee rule |
| 5 | Can the layer improve itself from traces? | Learning loop: 3 batches of 30; 323 evaluation questions; start and final round run three times each | Round 2: +7.9 points (+5.6 to +10.4, known verdicts), against our hand-made layer's +5.5. Larger on question types it never saw | Done; first row of EVAL's results log |
| 6 | Does a layer found by code help dbt work? | ADE-bench, 48 tasks, layer discovered at setup with no model, about 2.4 attempts a task | +5.7 points against no layer (interval −3.6 to +15.3): not significant. The tasks fail on meaning; the layer held structure only | Done |
| 7 | Does a layer built by agents help? | Proposers with skills, a critic, checks; once per project, $0.20 in all. The documented layer as control | Documented +4.3 (−4.9 to +13.9), agent-built +2.3 (−6.6 to +12.0) against no layer; agent-built against documented −2.1. With a Python sandbox the agents found 23 joins and 32 notes, against 7 and 13; not yet run on ADE | Done, one attempt each |
| 8 | Can that layer improve from ADE traces? | 15 learning and 33 evaluation tasks, split drawn before any result | The learner added 17 parts; learned against agent-built −3.0 (−15.2 to +9.1) | Done, one attempt |
| 9 | Baseline on a larger estate | data-eng-bench, 5 development tasks, no layer | 4 of 4 that finished passed | Baseline only |

### At a glance: what is built

| Component | What it does | Tested by |
|---|---|---|
| The brain's semantic layer | One Apache Ossie file per version; every key, join and metric checked against the data | `tests/test_semantic.py` |
| Layer versions | A version is the file's hash, recorded on every run; `bh layers` finds the file for each version a run used | `tests/test_semantic.py` |
| The semantic bridge | Outline in the first message, `semantic_describe`, `semantic_query`, `sql`; records which parts were used | `tests/test_bridge.py` |
| The kit | One lean agent loop: prompt, tools, meter, limits, retries, trace | `tests/test_kit.py` |
| Inquire and Engineer agents | Answer questions; build in a container with a shell | `tests/test_kit.py`, `tests/test_engineer.py` |
| Our agents under Harbor | Harbor builds the task and judges it; the layer is written into the container | `tests/test_harbor.py` |
| Discovery by code | Inventory, lineage, keys, joins, a draft Ossie layer | `tests/test_estate.py` |
| Discovery by agents (alpha A17) | Proposers with five skill files, a critic, checks, assembly; once per project | `tests/test_builder.py` |
| Learning loops | Improve a layer from scored batches (DABstep) or task traces (ADE); every edit checked | `tests/test_learn.py`, `tests/test_builder.py` |

### Money

`gpt-6-luna`: $34.30 of a $40 cap. OpenRouter models together: $8.68 of a $12 cap. Caps and their raises are in `DECISIONS.md`.

The folder name still says NYC Open Data, which was the first data substrate we considered.

### Answering questions: the whole benchmark, 445 of DABstep's 450 questions

`gpt-6-luna`, one attempt for each question. Version 0 of the layer was written before any
question was read. Version 2 was improved from development questions and their answers;
its gain holds on the 293 questions that played no part in that.

| | No layer | Layer, version 0 | Layer, version 2 |
|---|---|---|---|
| Right, counting only answers the benchmark has scored right | 42.0% | 58.7% | **63.8%** |
| Right, adding answers nobody has submitted before that our judge passes | 43.1% | 69.0% | **80.4%** |
| Hard questions, of 374 | 128 to 133 | 200 to 246 | **225 to 299** |
| Easy questions, of 71 | 59 | 61 | 60 to 61 |
| Model calls a question | 6.8 | 5.6 | **4.4** |
| Cost a question | $0.0081 | $0.0062 | **$0.0042** |

- **What changed in version 2:** the fee rule, which version 0 held only as prose, became three tested datasets in the layer. The agent queries them instead of matching 1,000 fee rules by hand. Version 3 is the same, written the way the Ossie specification asks ([DESIGN.md](DESIGN.md) section 20.13).
- **The layer now adds between 22 and 37 points, all of it on hard questions,** and halves the cost of a question.
- **Why a range:** the benchmark's verdict is not known for 83 of version 2's answers, because no public submission ever gave them.
- **A frozen test set of 120 questions said the same before the rest was run:** 54 without the layer, 87 with it.
- **Outside agents on the same 445 questions, by the benchmark's own score:** its GPT-5.4 baseline 32%; a public Luna agent 54%; a public agent on Haiku 4.5 75%. Without the layer ours is at 42% to 43%, so the gain is not measured against a weak baseline. With version 2 it is at 64% to 80%.
- **How we know the benchmark's verdict:** it publishes every scored submission. We folded 2,331 of them, about a million scored answers, into one table. Where a public submission gave the same answer as ours, its score is the benchmark's verdict on ours.

Record: [notebooks/03-dabstep-test-set.ipynb](notebooks/03-dabstep-test-set.ipynb).

### Answering questions: the 36 development questions, where the agent and the tools were worked out

By our own judge, which is a little lenient.

| Condition | Correct | Model calls a question | Cost a question |
|---|---|---|---|
| No layer | 13 of 36 | 6.8 | $0.0080 |
| Semantic layer, read | 26 of 36 | 5.8 | $0.0069 |
| Semantic layer, read and compiled | 26 of 36 | 5.7 | $0.0066 |
| Semantic layer, read, on Deep Agents | 26 of 36 | 6.4 | $0.0091 |

Record: [notebooks/01-dabstep-semantic-layer.ipynb](notebooks/01-dabstep-semantic-layer.ipynb).
That a semantic layer helps on this benchmark is published work. We repeated it to learn the setup.

### Analytics engineering: four hard build tasks that need the fee rule

Each task is one script in Harbor's container: monthly fees per merchant, a two-step card-scheme steering report, a fee dashboard drawn as a chart, and a coverage report of the fee rules. A hidden check reruns the script and compares its outputs.

| Condition | Built right, of 4 | Model calls a task | Cost a task |
|---|---|---|---|
| No layer | 1 | 13.2 | $0.020 |
| Semantic layer, read | **4** | **6.5** | **$0.007** |
| Semantic layer, read and compiled | **4** | 7.8 | $0.009 |

Without the layer the agent got fees wrong in every row of three tasks. These tasks and their checks are ours, and the checks use the fee definition the layer holds.

### Analytics engineering: seven simpler build tasks of our own, in a sandbox

| Condition | Built right | Shell commands a task | Cost a task |
|---|---|---|---|
| No layer | 7 of 7 | 6.0 | $0.0041 |
| Semantic layer, read | 7 of 7 | 3.9 | $0.0032 |
| Semantic layer, read and compiled | 7 of 7 | 3.6 | $0.0033 |

Record: [notebooks/02-dabstep-build-tasks.ipynb](notebooks/02-dabstep-build-tasks.ipynb).
Each task is one script: tables, a two-step pipeline, a chart drawn from its own table, a data-quality report.
These tasks are ours and too easy for this model, so they test the machinery, not the layer.

### Data engineering: ADE-bench under Harbor, and why a layer from code alone did not help

ADE-bench (dbt Labs) has 48 dbt tasks on six projects. Harbor builds each task's container and judges the result with the task's hidden dbt tests. We never read those.

| Condition | Passed, first attempt | Input tokens a task, median |
|---|---|---|
| No layer | 26 of 48 | 77k |
| A layer discovered by code at setup | 30 of 48 | 127k |

The difference is +8 points, interval −4 to +21: not significant, and one attempt varies a lot. What we found by reading the traces and the layers:

| Finding | Evidence |
|---|---|
| The bridge works | `semantic_describe` was called in 36 of 48 runs; every call succeeded |
| The layer held structure, not meaning | 0 descriptions, 0 metrics and 0 notes, against 54 described fields, 8 metrics and 8 notes in our DABstep layer |
| The failures are about meaning | All 13 tasks that fail in both conditions end with dbt building cleanly and the agent reporting success, with a wrong output: cumulative standings, one row per inventory item, a row for every day |
| Keys and joins found by code are right, but few | 14 of 15 declared keys found where they could be checked; 58 of 59 joins real; only 5 of 101 declared joins found, because dbt repeats key names through its layers |
| The projects declare meaning that code ignored | 148 of 148 columns described in intercom, 101 of 112 in asana |

So we built the agent stages of the loop (alpha A17, [DESIGN.md](DESIGN.md) section 21). For each project, before any task:

1. Code finds the structure and adds what the project declares.
2. Code lists what it could not decide.
3. Proposer agents with skill files add descriptions, notes, keys, joins and metrics, each with evidence.
4. A critic refutes parts with queries.
5. Code checks every part and writes one Ossie file.

![How agents build a project's layer before any task](presentation/figures/svg-src/build-pipeline.svg)

| Project | Datasets | Parts kept | Refuted | Cost |
|---|---|---|---|---|
| airbnb | 3 | 10 | 0 | $0.015 |
| analytics_engineering | 20 | 22 | 0 | $0.027 |
| asana | 11 | 25 | 0 | $0.022 |
| f1 | 45 | 43 | 0 | $0.034 |
| intercom | 13 | 13 | 2 | $0.028 |
| quickbooks | 42 | 66 | 1 | $0.075 |

Result, mean pass over valid attempts, paired by task against no layer (57%):

| Layer | Points against no layer, 95% interval |
|---|---|
| Found by code at setup | +5.7 (−3.6 to +15.3) |
| Documented by the project's own files | +4.3 (−4.9 to +13.9) |
| Built by agents | +2.3 (−6.6 to +12.0) |
| Learned from 15 tasks' traces, on the other 33 | +3.3 (−9.3 to +17.2) |

No layer helped measurably on ADE. On DABstep the layer carried a rule the questions needed. Here it held structure and documentation the agent could read in the project anyway, and the agents added little that was new. Giving the builder a Python sandbox tripled the joins and more than doubled the notes it found (`notebooks/trace-patterns/build_compare.py`). Whether that richer layer helps on ADE is the next test. On data-eng-bench, a baseline of 5 tasks without a layer passed 4 of the 4 that finished.

### Learning: the layer improves itself from three batches of answered questions

An improver agent read three batches of 30 answered questions. It saw which answers were wrong, never the expected ones, and added notes that had to pass every check. Each layer version was then scored on 323 other questions it never read ([EVAL.md](EVAL.md) section 5.1, [notebook 4](notebooks/04-dabstep-learning.ipynb)).

| Layer | Points over the starting layer, known verdicts | With our judge |
|---|---|---|
| The starting layer, run again (noise) | +0.9 to +2.2 | |
| After round 2 | +7.9 (+5.6 to +10.4) | +13.7 |
| After round 3, three runs | +6.5 (+4.1 to +9.0) | +12.2 |
| Our hand-made version 3 | +5.5 (+2.7 to +8.3) | +11.2 |

Learning from 90 questions reached what we reached by hand. The gain is larger on question types it never saw.

### Small models: with the layer they come within 7 points of gpt-6-luna

On DABstep's frozen test set of 120 questions, Qwen 4 35B goes from 43% to 77% right with the layer, and Inkling Mini from 45% to 82%; gpt-6-luna goes from 49% to 83%. Where the benchmark's verdict is known, the gains are +31 and +33 points, with intervals above zero. Without the layer, small models rebuild the fee logic, misread its wildcards and run out of budget. With it, they query the fee datasets and finish ([notebooks/trace-patterns/small_models_layer.py](notebooks/trace-patterns/small_models_layer.py)).

### Benchmarks we experiment on, and how each is set up

A benchmark is used only after its tasks pass a health check in our exact setup: the reference solution scores full marks through the benchmark's own grader. Rule 23 applies to every layer: Ossie, Apache's validator, and a conversion its target tool accepts.

| Benchmark | Workflow | Estate | Tasks | Health check | Arms run or planned | Semantic layer (rule 23) | Context layer | Status |
|---|---|---|---|---|---|---|---|---|
| DABstep | Answering | 5 tables, a manual | 450 | Benchmark's scorer; known verdicts | none, layer (read, compiled), learned; small models | Hand-made v3: Ossie and validator pass; conversion not yet run | The manual, by hand into the layer | **Helped**: 43% → 64–80%; small models +33 to +38; learning +7.9 |
| ADE-bench, Harbor's 39 | Building (dbt) | 6 dbt projects | 39 base (48 entries) | Harbor oracle | none, documented, Sol one-time; 4 attempts, side by side | Sol layers: all three steps pass (MetricFlow 6 of 6) | None yet | Four attempts: documented +3.1 [−4.7, +11.5], Sol +2.6 [−7.3, +12.0]; inside the noise |
| ADE-bench, the other 21 | Building (dbt) | + helixops_saas | 21 base (27 entries) | **Oracle 3 of 27**: adapter predates ADE's patch format | — | — | — | Blocked until the adapter is fixed |
| KramaBench, legal | Answering, analytics pipelines | **131 CSV tables** (FTC data book) | 30 (23 graded exactly) | **Oracle 30 of 30** | none, code layer, agent-built layer, side by side | Both lake layers: Ossie and validator pass; MetricFlow not yet (a **draft**) | Planned: OKF bundle linked to the Ossie layer | Fair run, two attempts: 82 / 82 / 80%; files opened 5 → 2 |
| KramaBench, other domains | Same | 5 to 113 files | 74 | Not yet run in full | — | — | — | Next |
| TACO, US open data | Answering | 96 to 2,516 tables per database | ~200–260 per database | **Failed by sampling**: 20% of sampled questions name Chinese places | Discovery timing only | Seattle code layer, 163 tables in 14.7 s | — | Not scored |
| BEAVER | Answering | 97 / 349 / 366 tables | 7,978 public | Not run (gated) | — | — | — | Candidate; access is our decision |
| data-eng-bench | Building at scale | 579 tables, 8,347 columns | 103 | Not run | — | Structure measured only | — | Backlog |

### Known issues on dbt tasks, and the fix for each

A semantic layer should help a dbt agent. On ADE-bench it has not yet, and these are the reasons we can show. Each fix is general: none is a rule about a particular task or a tighter prompt.

| # | Issue | Evidence | Fix | Status |
|---|---|---|---|---|
| 1 | We could not measure a gain of the size we expected | The same agent, run again with no change, moved 12 points. Arms ran at different times from different copies of the code. 33 tasks × 1 attempt detect only 18 points | Arms side by side from one frozen copy; 39 base tasks and 9 prompt variants (48 entries) × 4 attempts | Running (`runs/ade-v2`) |
| 2 | The layer adds no information the agent lacks | The documented layer restates the project's own files. Within a task, passing and failing runs do not differ in how the agent used it | Give the layer what the agent cannot get cheaply: model-written meaning (Sol), conventions from the project's SQL | Sol layer in the clean run; conventions *proposed* (A18) |
| 3 | The layer computes nothing for dbt work | Layers hold 0 to 4 metrics. The agent reads the layer about once a trial | dbt-native bridge: the layer as dbt semantic YAML, queried through MetricFlow. Prototype: a rolling total right (834) where a plain sum gives 886,234 | Prototype works; module being built |
| 4 | Failures are silent | Every failing trial ended with the agent saying it was done | A check against the layer before "done"; several attempts with one chosen by the checks (A19) | *Proposed*; gate: pass@4 against pass@1 from the clean run |
| 5 | Ambiguous tickets are settled by chance | In a development trace, one run excluded pit-stop laps and another subtracted pit time | Conventions mined from how existing models do it, as context-layer content | *Proposed* (A18) |
| 6 | Project layers missed the dbt models | 4 of 6 project layers describe source tables only | Build on the fully built estate; filter to each task's container | Done (Sol layers, 61 datasets each) |
| 7 | A task's setup can delete what the layer describes | Shipped projects hold models a task removes | `filter_to` at each task's setup; per-task builds | Done |
| 8 | Fields carry little meaning | 13% of fields described, 7% of measures with an aggregation hint, even from Sol | A builder pass for fields and aggregation | *Proposed* |
| 9 | Our layers do not fit MetricFlow's rules | Composite keys, entities named after columns, no time dimension | The builder writes one entity name per concept, single keys or a primary entity, and a time dimension | With the bridge |

### What the traces taught us

- **The agent does not reach for the compiler by itself.** It called it 4 times in the first 36 runs where it was on offer, and never in the 43 since. Whether the layer's compiler is used is a job for the harness, not a choice to leave to the model.
- **Deep Agents changed the cost and nothing else here.** Same score, a third more tokens, and its planning, file and subagent tools were never called.
- **Four faults in our own harness were found by reading traces,** and one of them had made Deep Agents look worse than the plain loop. A difference between two settings is not read until the traces of both have been looked at ([DESIGN.md](DESIGN.md) section 20.7).

## Modules: what the experiments left us

Each part below is a module that runs on its own, from our stack (LangChain, LangGraph, DuckDB, Harbor,
the Apache Ossie format). The last column says what the experiments showed about it, including when that was nothing.

| Module | Where | What it does | Run it | What the experiments showed |
|---|---|---|---|---|
| The layer, in Ossie | `src/brainharness/brain/semantic.py`, `brains/` | Loads a semantic model, checks it against the data, prints an outline with notes for an agent | `bh semantic check <file>` | On DABstep the checked layer took gpt-6-luna from 43% to 64–80% |
| Compiler | `src/brainharness/brain/compile.py` | Turns metric and field names into SQL, with no connection | used by the bridge | Rarely called by agents unprompted (A11) |
| Semantic bridge | `src/brainharness/harness/bridge/` | describe and query tools over the layer; a meter of which tables each query read | `bh inquire --layer read` | Fewer exploratory queries on DABstep; small models within 7 points of gpt-6-luna |
| Builder | `src/brainharness/harness/discover/builder.py`, `skills/`, `sandbox.py` | Structure by code, declared meaning from the project's files, proposer agents with skills and a Python sandbox, a critic that refutes with a query, assembly through the checks | `bh ade-build --built --programs` | Layers pass Ossie's validator; quality 0.56 to 0.68 on our checklist; no measurable gain on ADE-bench yet |
| Filter to an estate | `filter_to` in `builder.py` | Cuts a one-time layer down to the tables one environment holds | `--ak layer=org` | Removes layer parts that would describe a model a task deleted |
| Quality checklist and validator | `src/brainharness/brain/quality.py`, `external/ossie/validation/` | What share of each part carries what Ossie offers; Ossie's own validator | `uv run python notebooks/trace-patterns/ossie_quality.py` | Field descriptions and aggregation hints stay the weakest items |
| Learning loop | `src/brainharness/harness/learn/` | Improves a layer from development traces only, one checked edit at a time | `bh ade-learn --job NAME` | +7.9 points on DABstep's held-out questions; no gain on ADE-bench |
| Harbor agents | `src/brainharness/harness/harbor_agent.py` | Our agents and builder inside Harbor's containers, under each condition | `harbor run ... -a brainharness.harness.harbor_agent:BrainEngineer` | Same setup as the benchmark's own runs |
| Records, money and layers | `budget.py`, `layers.py`, `bh harbor-collect`, `bh results` | Every trial's record, its cost against the caps, and the layer version it used | `bh layers`, `bh results NAME` | Lets two settings be compared only when one thing differs |
| Results page | `results/make_results.py` | Every experiment's result on one page, read from `runs/` | `uv run python results/make_results.py` | |
| Lake discovery | `src/brainharness/harness/discover/lake.py`, `bh lake-build` | A folder of files as a layer: header rows found, numbers parsed, a reading recipe per file; agents add meaning with `--agents` | `bh lake-build data/kramabench/legal brains/kramabench/legal --agents` | 131 files in under a second by code; agents found pitfalls code cannot (source-note rows) |
| dbt bridge | `src/brainharness/harness/bridge/dbt_yaml.py`, `bh dbt-emit` | An Ossie layer as dbt semantic models and metrics for MetricFlow | `bh dbt-emit LAYER PROJECT OUT` | All six Sol layers parse; MetricFlow accepts them |
| The gate (rule 23) | `src/brainharness/harness/layer_check.py`, `bh layer-check` | Loads, Apache's validator, converts; a pass or a draft | `bh layer-check LAYER --project P` or `--lake DIR` | One of four layers checked passes all three steps |
| Experiments | `experiments/` | Launchers that run arms side by side from one frozen copy, and their index | `experiments/README.md` | The clean protocol removed a 12-point swing from timing |

## Getting started

```bash
uv sync                 # creates .venv and installs everything
cp .env.example .env    # then add your keys to .env yourself
uv run bh doctor        # what is ready and what is missing
uv run pytest           # 80 tests; no network, no model calls
```

The brain and the semantic layer, with no model:

```bash
uv run bh mini-shop     # builds the synthetic database in workbench/out/
uv run bh recover       # mechanical Discover baseline on the mini-shop, scored; writes runs/
uv run bh dabstep       # builds the DABstep database from data/dabstep/context/
uv run bh semantic show  brains/dabstep/semantic_model.yaml   # the outline an agent reads first
uv run bh semantic check brains/dabstep/semantic_model.yaml   # every part tested against the data
```

Runs with a model. Each costs money, with a cap on every task and on every model across all runs:

```bash
uv run bh model-check                         # one tiny call, to confirm a key and a model name
uv run bh inquire --layer read --label NAME   # DABstep development questions; --layer none, read or compiled
uv run bh inquire --layer read --split test --label NAME   # the frozen test set of 120 questions
uv run bh inquire --layer read --graph deep --label NAME   # the same agent on Deep Agents
uv run bh discover                            # the Discover agent on the mini-shop
```

Reading runs, with no model:

```bash
uv run bh results NAME  # the settings recorded under runs/NAME, side by side
uv run bh rejudge NAME  # judge recorded runs again from their traces
uv run bh official NAME [NAME ...]   # our verdicts beside the benchmark's own, from its public scored submissions
uv run bh trace PATH    # summary of one trace.jsonl and what the rules found in it
```

Under Harbor, which is installed as a tool and is not a dependency (`uv tool install harbor`):

```bash
harbor datasets download dabstep -o external/harbor      # Harbor's own 450 DABstep tasks
uv run --with harbor harbor run -p external/harbor/dabstep -i dabstep-5 \
    -a brainharness.harness.harbor_agent:BrainInquire -m gpt-6-luna --ak layer=read -o runs/NAME/harbor

uv run bh build-tasks                                    # our seven build tasks, as Harbor tasks
uv run --with harbor harbor run -p workbench/out/dabstep-build \
    -a brainharness.harness.harbor_agent:BrainEngineer -m gpt-6-luna --ak layer=read -o runs/NAME/harbor
uv run bh harbor-collect NAME                            # Harbor's verdicts joined with our records
```

If a conda environment is active, uv warns that it is ignoring it. That is harmless.

## Steps

We build one small step at a time.

| Step | What | State |
|---|---|---|
| 1 | Scaffold, virtual environment, key template, the brain's core (statement schema, store, checks), a DuckDB connector, the synthetic mini-shop, a readiness check, tests | **Done** |
| 2 | Evaluation primitives, the adapter interface with the mini-shop adapter and its probe, traces with a summary and rules that read them, one runner, and a mechanical Discover baseline with no model. On the mini-shop it recovers 6 of 10 known truths | **Done** |
| 3 | Keys in `.env`, a model name for each role, `bh model-check` passes | **Done** for OpenAI (`gpt-6-luna`). The OpenRouter key is still empty |
| 4 | The lean agent kit ([DESIGN.md](DESIGN.md) section 18): a prompt file, one way to act, the meter, limits, and trace middleware, on the plain loop or on Deep Agents | **Done** |
| 5a | Scale 1: the DABstep database, and a first semantic layer in the Apache Ossie format, with every part checked against the data ([brains/dabstep/](brains/dabstep/README.md)) | **Done** |
| 5b | The semantic bridge: a compiler from metric and dimension names to SQL, the tools `semantic_describe`, `semantic_query` and `semantic_compile`, and a trace of which parts of the layer each run used | **Done** |
| 5c | Questions: DABstep's tasks with the benchmark's own scorer, an Inquire agent, and runs with and without the layer on development, on a frozen test set of 120, and then on every remaining question. Our answers judged by the benchmark's own verdicts where a public submission gave the same answer | **Done**, one attempt each |
| 5d | Harbor: our agents run inside its containers on its own DABstep tasks. Its verifier and our judge agree on 93 of 96 answers | **Done** |
| 5e | Building: seven tasks of our own on the DABstep data, a chart and a data-quality report among them, with a hidden deterministic check, and an Engineer agent that works through a shell in the container ([workbench/README.md](workbench/README.md)) | **Done**, as a test of the machinery |
| 6 | Make the measurement firm: an official score from the benchmark's leaderboard, three attempts for each setting, the layer without its prose notes, and small open models on the whole benchmark | Qwen done on development. The rest needs our go, and OpenRouter credit |
| 7 | Harness engineering: the harness, not the model, decides when the compiler is used. A line in the prompt first, then a guard | *Proposed* |
| 8 | A layer built by the Discover agent, against the hand-written one. Before it, the Discover agent on the mini-shop with a real model, against the mechanical baseline's 6 of 10 | Not started |
| 9 | Scale 2: ADE-bench or Spider 2.0-DBT through Harbor, with the Engineer agent | Benchmark to choose |
| 10 | The larger estate, data-eng-bench: its database is downloaded and counted (579 source tables, 8,347 columns). Next: the inventory, lineage and candidate stages as tested code, then one domain through the closed loop ([DESIGN.md](DESIGN.md) section 21) | Counted. *Proposed* design, not built |

## Read in this order

| File | What it holds |
|---|---|
| [BRAIN.md](BRAIN.md) | The brain: our working view, its five levels and six layers, its interface, how it updates and improves itself, how others build theirs, and the claims we have to validate |
| [BANK.md](BANK.md) | The environment bank and task bank: what each benchmark offers, what success looks like, which connectors it needs, and how far we trust it |
| [ALPHA.md](ALPHA.md) | What we add that is new, each idea with its closest existing work and a test that can fail |
| [FRAMING.md](FRAMING.md) | The problem in general form, what discovery and engineering mean, how to represent a brain. Section 11 decodes the whole idea |
| [STORY.md](STORY.md) | The story on one page: the threads we show, what we measure, the models, and what we do not claim |
| [DESIGN.md](DESIGN.md) | The harness: stack, modules, how the harness uses the brain, the three operations, the lean kit, the standards we keep to. Section 20: the three scaled experiments, the semantic bridge, the first runs and what their traces showed. Section 21: the larger estate and the closed loop that builds the layer |
| [EVAL.md](EVAL.md) | What we evaluate, the splits, the rules, and the development measurements so far. Not frozen |
| [notebooks/](notebooks/) | One notebook per experiment. Each reads `runs/` and calls no model |
| [brains/dabstep/README.md](brains/dabstep/README.md) | The first semantic layer: how it was made, how to check it, what the format holds and what it does not |
| [workbench/README.md](workbench/README.md) | Our own environments and tasks, kept apart from benchmarks: the mini-shop, and the build tasks on the DABstep data |
| [REFERENCES.md](REFERENCES.md) | A guide to the benchmarks, the open-source projects already in this space, and the papers, each with how far we have read it |
| [DATA_CARD.md](DATA_CARD.md) | Data cards: DABstep, in use; and data-eng-bench, not downloaded |
| [DECISIONS.md](DECISIONS.md) | What we decided, what is proposed, what is open. Newest first |

## The two original ideas

| # | Idea | Draft |
|---|------|-------|
| 1 | Semantic layer for agentic analytics and data engineering | [1-semantic-layer/PROBLEM.md](1-semantic-layer/PROBLEM.md) |
| 2 | Semantic discovery | [2-semantic-discovery/PROBLEM.md](2-semantic-discovery/PROBLEM.md) |

They are now two parts of one system. Idea 2 fills the brain. Idea 1 is the brain and its use.

## Other files

- `src/brainharness/`: the code. `brain/` is the brain and holds no connection. `harness/` is the harness: connectors, adapters, the agent kit, the semantic bridge, the three agents, traces and runners. `workbench/` makes our own environments and tasks.
- `brains/`: one folder per environment for what we know about it.
- `tests/`: tests that need no network and no model. `tests/test_harbor.py` runs only when Harbor is present.
- `figures/`: `make_figures.py` and the SVG files it generates. Edit the script, not the SVGs.
- `presentation/`: where we work on the talk. Its slides still wait for a result from step 6.
- `AGENTS.md`, `CLAUDE.md`, `.claude/`: instructions, settings, and the deck skill for coding agents.
- `tasks/data-eng-bench.csv`: the 103 tasks of the largest benchmark with category, difficulty and the development subset.
- `tasks/dabstep-splits.json`: the ids of DABstep's test set, drawn once with a seed. It is frozen.
- `.env.example`: names of the keys the project needs. `.env` is never committed.
- Ignored by git: `runs/` (records and traces of every run), `data/` (benchmark data and task files), `external/` (benchmark checkouts) and `workbench/out/` (generated files).
- Published: `runs/` up to 2026-12-09, as the public dataset [prabakaranchandran/brain-harness-traces](https://huggingface.co/datasets/prabakaranchandran/brain-harness-traces). Grader output and DABstep's test and held-out answers and traces are left out (`experiments/export_traces.py`).
- `PLAN.md`: a plan written 2026-11-13 for a talk on 2026-12-07. Superseded. `POSTMORTEM.md`: unfilled template.

## Decisions

Decided so far:

- We build our own setup. LangGraph, LangChain and Deep Agents for agents. Deep Agents is one setting of the kit's graph, compared against the plain loop.
- Apache Ossie for the semantic layer. Harbor for tasks, sandboxes and judges; its runner for benchmark tasks, our own runner for fast development runs.
- Three operations. Every agent is built from one lean kit, and its traces are kept and studied.
- Three scaled experiments on one stack: DABstep, then a dbt benchmark, then data-eng-bench.
- Analytics engineering includes charts, data-quality checks and multi-step scripts. At scale 1 the mark to reach is MotherDuck's published work on DABstep.
- On the larger estate a closed loop of agents builds and upgrades the layer, in the Ossie format, in a structured way and not by brute force.
- Every paid run is capped: $9 for `gpt-6-luna` since the whole benchmark was run, $5 for the OpenRouter models.
- The order of work: this evaluation first, matched with outside numbers; then a bigger public benchmark with a closed-loop multi-agent system that builds and updates the layer; then our own architectures.

Open:

1. Whether to submit our answers to the benchmark's leaderboard for an official score. It publishes them under our account.
1a. What to run next with a model: repeats, the layer without its notes, or the small open models on the whole benchmark.
2. How DABstep is scored ([EVAL.md](EVAL.md) section 2): by the benchmark's own verdict where a public submission gave the same answer, and by inferred answers for the rest. *Proposed*, and in use.
3. The benchmark for scale 2: ADE-bench or Spider 2.0-DBT. Harbor ships an adapter for each. Or go straight to the larger estate.
3a. The closed loop that builds the layer ([DESIGN.md](DESIGN.md) section 21): *proposed*, with a test it can fail.
4. Whether a semantic model in `brains/` changes only through a logged decision (*proposed* as rule 21 in `AGENTS.md`).
5. Who the first version serves, the first question to pin, and the primary measure for the first proof.
6. Models for the three roles, and the reference agent.
7. The domain after the proofs: enterprise, manufacturing and supply chain, or NYC civic data.
8. One `sql` tool for Discover, or one tool per kind of evidence.
9. Whether the harness is split into a runtime with no model and the agents ([FRAMING.md](FRAMING.md) section 11.5).
10. The environment for actions and policies, and the environment for the inquiry proof.
11. The project's name. The repository is `project-bagel` for now.

The workspace framework is `../_commons/FRAMEWORK.md`. Nothing gets built until the eight
objects pass Phase 1.
