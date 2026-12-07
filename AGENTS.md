# Brain harness: ontology, semantic layer and discovery for agents

A generic, open-source harness built around a "brain": an interoperable semantic model of
an organization. It has three operations: Discover fills the brain, Engineer uses it for
known work, Inquire uses it for open questions.

State: steps 1, 2 and 4 of the build exist (the brain's core, one connector, a synthetic
environment, evaluation primitives, one adapter, traces, a mechanical Discover baseline, the
floor of the agent kit with a Discover agent on it, tests). The agent has run with a
scripted model only. No real model has been called and no benchmark has been run.
`README.md` lists the steps.

## Commands
```bash
uv sync            # environment
uv run pytest      # tests: no network, no model calls
uv run bh doctor   # what is ready and what is missing
uv run bh recover  # mechanical Discover baseline on the synthetic mini-shop; writes runs/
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
11. **Our own setup, few outside tools.** Agents are built with LangGraph and LangChain and
    nothing else. Do not add a framework, a database or a hosted service without a logged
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

## Layout
```
README.md  BRAIN.md  DESIGN.md  BANK.md  ALPHA.md  EVAL.md  FRAMING.md  REFERENCES.md
DATA_CARD.md  DECISIONS.md
PLAN.md  POSTMORTEM.md
1-semantic-layer/PROBLEM.md       idea 1: the layer and its use
2-semantic-discovery/PROBLEM.md   idea 2: discovery, with the map of its kinds
figures/                          make_figures.py and the generated SVG files
src/brainharness/brain/           the brain: schema, store, checks
src/brainharness/harness/         the harness: connect/, adapters/, eval/, kit/ (the floor every
                                  agent has), discover/ (mechanical baseline, agent, prompt.md),
                                  trace.py, diagnose.py, runner.py
src/brainharness/workbench/       code that builds synthetic environments
workbench/                        synthetic environments; generated files go to workbench/out/
tests/                            tests
tasks/                            task lists
.claude/settings.json             project settings for Claude Code
.env.example                      names of the keys the project needs
```

Planned and not yet present: `envs/`, `brains/`, `agents/`, `experiments/`, `notebooks/`, and
the ignored folders `runs/` and `external/`.
