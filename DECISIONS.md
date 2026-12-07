# Decisions log — NYC Open Data × Semantics × Agents

Newest first.

## 2026-12-06 — Step 4: the floor of the agent kit
- Decided: build the floor of the kit now. Step 2 was committed first.
- Done: `harness/kit/` (limits and a meter; one piece of middleware for trace, meter and limits; a read-only `sql` tool; a scripted model for offline tests; the versions of an agent's nine parts) and `harness/discover/agent.py` with `prompt.md` (the Discover agent: the floor plus a `propose` tool). The command `bh discover` runs it with a real model. Seven more tests (41 in all).
- Shown by the tests, with a scripted model on synthetic data: the agent goes through the same runner and judge as the mechanical baseline; a true statement is admitted, a false one is kept as rejected, three bad proposals are refused with a reason and not recorded; the model sees the meter after each tool result; a limit ends the run and the record is still written; a run that fails still leaves a trace and a record; editing the prompt shows as exactly one change.
- Not shown: anything about how well an agent discovers. No real model has been called. `bh discover` has only been run as far as "not ready".
- Proposed, not decided: three guards inside `propose` (anchors must be real columns; the check must read the tables the statement is about; a check that does not run is refused). They are harness rules, which Freehand argues against. We keep them because they protect what the brain holds, not how the task is done.
- Proposed, not decided: `propose` offers six statement types for now; a long query result is cut and not moved to a file; limits are one check of our own and not LangChain's limit middleware.
- Found: a check is written by whoever proposes the statement, so it can be empty of meaning. The second guard stops only the crudest case. The separate verifier is the real answer and is not built.
- Found: changing the row cut-off first showed as two changes, because it sat both in the tool's description and in the context description. It now belongs to the tool's definition only. A part must be named in one place.
- Open: prices per model for the money limit; where the meter goes; the two model tiers.

## 2026-12-06 — Step 2: evaluation primitives, adapters, traces, and the lean agent kit
- Decided: every agent we build for study gets the same lean kit, built with LangChain and LangGraph: a system prompt, instructions and memory, a file system with a backend, the tools it needs, a planning tool, file tools and subagents where needed, and skills. Its traces are recorded and studied. We take ideas from Freehand (Microsoft Research) and from the LangChain pattern and combine them.
- Our question, recorded as asked: is each of those parts really needed? We treat that as something to test and not to assume.
- Done in step 2: `harness/eval/` (task, setting, verdict, cost, run facts, record; scoring; the one-change rule), `harness/adapters/` (the interface and the mini-shop adapter with its probe), `harness/trace.py` (recorder and summary), `harness/diagnose.py` (five rules that read a trace), `harness/runner.py` (one function for every way of doing Discover), `harness/discover/mechanical.py` (a baseline with no model), the commands `bh recover` and `bh trace`, figure 15, and 13 more tests (34 in all).
- Result, on synthetic data only: the mechanical baseline recovers 6 of 10 known truths of the mini-shop on seeds 0, 1 and 2. It misses the two-column key, the meaning of the status code and both rules.
- Found: the baseline also admits three statements that are not truths (two name columns and a price column, each unique in the data). Their checks pass. A passing check shows agreement with today's data, not intent. "Share of checks passing" cannot be our only measure of a brain being right.
- Found: two builds of the mini-shop from one seed differ byte for byte. The environment fingerprint is now taken from the content.
- Found by the trace rules: three queries run twice, once to decide on a proposal and once to admit it.
- Found: Freehand's authors report that a minimal harness wins with frontier models and loses with smaller ones. Read status: README in full, paper not read, numbers not checked by us. Deep Agents made its planning tool opt-in in version 0.7.
- Consequence for our own design: `DESIGN.md` section 3.4 proposes that the graph uses the brain wherever a rule can decide. Freehand argues the other way. The comparison of ways to use the brain becomes a main experiment and is run on two model tiers.
- Proposed, not decided: the floor (a short descriptive prompt, one way to act, `propose`, a meter, limits, a workspace, a trace, a closed sandbox) and the additions that stay off until a trace asks for one (`DESIGN.md` section 18); nine parts of the harness that can change, each with a version in the setting (section 17.1); seven rules for changing them (section 17.4); leaving the repeated admission query as it is.
- Proposed, not decided: we do not add the `deepagents` package. The installed LangChain already has `create_agent` and the middleware for planning, summarization, context editing, limits and a shell.
- Not taken from Freehand: running with no sandbox, and a shell for Discover.
- Open: the two model tiers; one `sql` tool or several evidence tools for Discover; how a statement that passes its check by chance gets caught (more data, a model's judgement of the column, or a person's endorsement).

## 2026-12-06 — Build started: step 1, the scaffold
- Decided: we start the basic setup now and go one small step at a time. Initial work is committed.
- Decided: we keep our own workbench for synthetic environments, tasks and simulated users, apart from benchmark material, so that synthetic work cannot affect benchmark results.
- Done in step 1: `pyproject.toml` and a virtual environment through uv (Python 3.12, LangGraph 1.2, LangChain 1.5, DuckDB 2.0); the package `brainharness` with `brain/` (statement schema, store, check runner), `harness/connect/` (a read-only DuckDB connector), `workbench/` (the synthetic mini-shop with known truths, known falsehoods and two planned changes); a command line with `doctor`, `mini-shop` and `model-check`; 21 tests that need no network and no model.
- Shown by the tests, on synthetic data only: true statements are admitted, false ones are retired, a statement with no check is never delivered, and after a column is renamed exactly the two statements that depend on it turn stale.
- Found: this machine has about 10 GB of disk free and Docker has 8.3 GB of memory. One benchmark task asks for 10 GB of storage and 8 GB of memory. Git LFS is not installed. No keys are set yet.
- Proposed, not decided: the package name `brainharness` and the command `bh` are placeholders. The framework's Phase 1 gate still applies before any experiment is run.
- Open: free disk space before step 5; the model for each of the three roles.

## 2026-12-06 — Self-updating and self-improving checked and designed
- Context: we need the brain to stay true as the organization changes and to get better from use.
- Finding: these are two problems. Self-updating is maintenance after a change. Self-improving is learning from use.
- Written: `BRAIN.md` section 9 (five statement states, two pairs of dates, three loops, ten rules, how to test each), claims C13 and C14, proof P4, a proposed drift task set, alphas A13 and A14, figure 14.
- Sources, all search summaries: ACE (small updates; rewriting a whole context loses detail), Graphiti (invalidate with timestamps, keep history), MEME (dependent facts after an update), a memory paper (deduplicate, do not summarize). Also our own notes on ten self-improving systems.
- Found: memory benchmarks that test updates exist for chat assistants. We found none for a model of data. Nothing in our environment bank changes over time.
- Proposed, not decided: the ten rules in `BRAIN.md` section 9.3, above all that a proposer never admits its own statement and that the brain changes by small tested edits only.
- Open: whether P4 comes before P3; how large a drift set has to be.

## 2026-12-06 — Two components, the bank, the alpha register, and how the brain is used
- Decided: the project has two components. The brain is an interoperable semantic model kept as one portable folder. The harness uses the brain, connects to an organization or a benchmark environment, and is built with the LangGraph ecosystem only.
- Decided: business world model, context layer, ontology and semantic layer are other names for the brain or for parts of it. Recorded as claim C12, to be tested.
- Decided: we keep an environment bank and a task bank of trusted, evaluated environments (`BANK.md`), and an alpha register of what we contribute that is new (`ALPHA.md`).
- Decided: model access through OpenRouter, OpenAI and one more platform. Keys go in `.env`.
- Done: `BRAIN.md` rewritten (five levels, six layers, ten modules, the folder layout, the interface, how others build theirs); `DESIGN.md` restructured around the two components, with both sets of connectors, five ways to use the brain, and what we take from Harbor; `BANK.md`; `ALPHA.md`; `tasks/data-eng-bench.csv`; figures 9, 12 and 13.
- Found: Harbor's repository holds 85 adapters in one task format, including ADE-bench, Spider 2.0 dbt, DABstep, DA-Code, KramaBench, BIRD and CRMArena. It also has a skills mechanism for handing context to any agent, a trajectory format, and a LangGraph integration.
- Found: the 103 data-eng-bench tasks by their settings files: 3 easy, 47 medium, 45 hard, 8 very hard; 64 of them analytics.
- Not found: "typed graph plus markdown" on the Slite page we read. The typed graph is Colrows's wording and the pages are the LLM-wiki idea, both reported by Slite and Vectorize.
- Proposed, not decided: the harness uses the brain deterministically wherever a rule can decide (push, constrain, verify), offers a compile tool, and keeps free tool calls as the fallback. The brain's one source of truth is its typed statements; the graph, pages and index are rebuilt from them. Adopt Harbor's task and trajectory formats.
- Open: whether to call Harbor's runner or only use its formats; the decisions in `DESIGN.md` section 16.

## 2026-12-06 — Our own setup, three operations, and the definition of a brain
- Decided: we build our own setup: our own agents, harness and brain store. Outside tools are kept very few. LangGraph and LangChain are the only libraries for agent logic.
- Decided: the harness has three operations: Discover (fills the brain), Engineer (known work), Inquire (open questions).
- Decided: benchmarks are the proof. Without a benchmark result we do not claim the idea works.
- Our working view, to validate: a brain is an interoperable semantic model of an organization. It gives meaning, dynamics and constraints, and shows how things work, so that people and agents can understand what is going on in the business. Context layer, ontology and company brain are other names for parts of it. Written up in `BRAIN.md` with ten claims to test.
- Consequence: the earlier proposal to test existing tools first is dropped. Existing open-source context layers are comparisons at most, never dependencies.
- Done: `BRAIN.md`; `DESIGN.md` rewritten (stack, modules, the three operations as graphs, environment adapters and the probe, task sets, four proofs of concept); `EVAL.md` rewritten (eight things to evaluate, three-way split, rules); four new figures.
- Found: research on business world models and on "discovery agents" that recover system dynamics at run time exists (search summaries only). It bears on levels 4 and 5 of our definition.
- Proposed, not decided: the first version covers levels 1 to 3 only; the Engineer agent is measured against one existing coding agent so that a weak agent is not mistaken for a useless brain.
- Open: the decisions listed in `DESIGN.md` section 16.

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
