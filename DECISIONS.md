# Decisions log — NYC Open Data × Semantics × Agents

Newest first.

## 2026-12-06 — Framed as a generic open-source harness; project set up; working rules set
- Decided: this work is a generic, open-source harness that develops a brain (ontology plus semantic layer) and uses it for engineering and discovery tasks.
- Decided: web research uses the built-in web search only. No Firecrawl. Enforced in `.claude/settings.json` and stated in `AGENTS.md`. Research earlier the same day had used Firecrawl.
- Decided: records are written in our own voice ("we"), with no "the user".
- Decided: figures use a white background with charcoal, off-white and greens (dark green, fern, olive, moss).
- Done: `FRAMING.md` with seven generated figures, `REFERENCES.md` (benchmark guide, existing projects, papers), `DESIGN.md` rewritten around the harness, `AGENTS.md`, `CLAUDE.md`, `.claude/settings.json`, `.gitignore`, `.env.example`. The folder became a git repository.
- Found: open-source projects that build and serve a brain already exist. ktx (Kaelio, Apache-2.0) is close to our whole idea for analytics; Wren AI, nao and an AWS accelerator are neighbours. In what we read, none shows an independent test on public benchmarks with held-out tasks, attaches a test to each statement, or covers data engineering (ktx is read-only).
- Found: in two data-eng-bench task statements, the ticket gives the output columns exactly and one names its source table. A brain may have little to add there. Each task also asks for 8 GB of memory and 10 GB of storage, more than this machine has free.
- Proposed, not decided: build the testing half of the harness first and treat ktx as one brain under test, beside a hand-written brain and our own.
- Open: the decisions listed in `DESIGN.md` section 13.

## 2026-12-06 — Design, evaluation spec and data card drafted (proposals, nothing built)
- Context: we want documented the use cases, how far the approach generalizes, the system design, evaluations, components, data layers, the data, context and semantic objects, run time, and the environment setup and what it takes.
- Written: `DESIGN.md` (new), `EVAL.md` and `DATA_CARD.md` (templates filled as drafts). `snowflake-data-eng-bench-retail` added to `_commons/catalog/datasets.md` as shortlisted and unverified.
- Checked for the setup section: this machine has Docker and uv; Git LFS and the Harbor runner are not installed; 14 GB of disk is free; Docker has 8 GB of memory. The benchmark's shipped dbt project has 1,526 staging, 41 intermediate and 786 mart SQL files by the repository listing.
- Not done: nothing was downloaded or run. The eval spec is not frozen. Thresholds X and Y are unset.
- Open: the decisions listed in `DESIGN.md` section 13.

## 2026-12-06 — Our unifying idea: a company or factory brain
- Context: build a company or factory brain, a mix of ontology and semantic layer. Use it for several kinds of discovery and engineering. Downstream: agentic, data and analytics engineering on the benchmark, with a very lean agent and discovery harness and the tools they need. Add self, auto and meta loops for improvement, with evaluations, tests and quality checks.
- Effect on the folder: Ideas 1 and 2 become parts of one system. Idea 2 (discovery) fills the brain. Idea 1 (the layer) is the brain and its use. Folder layout unchanged for now.
- Checked in the data-eng-bench repo: the staging layer names source systems including sap, sfdc, wms, pos, procurement and inventory. Each of the 103 task folders ships its reference solution (`solution/solve.sh`) and its tests (`tests/test_outputs.py`).
- Proposed, not decided: three stand-alone experiments on the benchmark's 30-task subset before any improvement loop is built: no brain; a small hand-written brain; a discovered brain. Fix a development and held-out task split first. Keep the discovery loop away from every task's `solution/` and `tests/`. Use an existing coding agent as the task agent and hold it fixed.
- Open: who it serves (object 1); the first question to pin; whether pass rate or cost is the primary metric.

## 2026-12-06 — Manufacturing and supply-chain substrate: searched, none ready (no decision yet)
- Context: we want a benchmark on a factory or manufacturing plant plus supply-chain orders, as the ground for the whole theme: ontology, semantic layer, company brain, semantic discovery, agentic systems, context and agentic engineering.
- Found: no released benchmark that is a manufacturing and supply-chain data estate with scored agent tasks. Pieces that exist: AssetOpsBench (IBM; plant asset maintenance agents; Apache-2.0), SALT-KG (SAP; real ERP sales orders with a metadata knowledge graph; 4 tables; repo archived), an Industry 4.0 production-line knowledge graph on an ISA-95-based ontology (Yahya et al.; MIT), simulated order-to-cash and procure-to-pay event logs in OCEL 2.0 (Berti; CC-BY-4.0). data-eng-bench's retail warehouse covers orders, procurement and inventory. Three are in `_commons/catalog/benchmarks.md`. Nothing was run.
- Field's own statement: a scoping review of 164 manufacturing-agent studies (Farid and Shafiee, preprint, 2026-10) lists "shared manufacturing data and benchmarks" as research priority G1; 92 studies used synthetic or author-built data. Sections 7.2 and the abstract were read.
- From memory, unverified: AdventureWorks (sample bicycle manufacturer with production, purchasing and sales), TPC-H, BPI Challenge 2019 (real purchase-order log), SupplyGraph, DataCo, Catena-X semantic models, Asset Administration Shell.
- "Company brain": a vendor term. The vendor posts read define it as a shared context layer; one says it and "context layer" are the same idea.
- Proposed, not decided: do the layer and discovery work on data-eng-bench first. Treat a manufacturing data estate as a separate build that the field lists as missing, and scope it only after a user is named.
- Open: is the domain manufacturing and supply chain, enterprise retail, or NYC civic data?

## 2026-12-06 — Benchmark search for a shared enterprise substrate (no decision yet)
- Context: we want one realistic, enterprise-scale data environment and benchmark that serves three use cases: semantic discovery; a semantic layer for analytics and data engineering; data science (DS-STAR-style). On it we want to build a harness, a discovery loop and agents, and to compare traces, cost and model combinations.
- Options found: data-eng-bench, ADE-bench (the one we had in mind), SynthCorp (not released), KramaBench, DAB, DABstep, DA-Code, Spider 2.0, DAComp, ELT-Bench, DataSpace, CoDA-Bench, dbt-llm-sl-bench. Recorded in `_commons/catalog/benchmarks.md` with read status. Nothing was run.
- Finding: no released benchmark covers all three use cases. None found ships a semantic layer or scores discovery on a warehouse.
- Finding: SynthCorp (Google, 2026-11-10) already reports context setting × model tier on enterprise data estates. This is Idea 1's core comparison. Logged in `1-semantic-layer/PROBLEM.md`.
- Proposed, not decided: data-eng-bench as the warehouse base, KramaBench for the data-science side, and extend rather than build a new benchmark.
- Open: does the substrate move from NYC Open Data to an enterprise benchmark (the folder and both drafts are still named for NYC)? Is data science a third idea or a task family inside the two?
- Revisit if: SynthCorp is released, or a first run shows data-eng-bench is saturated for the chosen models.

## 2026-12-06 — Folder holds two project ideas
- Context: this folder will have two project ideas: (1) semantic layer for agentic analytics and data engineering, (2) semantic discovery. We also wanted semantic discovery with agents explained.
- Options considered: two files in the root, or one subfolder per idea. Subfolders chosen as the default: each idea keeps its own eight objects and gate, and can move out as its own repo later. This can change.
- Decision: `PROBLEM.md` moved to `1-semantic-layer/PROBLEM.md` and widened to data engineering. The discovery/join task (T3) moved out of it. New Phase 0 draft at `2-semantic-discovery/PROBLEM.md`. `README.md` added as the index. Both ideas stay at Phase 0.
- Why: the two ideas have different tasks and evaluations, so they cannot share one set of objects.
- Sources: a first retrieval pass on discovery with agents is logged in `2-semantic-discovery/PROBLEM.md`, with read status per source. It is not the Phase 0 prior-work check.
- Open: which reading of "semantic discovery" (find data by meaning, or find the meaning of data); who each idea serves; one product or two; the status of the 2026-12-07 event in `PLAN.md`, for which nothing is built in this folder.
- Revisit if: the ideas merge into one loop (discover the layer, then use it), or one is killed at its Phase 0 gate.

## 2026-11-13 — Event set the deadline and the format
- Context: we present on 2026-12-07 to 50–100 people (mainly ML/AI and data engineers), as a talk + live demo.
- Decision: build toward that event; scope and timeline in PLAN.md (proposed, pending our confirmation of task, datasets and models).
- Why: 24 days is enough for one task, three datasets and one strong comparison, not more.
- Revisit if: talk length or format changes.

## 2026-11-13 — Project opened at Phase 0
- Context: first product in Products&Solutions. Intent is in PROBLEM.md.
- Decision: open the folder from templates; draft the objects; nothing built yet.
- Open: who it serves, task, objective, evaluation; whether this folder absorbs `Experiments/semantica`.
- Revisit if: the prior-work check shows the core comparison is already published.
