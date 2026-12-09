# Presentation

Where we work on the talk. Started 2026-12-08.

## The abstract

**Semantic Layer for Agentic Data Engineering and Analytics**

As agents are adopted into enterprise workflows, data and analytics engineering play a
critical role in accelerating inquiry, improving operational visibility, and supporting
decision-making. An agentic data stack needs an interface that connects how a business
operates, the provenance of its data and the components of its data stack, and how agents
should use these resources to carry out data engineering, analytics, and product-specific
workflows.

In this talk, we will explore the open-source agentic data stack, the role of the semantic
layer, and how context serves as the "gray matter" that helps agents understand and use
data effectively. Through a working demo featuring NYC Open Data and enterprise use cases,
we will show how semantic and context layers work together to support data and analytics
workflows.

## What the abstract promises, and what exists today

| The abstract promises | What exists on 2026-12-08 |
|---|---|
| The open-source agentic data stack, explored | A guide to benchmarks and open-source context layers in [REFERENCES.md](../REFERENCES.md). Most are read at listing level only |
| The role of the semantic layer | A semantic layer for DABstep in the Apache Ossie format, every part checked against the data; a compiler from metric and dimension names to SQL; tools through which an agent reads and queries it. On the whole benchmark with one model, 42% to 43% right without the layer, 59% to 69% with version 0, and 64% to 80% with version 2, where the fee rule became tested datasets. Not an official score |
| Context as the "gray matter" | The brain: typed statements, each with a check. Version 0 held the fee rule as prose that nothing tested; version 2 turned it into tested datasets, and the agent stopped losing the hard questions. A Discover agent exists and has not run on a real model |
| A working demo on NYC Open Data | **Nothing.** No NYC data has been pulled. The November gates in [PLAN.md](../PLAN.md) were not met |
| Enterprise use cases | Questions on a payments data set, and eleven build tasks of our own where an agent writes a pipeline script in a sandbox: on the four hard ones, 1 of 4 built right without the layer and 4 of 4 with it. The largest benchmark's database is counted: 579 source tables. Its tasks are not run |
| Semantic and context layers working together | Three of the five ways to use a brain are built and compared: push, pull and compile ([DESIGN.md](../DESIGN.md) sections 3.4 and 20). An agent offered the compiler used it 4 times in its first 36 runs and never in the 43 since |

The interface the abstract describes has three parts. Each maps to something we have named.

| The abstract says | In our words |
|---|---|
| How a business operates | Meaning, logic and policy, actions ([FRAMING.md](../FRAMING.md) section 11.2) |
| The provenance of its data and the components of its data stack | Structure, lineage, and which source is trusted |
| How agents should use these resources | The ways to use a brain, and skills |

## Files

| File | What it holds |
|---|---|
| [STORYBOARD.md](STORYBOARD.md) | The five sections, the question each answers, and one row per slide. *Proposed* |
| [slides.md](slides.md) | The deck in Marp, in the house style: five sections, eight drafted slides, and placeholders for the rest |
| [REFERENCES.md](REFERENCES.md) | Every source cited, with its read status, and our notes on each |
| [structure.md](structure.md) | The crux, the experiments the talk rests on, the infrastructure to ask for, and the order of work. *Proposed* |
| `scout/` | Candidate sources found by the scouts. A candidate is not a source until it is read |
| `theme/`, `Makefile`, `marp.config.cjs`, `package.json` | The house deck system, copied in by the `talk-deck` skill |

## Build

```sh
cd presentation
npm ci        # once
make          # build/slides.pdf
make html     # build/slides.html, with a presenter view on the P key
python3 ../.claude/skills/talk-deck/scripts/lint_deck.py slides.md
```

## Not known yet

- The date. [PLAN.md](../PLAN.md) says 2026-12-07, which has passed and was never confirmed.
- The length, the host and the audience size.
- Whether the demo runs live or from a recording.
