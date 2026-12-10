# Brain harness: ontology, semantic layer and discovery for agents

A generic, open-source harness built around a "brain": an interoperable semantic model of
an organization. It has three operations: Discover fills the brain, Engineer uses it for
known work, Inquire uses it for open questions.

State: steps 1 to 5 of the build exist (the brain's core, one connector, a synthetic
environment, evaluation primitives, adapters, traces, a mechanical Discover baseline, the
floor of the agent kit with a Discover agent on it, a first semantic layer for DABstep in
the Apache Ossie format, the semantic bridge through which an agent uses it, an Inquire
agent on the kit floor or on Deep Agents, DABstep's tasks with the benchmark's own scorer,
seven build tasks of our own on the same data, an Engineer agent with a shell in a
container, our agents as Harbor agents, tests). One real model has been called, `gpt-6-luna`, on
the whole of DABstep, with and without the layer, and on our seven build tasks. A second
model has run the development questions. No official benchmark score is claimed. `README.md` lists the steps.

## Commands
```bash
uv sync            # environment
uv run pytest      # tests: no network, no model calls
uv run bh doctor   # what is ready and what is missing
uv run bh recover  # mechanical Discover baseline on the synthetic mini-shop; writes runs/
uv run bh semantic check brains/dabstep/semantic_model.yaml   # a semantic model against the data
uv run bh inquire --layer read --label NAME    # DABstep development questions with a model; costs money
uv run bh inquire --layer read --split test --label NAME   # the frozen test set; read as totals only
uv run bh results NAME                         # the settings recorded under runs/NAME, side by side
uv run bh rejudge NAME                         # judge recorded runs again from their traces; no model
uv run bh official NAME [NAME ...]             # our verdicts beside the benchmark's own
uv run bh build-tasks                          # our build tasks on the DABstep data, as Harbor tasks
uv run bh harbor-collect NAME                  # Harbor's verdicts joined with our records, under runs/NAME
uv run --with harbor pytest tests/test_harbor.py              # the Harbor agent's tests; Harbor is not a dependency
uv run bh layers                               # every layer version runs used, and whether its file can be found
uv run python results/make_results.py          # every experiment's result on one page, results/index.html; no model
uv run bh ade-build                            # agents build each ADE project's layer before any task; costs money
uv run bh ade-learn --job built-a1             # improve those layers from learning tasks' traces; costs money
uv run bh dbt-emit LAYER PROJECT OUT            # an Ossie layer as dbt semantic models and metrics (MetricFlow); no model
uv run bh layer-check LAYER [--project DBT_PROJECT | --lake DATA_DIR] [--json OUT]   # rule 23: loads, validates, converts; dbt and MetricFlow run in a throwaway uv environment; no model
uv run bh lake-build DATA_DIR OUT [--agents]           # a data lake's layer: code discovery, then MADS agents with --agents (costs money)
experiments/ade-clean.sh 1 4                   # E5: ADE-bench arms side by side from one frozen copy (Docker; costs money)
experiments/krama-realistic.sh 1 2             # E9: KramaBench legal, 131 files, realistic harness (Docker; costs money)
uv run python experiments/export_traces.py OUT [--check]   # runs/ as the public traces dataset: scrubbed, no grader output, DABstep test as totals; no model
```

## Read first, in this order
1. `README.md`: index and open decisions.
2. `BRAIN.md`: the brain. `DESIGN.md`: the harness and the proofs of concept.
3. `BANK.md`: environments and tasks. `ALPHA.md`: what we add. `FRAMING.md`: the problem.
4. `REFERENCES.md`: benchmarks, existing open-source projects and papers, with read status.
5. `EVAL.md`: how results are judged. `DATA_CARD.md`: the data.
6. `DECISIONS.md`: what was decided, what is proposed, what is open.

The workspace framework is `../_commons/FRAMEWORK.md`. No building until the eight objects
pass Phase 1.

## Rules
1. **Web research uses the built-in web search and web fetch only.** Do not use Firecrawl in
   any form: its tools, its skills or its data providers. (Set 2026-12-06.)
2. **Write records in our own voice.** Say "we" and "our". Do not write "the user" or name
   the assistant. Mark anything undecided as *proposed*.
3. **People decide.** Problem choice, experimental judgment, interpretation and technical
   decisions are made by the people running the project. Log proposals in `DECISIONS.md`.
4. **Every source carries its read status:** read, read in part, abstract only, listing only,
   or from memory. Never present a from-memory citation as checked.
5. **Evaluation isolation.** Anything that builds or improves the brain must never read a
   benchmark task's `solution/` or `tests/` folder, and must never read held-out results.
6. **Catalogs.** Register a dataset in `../_commons/catalog/datasets.md` before using it.
   Add a benchmark to `../_commons/catalog/benchmarks.md` when you consult it.
7. **Figures are generated.** Edit `figures/make_figures.py` and run it. Do not edit the SVG
   files by hand. The palette is a white background, charcoal text, off-white panels and
   greens (dark green, fern, olive, moss). Keep figures plain and clearly labeled.
8. **Secrets.** API keys live in `.env`, which is never committed. `.env.example` lists the
   names.
9. **Git.** This folder is its own repository. Never run git in the parent folder. Commit only
   when asked.
10. **Notebook-first.** Each experiment is one notebook under `notebooks/` that reads `runs/`.
    One question, one baseline, one controlled change, one evaluation, one result.
11. **Our own setup, few outside tools.** Agents are built with LangGraph, LangChain and Deep
    Agents (added 2026-12-08). The semantic layer is in the Apache Ossie format. Do not add a framework, a database or a hosted service without a logged
    decision. Other people's context layers are things to compare against, not to depend on.
12. **Benchmarks are the proof.** A claim that has not been shown on a benchmark is written as
    a claim to validate, not as a result.
13. **Two components.** The brain holds no connection to an organization and takes no action.
    The harness does both. Keep code on the right side of that line.
14. **New ideas go in `ALPHA.md` first,** with the closest existing work and a test that can
    fail, before any code is written for them.
15. **Synthetic work stays in the workbench.** Nothing from a benchmark's solutions or tests
    is copied there, and a result on synthetic data is never mixed into a benchmark number.
16. **One small step at a time.** Finish and test a step before starting the next. Do not
    scaffold folders or modules that have no code yet.
17. **Lean agents.** Every agent is built from one lean kit with LangChain and LangGraph, and
    its traces are kept and studied (decided 2026-12-06). What is in the kit is *proposed* in
    `DESIGN.md` section 18: a floor (a short prompt, one way to act, a meter, limits, a
    trace) and additions (planning tool, file tools, memory file, skills, subagent,
    compaction) that come in only after a trace shows the failure they fix.
18. **One change at a time.** Two settings are compared only when `changed(a, b)` lists one
    difference. Anything that proposes a change reads development traces only and never
    grades its own change.
19. **Decks.** Every deck follows the `talk-deck` skill: the house style from Project
    Airavatha, a storyboard row before a slide, only sources we have read on a slide, lint
    and a look at the rendered pages before sharing.
20. **Money.** Every paid run has a cap on each task and a cap on each model across all
    runs, counted from the records under `runs/`. The caps are $55 for `gpt-6-luna` (raised
    from $5 to $9 to run the whole benchmark, to $12 to measure the fixes, to $35 for three benchmarks and the learning loop, all 2026-12-08, to $40 on 2026-12-09 for the agent-built layer on ADE-bench, to $45 the same day for self-discovery on ADE-bench, and to $55 the same day for the clean ADE protocol, four attempts on all 48 tasks) and $12 for the OpenRouter models together (raised from $5 on 2026-12-08, for the small models on the test set and on ADE-bench). GPT-6.2 Sol, which builds the one-time ADE layers, has its own cap of $8 (2026-12-09), counted across its OpenAI and OpenRouter names; the builder's model is the `MODEL_BUILD` role. A model with no known price is
    not run. Raising a cap is our decision, logged in `DECISIONS.md`.
21. **A semantic model in `brains/` is part of an experiment** (*proposed*). It changes
    only through a logged decision, from development traces, and is judged on questions
    it did not see.
22. **Test questions are read as totals** (*proposed*). DABstep's test set is frozen in
    `tasks/dabstep-splits.json` (drawn 2026-12-08). Nothing that changes a semantic model
    or a prompt reads a trace of a test question, or a `verifier/` folder written by Harbor.
    The same holds for the 293 questions run after it. Development traces stay open.
23. **A semantic layer is an Apache Ossie file that converts** (decided 2026-12-09). Whenever we
    say "the layer", it is an Ossie file that loads with Ossie's library, passes Apache's
    validator, and converts to at least one other format whose own tool accepts it: MetricFlow
    (through `bh dbt-emit`, then `dbt parse` and `mf validate-configs`) or Apache's reference
    converters. Anything that fails a step is called what it is, a draft, never a semantic layer.
    No result is claimed for a layer whose conformance has not been run.

## Layout
```
README.md  BRAIN.md  DESIGN.md  BANK.md  ALPHA.md  EVAL.md  FRAMING.md  REFERENCES.md
DATA_CARD.md  DECISIONS.md
PLAN.md  POSTMORTEM.md
1-semantic-layer/PROBLEM.md       idea 1: the layer and its use
2-semantic-discovery/PROBLEM.md   idea 2: discovery, with the map of its kinds
figures/                          make_figures.py and the generated SVG files
src/brainharness/brain/           the brain: schema, store, checks, semantic (Apache Ossie models),
                                  compile (names to SQL; no connection)
brains/                           one folder per environment; brains/dabstep/ holds its semantic model
src/brainharness/harness/         the harness: connect/, adapters/ (mini-shop, DABstep and its
                                  scorer), eval/, kit/ (the floor every agent has, on the plain
                                  loop or on Deep Agents), bridge/ (the semantic bridge: tools, usage),
                                  discover/, inquire/ and engineer/ (each an agent and its
                                  prompt.md), harbor_agent.py (our agents under Harbor),
                                  budget.py, trace.py, diagnose.py, runner.py
notebooks/                        one notebook per experiment; each reads runs/ and calls no model
results/                          make_results.py and the page it writes, index.html: every result, read from runs/
src/brainharness/workbench/       code that builds synthetic environments, and our own build
                                  tasks on the DABstep data with their check
workbench/                        synthetic environments; generated files go to workbench/out/
presentation/                     the talk: abstract, storyboard, the Marp deck, references, scout notes
field-study/                      the field study (2026-12-10): five notes with sources, and MAP.md
.claude/skills/talk-deck/         the house deck system: design rules, theme, scripts
.claude/agents/                   literature-scout, citation-verifier, deck-reviewer
.claude/workflows/deck-review.js  the slide-by-slide review
tests/                            tests
tasks/                            task lists
.claude/settings.json             project settings for Claude Code
.env.example                      names of the keys the project needs
```

Ignored by git: `runs/` (records and traces), `data/` (benchmark data and task files) and
`external/` (benchmark checkouts, such as Harbor's DABstep tasks). `experiments/` holds the
launchers for each experiment and an index (`experiments/README.md`). Planned and not yet
present: `envs/`, `agents/`.
