# Brain harness: ontology, semantic layer and discovery for agents

This repository is at Phase 0 (Scout). Nothing is built. It holds the framing, the design and
the evaluation plan for a generic, open-source harness that develops a "brain" (a tested
model of an organization's data) and uses it for engineering and discovery tasks.

## Read first, in this order
1. `README.md`: index and open decisions.
2. `FRAMING.md`: the problem, with figures.
3. `DESIGN.md`: the harness, the objects, the environment and the build order.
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

## Layout
```
README.md  FRAMING.md  DESIGN.md  REFERENCES.md  EVAL.md  DATA_CARD.md  DECISIONS.md
PLAN.md  POSTMORTEM.md
1-semantic-layer/PROBLEM.md       idea 1: the layer and its use
2-semantic-discovery/PROBLEM.md   idea 2: discovery, with the map of its kinds
figures/                          make_figures.py and the generated SVG files
.claude/settings.json             project settings for Claude Code
.env.example                      names of the keys the project needs
```

Planned and not yet present: `brain/`, `src/`, `eval/`, `notebooks/`, and the ignored
folders `evidence/`, `runs/` and `external/`.
