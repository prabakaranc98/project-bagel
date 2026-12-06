# Brain harness: ontology, semantic layer and discovery for agents

We are designing a generic, open-source harness with two halves. One half **develops a
brain**: a tested model of an organization's data that combines an ontology with a semantic
layer. The other half **uses a brain**: it hands the brain to agents doing engineering and
discovery tasks, and measures what it changes.

Phase 0 (Scout). Nothing is built yet. The folder name still says NYC Open Data, which was
the first data substrate we considered.

![A loop from the organization through discovery to the brain, which serves engineering and inquiry](figures/fig2-generic-loop.svg)

## Read in this order

| File | What it holds |
|---|---|
| [FRAMING.md](FRAMING.md) | The problem in general form, what discovery and engineering mean, how to represent a brain. Seven figures |
| [DESIGN.md](DESIGN.md) | The harness: use cases, objects, data layers, components, run time, setup, cost, build order |
| [REFERENCES.md](REFERENCES.md) | A guide to the benchmarks, the open-source projects already in this space, and the papers, each with how far we have read it |
| [EVAL.md](EVAL.md) | Draft evaluation spec. Not frozen |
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
- `.env.example`: names of the keys the project needs. `.env` is never committed.
- `PLAN.md`: a plan written 2026-11-13 for a talk on 2026-12-07. It covers idea 1 only and its status is not confirmed.
- `POSTMORTEM.md`: unfilled template.

## Open decisions

1. Who the first version serves, and the moment they would use it.
2. The first question to pin.
3. Build our own brain builder first, or test existing open-source ones first.
4. Primary measure: pass rate or cost.
5. The first environment: data-eng-bench is proposed.
6. The domain after that: enterprise, manufacturing and supply chain, or NYC civic data.
7. Data science and open discovery: later stages here, or separate projects.
8. The 2026-12-07 event in `PLAN.md`: still on?

The workspace framework is `../_commons/FRAMEWORK.md`. Nothing gets built until the eight
objects pass Phase 1.
