# Idea 1: Semantic layer for agentic analytics and data engineering (NYC Open Data) — Problem definition

Phase: **0 Scout** (draft, not yet past any gate)
Archetype: D dataset/benchmark + C FOSS semantic layer (E agentic: agents are the research object here)
Sector: government facilities / civic services (311, housing, public safety)
Last updated: 2026-12-06
Sibling: [Idea 2: semantic discovery](../2-semantic-discovery/PROBLEM.md) · folder index: [README](../README.md)

> **Status:** a topic, not yet a project. The stated intent covers data, semantics, context as
> "gray matter", ontology, agents solving problems, evaluating behavior, big vs small models and
> decision models. Objects 1, 3, 6 and 7 below are open. Draft text is marked *proposed* and
> is not yet decided.

## Stated intent (2026-11-13)
Work on NYC Open Data. Separate the data from its **semantics** and **context** ("gray
matter"), formalized as an **ontology**. Study how that layer powers agents to solve problems.
Evaluate, test and watch agent behavior. Compare how big and small models use the context, and
where decision models are useful.

## Stated intent, update (2026-12-06)
This folder holds two project ideas. This one is "semantic layer for agentic analytics and
data engineering". **Data engineering is new in scope:** everything below written on
2026-11-13 covers analytics (question answering) only. Discovery moved to Idea 2.

## Core comparison (proposed)
The experimental factor that makes this more than a demo:

**context condition** × **model size** → task success, on a fixed task set with executable gold answers

| Context condition | What the agent gets |
|---|---|
| C0 raw | Table names and column names only |
| C1 metadata | Socrata metadata + data dictionaries (column descriptions) |
| C2 semantics | Curated semantic layer: entity definitions, join keys, units, code meanings, known pitfalls |
| C3 ontology | C2 as a typed ontology/graph the agent can query (entities, relations, constraints) |

Models: small local (~1–8B), mid, frontier; plus decision models (from the `decision-models`
lab) for the typed-decision subtasks.

Question this answers: *how much of agent failure on real public data is missing semantics
rather than missing capability, and does that gap shrink or grow with model size?*

## 1. Who it serves — OPEN
Candidates (pick one primary):
- (a) civic analyst / journalist / council staffer asking quantitative questions of NYC data
- (b) city agency operator making routing or priority decisions (311 triage)
- (c) agent builders who need a reusable semantic layer + benchmark for public data

## 2. Problem — OPEN, evidence needed
Hypothesis: NYC data is easy to fetch and easy to misread. Examples to confirm with real
pulls: 311 `complaint_type` vs `descriptor`; `created_date`/`closed_date` and status
semantics; borough coding; building identifiers (BBL vs BIN) across HPD/DOB/311; duplicate
complaints; agency-specific code tables. Agents (and people) produce confident wrong answers
from these.
- Evidence: *to collect* (worked failure examples on real pulls; any published NYC data-quality notes)

## 3. Task — OPEN
Candidate signatures:
- **T1 civic QA:** `f(question, NYC catalog snapshot) → answer + query + datasets used`, gold = executed reference query on a pinned snapshot
- **T2 decision:** `f(case state from a 311/HPD record, question, options) → option + probability`, gold = recorded outcome (agency, resolution) or an executable rule
- **T3 discovery/join:** moved to [Idea 2](../2-semantic-discovery/PROBLEM.md) on 2026-12-06
- **T4 data engineering** (new 2026-12-06, *proposed*, not yet shaped): `f(target table spec, raw NYC tables) → transformation SQL + tests`, gold = the output table matches a reference build on the pinned snapshot. No worked example yet

## 4. Data — partly known
NYC Open Data via the Socrata SODA API. Starting candidates: 311 Service Requests, HPD
violations/complaints, DOB complaints, PLUTO (BBL spine), motor vehicle collisions. Pin dated
snapshots so the gold answers stay valid.

## 5. Environment — OPEN
Proposed: runs locally (small models on a laptop) + API models. Tools: SQL over a local
DuckDB snapshot, plus an ontology query tool. Budget: TBD.

## 6. Objective — OPEN
Shape (proposed): "With C2/C3 context, model class X reaches ≥N% execution accuracy on T1,
vs ≤M% at C0", plus a product objective for whoever it serves.

## 7. Evaluation — OPEN
Execution accuracy against gold, plus behavioral probes: does the agent consult the semantics,
abstain when data can't answer, and stay stable under paraphrase? Baselines: C0 with a frontier
model; a hand-written SQL template.

**Candidate substrate instead of, or beside, NYC Open Data (2026-12-06: we want one
realistic enterprise-scale benchmark for both ideas plus data science). Not decided.**
- data-eng-bench (Snowflake Labs + Bespoke Labs): one retail warehouse of 579 source tables, 19 schemas, about 8,000 columns; 103 dbt tasks with hidden verifiers; DuckDB variant runs with no account; Apache-2.0. All tasks share one warehouse, so one semantic layer serves every task.
- ADE-bench (dbt Labs + Benn Stancil): 10 dbt projects of 2–57 models, 65 tasks, DuckDB, Apache-2.0, built for adding tasks. Its authors say context is the main lever and that their sandbox cannot test it.
- Neither ships a semantic layer, documents or a catalog, and neither scores discovery. Full list with read status: `_commons/catalog/benchmarks.md`.

## 8. Deliverable — proposed
(i) open semantic layer/ontology for a slice of NYC data, served to agents (e.g. as an MCP
server); (ii) a benchmark with executable gold; (iii) an eval report: context × size ×
decision models. Pick which one is "the product" for Phase 5.

## Prior work: what the field knows, what it lists as open, what is only ours
Retrieved 2026-12-06. Read status is given per source. The full source table is in
[Idea 2](../2-semantic-discovery/PROBLEM.md).

### Closest to the core comparison (pages 1–3 of 5 read)
Döhmen, Matson, Tigani (MotherDuck). *Towards a Context Layer for Self-Improving Data Agents.*
SAO Workshop at CAIS'26. https://bauplanlabs.github.io/SAO-workshop/papers/73.pdf
- It varies context delivery and data modeling on DABstep (450 questions) with one model (Gemini 3 Flash). Hard-question accuracy: 29.8% with no context, 30.1% with column annotations, 82.7% with full documentation in the prompt, 93.2% with views and macros added. Cost falls 62%.
- Their reading: per-column comments cannot express cross-table logic, and a model does not reliably rebuild prose rules into multi-table joins, so moving logic into views helps.
- Limits they state: the top score is not a verified leaderboard result. The views came from about 10 human-plus-agent rounds on the benchmark's own failures, so they call it an upper bound.
- They argue against a classic semantic layer: it is cumbersome to keep current, and many agent questions go beyond pre-defined metrics.
- **What this means here:** "context condition → accuracy" is already measured, on one benchmark with one model. This paper does not cover model size as a second factor, civic open data, or data-engineering tasks. Whether another paper does is unknown.

### Second close hit: context setting × model tier (abstract and excerpts read 2026-12-06)
Zhang, Garg, Lai, Zhen, Sharma, Pan, Lin, Halevy (Google). *SynthCorp: A Platform for Creating
Benchmarks for Data Agents.* https://arxiv.org/abs/2611.14765 (2026-11-10)
- It generates enterprise "data estates" (relational databases + a document store + an incomplete data catalog) by simulating business events, with tasks and executable gold programs. First release: 7 estates of up to 1K tables, 256 analytics tasks, 5 domains.
- It evaluates three models (Gemma, DeepSeek and Opus tiers) across four data-context settings: schema only, schema + top-1 document, multi-step agentic search, and a fourth not read.
- Reported: schema-only prompting fails on tasks whose rules live in documents. One retrieved document raises overall accuracy by 9 to 17 points; multi-step agentic search adds another 12 to 20. The benchmark separates both context settings and model tiers.
- **What this means here:** this is the core comparison of this idea (context condition × model size), run on synthetic enterprise data by a strong group. Not found in it: a semantic layer or ontology as a context condition, data-engineering tasks, real public data. The benchmark is not released ("We will release the benchmarks soon"). Read in full before pinning the question.

### What the field knows (abstract or excerpt only)
- dbt Labs, *Semantic Layer vs. Text-to-SQL: 2026 Benchmark Update* (summary read): 11 questions on the ACME Insurance data. Text-to-SQL 84–90%, semantic layer 98–100% for the two models shown. Near ceiling, so too small to carry a claim. https://docs.getdbt.com/blog/semantic-layer-vs-text-to-sql-2026
- KramaBench (Lai et al., ICLR 2026): 104 curated data-to-insight challenges over 1700 files, 24 sources and 6 domains. Best system 55% end to end in the full data-lake setting, 62% with perfect retrieval. It scores pipeline design and implementation, so it is the nearest benchmark found for the data-engineering half.
- Data Agent Benchmark, DAB (EMNLP 2026, github.com/ucbepic/DataAgentBench): 104 queries, 17 datasets, 4 database systems, best agent 57% pass@1 (arXiv 2603.20576 v3 abstract). The repo README still lists 54 queries and 12 datasets.
- *Automatic Metadata Extraction for Text-to-SQL* (arXiv 2505.19988): metadata from profiling, query-log analysis and SQL-to-text generation; a BIRD submission that used profiling alone.
- Liu et al., *Supporting Our AI Overlords: Redesigning Data Systems to be Agent-First* (CIDR 2026, arXiv 2509.00997): a position paper. Agents become the main workload for data systems; grounding hints cut their exploratory queries by more than 20%.

### Not read, from memory (unverified)
- Text-to-SQL on realistic databases: BIRD, Spider 2.0. These show that schema and value semantics drive much of the failure. Spider 2.0 is said to include dbt-style tasks
- ELT-Bench: agents building ELT pipelines
- Sequeda, Allemang, Jacob: knowledge graph versus SQL schema only for enterprise question answering. The closest older analogue of C0 versus C3
- Semantic layers in industry (dbt MetricFlow, Cube, Malloy) and LLM-over-semantic-layer claims
- Knowledge-graph-grounded QA / ontology-grounded agents

### What the field lists as open (from the sources read)
- Context Layer paper §3.3, §4: how to get the signals that decide which data modeling to do; agentic retrieval beyond keyword search; moving knowledge from one person's notes to organization-wide fact; evals an organization can run on its own data.
- Agent-first position paper: data systems that natively support agent workloads. Its section-level open problems are not read.

### Only ours (so far)
- Whether any of this holds on NYC civic data. Hands-on semantics for 311, HPD and PLUTO.

### Field's unknown or only ours?
**Unknown** for "context condition × model size" on public civic data with executable gold,
and for the data-engineering half. Must check before Phase 1.

## Risks
- **Method looking for a problem:** an ontology + agents without knowing who it serves or what the task is. Fix by choosing object 1 and object 3 first
- Scope: four ideas (semantics, agents, model size, decision models) in one project. Proposed: decision models enter as a T2 extension, not v1
- Snapshot drift breaking the gold answers; PII in free-text fields (311 descriptions)
- **Rediscovery** (added 2026-12-06): the headline "semantics help agents" is already shown (Context Layer paper above). The idea needs a narrower claim to be new
- **Scope grew** (added 2026-12-06): data engineering is a second task family with its own gold and its own benchmarks. Analytics and data engineering in one v1 is two projects

## Links
- Related (Experiments): `semantica/` (stub: "a data, semantics and contextual (sub)harness for agents"), `decision-models/` (rule-executed gold, decision probes)

## Phase 0 gate
- [ ] Who it serves is picked
- [ ] 3–5 worked failure examples from real NYC pulls (evidence for object 2)
- [ ] Prior-work check: is the core comparison already done?
