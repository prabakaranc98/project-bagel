# Brain harness: ontology, semantic layer and discovery for agents

We are building one generic, open-source project with two components.

- **The brain** is an interoperable semantic model of an organization: what things mean, how
  they connect, what limits them and how they change. It is one portable folder.
- **The harness** uses the brain to do work. It has three operations. **Discover** fills the
  brain from evidence. **Engineer** uses it for known work. **Inquire** uses it for open
  questions. Each is proven on a benchmark.

We build our own setup. The only outside libraries for agents are LangGraph and LangChain.

Step 1 of the build is done: the project scaffold, the brain's core and a synthetic test
environment. No agent exists yet and no benchmark has been run. The folder name still says
NYC Open Data, which was the first data substrate we considered.

![A loop from the organization through discovery to the brain, which serves engineering and inquiry](figures/fig2-generic-loop.svg)

## Getting started

```bash
uv sync                 # creates .venv and installs everything
cp .env.example .env    # then add your keys to .env yourself
uv run bh doctor        # what is ready and what is missing
uv run pytest           # 41 tests; no network, no model calls
uv run bh mini-shop     # builds the synthetic database in workbench/out/
uv run bh recover       # mechanical Discover baseline on the mini-shop, scored; writes runs/
uv run bh trace PATH    # summary of one trace.jsonl and what the rules found in it
uv run bh discover      # the Discover agent on the mini-shop with a real model; needs a key, costs money
uv run bh model-check   # one tiny model call, once a key and MODEL_REASON are set
```

If a conda environment is active, uv warns that it is ignoring it. That is harmless.

## Steps

We build one small step at a time.

| Step | What | State |
|---|---|---|
| 1 | Scaffold, virtual environment, key template, the brain's core (statement schema, store, checks), a DuckDB connector, the synthetic mini-shop, a readiness check, tests | **Done** |
| 2 | Evaluation primitives, the adapter interface with the mini-shop adapter and its probe, traces with a summary and five rules that read them, one runner, and a mechanical Discover baseline with no model. On the mini-shop it recovers 6 of 10 known truths | **Done** |
| 3 | Keys in `.env`, a model name for each of the three roles, `bh model-check` passes | Needs our keys |
| 4 | The lean agent kit, floor only ([DESIGN.md](DESIGN.md) section 18): a prompt file, the `sql` and `propose` tools, the meter, limits, and trace middleware. Tested with a scripted model. No real model has been called | **Done** |
| 5 | The Discover agent on the mini-shop with a real model (`bh discover`), against the mechanical baseline's 6 of 10 | Next. Needs step 3 |
| 6 | Free disk space, install Git LFS, fetch data-eng-bench, run one task (proof P0) | Needs disk space |
| 7 | Engineer as a graph; proof P1 | |

## Read in this order

| File | What it holds |
|---|---|
| [BRAIN.md](BRAIN.md) | The brain: our working view, its five levels and six layers, its interface, how it updates and improves itself, how others build theirs, and the claims we have to validate |
| [BANK.md](BANK.md) | The environment bank and task bank: what each benchmark offers, what success looks like, which connectors it needs, and how far we trust it |
| [ALPHA.md](ALPHA.md) | What we add that is new, each idea with its closest existing work and a test that can fail |
| [FRAMING.md](FRAMING.md) | The problem in general form, what discovery and engineering mean, how to represent a brain |
| [DESIGN.md](DESIGN.md) | The harness: stack, modules, connectors, how the harness uses the brain, the three operations as graphs, the probe, proofs of concept, how traces are used to improve it, and the lean kit every agent is built from |
| [REFERENCES.md](REFERENCES.md) | A guide to the benchmarks, the open-source projects already in this space, and the papers, each with how far we have read it |
| [EVAL.md](EVAL.md) | What we evaluate, the splits, the rules, the four proofs of concept, and the primitives and adapters in code. Not frozen |
| [DATA_CARD.md](DATA_CARD.md) | First card for the proposed first environment. Not downloaded |
| [DECISIONS.md](DECISIONS.md) | What we decided, what is proposed, what is open |

## The two original ideas

| # | Idea | Draft |
|---|------|-------|
| 1 | Semantic layer for agentic analytics and data engineering | [1-semantic-layer/PROBLEM.md](1-semantic-layer/PROBLEM.md) |
| 2 | Semantic discovery | [2-semantic-discovery/PROBLEM.md](2-semantic-discovery/PROBLEM.md) |

They are now two parts of one system. Idea 2 fills the brain. Idea 1 is the brain and its use.

## Other files

- `figures/`: `make_figures.py` and the SVG files it generates. Edit the script, not the SVGs.
- `AGENTS.md`, `CLAUDE.md`, `.claude/settings.json`: instructions and settings for coding agents.
- `src/brainharness/`: the code. `brain/` is the brain, `harness/` is the harness, `workbench/` makes synthetic environments.
- `workbench/`: our own synthetic environments, kept apart from benchmarks. See its README.
- `tests/`: tests that need no network and no model.
- `tasks/data-eng-bench.csv`: the 103 tasks of the first benchmark with category, difficulty and the development subset.
- `.env.example`: names of the keys the project needs. `.env` is never committed.
- `PLAN.md`: a plan written 2026-11-13 for a talk on 2026-12-07. It covers idea 1 only and its status is not confirmed.
- `POSTMORTEM.md`: unfilled template.

## Open decisions

1. Who the first version serves, and the moment they would use it.
2. The first question to pin.
3. Primary measure for the first proof: tasks resolved, or cost.
4. Models for the three roles, and the reference agent.
5. Harbor's runner, or only its formats with our own Docker driver.
6. The environment for the inquiry proof.
7. The domain after the proofs: enterprise, manufacturing and supply chain, or NYC civic data.
8. The 2026-12-07 event in `PLAN.md`: still on?
9. Whether to depend on the `deepagents` package or keep to `create_agent` and LangChain's own middleware.
10. One `sql` tool for Discover, or one tool per kind of evidence.
11. The two model tiers for testing which parts of the agent kit are needed.

Decided so far: we build our own setup; LangGraph and LangChain only for agents; three
operations; every agent is built from one lean kit and its traces are kept and studied;
the first environment is data-eng-bench unless the first proof says otherwise.

The workspace framework is `../_commons/FRAMEWORK.md`. Nothing gets built until the eight
objects pass Phase 1.
