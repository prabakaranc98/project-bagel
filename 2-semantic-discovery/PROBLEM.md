# Idea 2: Semantic discovery with agents (NYC Open Data) — Problem definition

Phase: **0 Scout** (draft, not yet past any gate)
Archetype: OPEN (D dataset/benchmark or C FOSS tool; E agentic only if the agent's search behavior is the research object)
Sector: government facilities / civic services
Last updated: 2026-12-06
Sibling: [Idea 1: semantic layer](../1-semantic-layer/PROBLEM.md) · folder index: [README](../README.md)

> **Status:** a topic, not yet a project. Named on 2026-12-06 in two words. Every
> object below is open. Draft text is marked *proposed* and is not yet decided.

## Stated intent (2026-12-06)
"semantic discovery", then "help in understanding semantic discovery with agents". Nothing
more is fixed yet.

## What the term covers
"Semantic discovery" is not one standard term in the literature. It points at two established
problems that run in opposite directions.

| | Direction | Input → output | The field's names for it |
|---|---|---|---|
| **A** | Find the *data* by meaning | a need (keywords, a question, or a table) → the relevant tables | dataset discovery, table search, joinable / unionable table search |
| **B** | Find the *meaning* of the data | tables → what columns mean, how they relate, which keys join | column type annotation, column property annotation, cell entity annotation (the SemTab tasks), schema matching, metadata enrichment |

B feeds A: profiles of what columns mean are what make search by meaning work (Saturn; Freire
et al. §5.1). B also produces the semantic layer that Idea 1 consumes.

**Which reading is this idea? OPEN:** A, B, or both in one loop.

## Wider map: what "discovery" can mean in a company or a factory (2026-12-06)
Working definition: finding something that is true of the organization but is not written
down where it can be used. The field names below are from memory and not re-read, except
dataset discovery (Freire et al.) and process discovery (OCEL 2.0 specification excerpt).

| # | Kind | Enterprise example | Factory example | Established name |
|---|---|---|---|---|
| 1 | What exists | Systems, datasets, APIs and documents nobody listed | Machines, controllers, sensors and their signal tags | Asset discovery, data cataloging |
| 2 | What it means | A column, a status code, a unit | What a sensor tag measures, in which unit, on which machine | Semantic annotation, column type annotation |
| 3 | What is the same thing | One customer under different IDs in three systems | One part, lot or order across order, shop-floor and sensor systems | Entity resolution, master data |
| 4 | How things connect | Join paths, lineage | Bill of materials, lot genealogy | Join discovery, data profiling, lineage |
| 5 | Which is authoritative | The source of truth among copies and staging tables | Which system owns the schedule or the stock count | No settled name |
| 6 | What rules apply | Metric definitions, business rules, data-quality constraints | Recipes, tolerances, operating limits | Rule mining, constraint discovery |
| 7 | How work really flows | The real order-to-cash path with its detours | Real routings, rework loops, bottlenecks | Process mining |
| 8 | Why things happen | Drivers of churn or late payment | Root cause of defects or downtime | Root-cause analysis, causal discovery |
| 9 | What nobody asked | Anomalies, segments, new hypotheses | New failure modes, better settings | Knowledge discovery |
| 10 | What is risky | Personal data in unexpected tables | Unknown devices on the plant network | Sensitive-data discovery |

- Rows 1–7 describe the organization and fill the brain. Rows 8–9 are found in the data, using the brain. Readings A and B above are rows 1 and 2.
- Evidence comes from three places: the data (what is true), code and logs (what people did), documents and people (what was meant). A rule that lives only in a memo or in someone's head cannot be recovered from the data. SynthCorp builds its tasks on this.
- Each kind has a different check. Keys, joins and overlaps can be tested by a query. Meaning and rules need a downstream task or a person. Causes need an experiment or strong assumptions.
- On data-eng-bench, rows 2–6 can be attempted. Row 1 is small there (one warehouse), row 7 needs event data, rows 8–9 belong to the data-science side.

## What "with agents" changes
An agent can hold three roles here. They are separate research objects.

1. **Consumer.** An analytics agent must pick its data sources before it can answer.
   Metadata Reasoner calls source discovery "a key bottleneck" for such agents.
2. **Searcher.** Discovery stops being one retrieval call and becomes a loop: retrieve
   candidates, read their metadata, run partial queries, judge whether the set is enough and
   minimal, stop. The agent-first position paper names this exploratory traffic "agentic
   speculation".
3. **Builder of semantics.** The agent profiles tables and writes what it learns into a
   reusable artifact: Saturn's ontology of column concepts with profiling procedures; the
   Context Layer paper's "fragments" tied to tables and columns.

## 1. Who it serves — OPEN
Candidates: the same three as Idea 1 (civic analyst or journalist; agency operator; agent
builder). For reading B it may be the data engineer who would otherwise write the
semantic layer by hand.

## 2. Problem — OPEN, evidence needed
Hypothesis (*proposed*): on a public catalog nobody has written the semantics down, so an
agent picks the wrong dataset or misses the join key and returns a confident wrong answer.
- Evidence: *to collect.* Worked cases on real NYC pulls where discovery fails.
- Evidence from the field (other data, not NYC): see "What the field knows" below.

## 3. Task — OPEN
Candidate signatures (*proposed*):
- **D1 source selection:** `f(question, catalog) → smallest set of datasets that is enough to answer`, gold = datasets used by the reference query, metric = F1 on sources. This is Metadata Reasoner's formulation.
- **D2 semantics induction:** `f(raw tables + portal metadata) → semantic-layer entries (join keys, code meanings, units, pitfalls)`, gold = a hand-curated layer, or the downstream score of an agent that uses the output (Idea 1's harness).
- **D3 natural-language table retrieval:** `f(question, table corpus) → ranked tables`, gold = relevance labels. This is Saturn's formulation.

This absorbs **T3 discovery/join** from the 2026-11-13 draft:
`f(analyst need) → datasets + join keys + caveats`, gold = curated answers.

## 4. Data — partly known
NYC Open Data via the Socrata SODA API, as in Idea 1. For reading A the size of the pinned
catalog matters (see SANA below). The catalog's dataset count is not checked.
Not yet registered in `_commons/catalog/datasets.md`: 311, HPD, PLUTO (only
`nyc-borough-boundaries` is there).

## 5. Environment — OPEN
## 6. Objective — OPEN
## 7. Evaluation — OPEN
Candidate benchmarks, checked 2026-12-06 from READMEs and abstracts (none run; full list in
`_commons/catalog/benchmarks.md`):
- **KramaBench:** a data lake of 1700 files. Retrieval is part of the score, and it reports a perfect-retrieval ceiling (62%). It is also one of DS-STAR's three data-science benchmarks.
- **data-eng-bench:** one warehouse of 579 source tables. Agents must find the right tables, but discovery is not scored on its own. Gold source tables could be derived from the reference solutions.
- **SynthCorp:** authoritative tables sit beside backups, staging copies and superseded documents, which is discovery by design. Not released.
- **DAB:** the same entity across several database systems with ill-formatted join keys.
- Not inspected: LakeQA, SemTab.

No benchmark found scores "the agent built this semantic layer". That is absence in one
search, not proof that none exists.

## 8. Deliverable — OPEN

## Link to Idea 1 (*proposed*, not decided)
D2 would make this idea the automated arm of Idea 1: the same benchmark run with a
hand-written layer and with a discovered layer. The Context Layer paper states the same
shift as context being "a discovery problem rather than a definition problem".

## Prior work: what the field knows, what it lists as open, what is only ours

### Sources and read status (all retrieved 2026-12-06)
| Source | Read status |
|---|---|
| Freire, Fan, Feuer, Koutras, Liu, Pena, Santos, Silva, Wu (NYU). *Large Language Models for Data Discovery and Integration: Challenges and Opportunities.* IEEE Data Engineering Bulletin 49, pp. 3–31, 2025. https://par.nsf.gov/servlets/purl/10656713 | **read in part:** abstract, §3 intro, §3.3, §3.4, §5.1, §5.4. Not read: §2, §3.1–3.2, §4, §5.2–5.3 |
| Liu et al. (UC Berkeley). *Supporting Our AI Overlords: Redesigning Data Systems to be Agent-First.* CIDR 2026. https://arxiv.org/abs/2509.00997 | excerpts: abstract, intro, parts of §2 and §4 |
| Zhang, Arik, Arad, Ozcan, Halevy. *An Agentic Approach to Metadata Reasoning.* https://arxiv.org/abs/2604.20144 (v3, 2026-10-22) | abstract only |
| Wu et al. *Saturn: Agentic Natural Language-Driven Tabular Data Discovery.* PVLDB 20(3): 811–825, 2026. https://www.vldb.org/pvldb/vol20/p811-li.pdf | pages 1–3 of 15 |
| Wijaya, Liu, Wang, Wu. *SANA: What Matters for QA Agents over Massive Data Lakes?* https://arxiv.org/abs/2606.13904 | abstract only |
| Lai et al. *KramaBench: A Benchmark for AI Systems on Data-to-Insight Pipelines over Data Lakes.* ICLR 2026. https://openreview.net/forum?id=fZfUdeCC5X | abstract only |
| Döhmen, Matson, Tigani (MotherDuck). *Towards a Context Layer for Self-Improving Data Agents.* SAO Workshop at CAIS'26. https://bauplanlabs.github.io/SAO-workshop/papers/73.pdf | pages 1–3 of 5 |
| Zhang, Garg, Lai, Zhen, Sharma, Pan, Lin, Halevy (Google). *SynthCorp: A Platform for Creating Benchmarks for Data Agents.* https://arxiv.org/abs/2611.14765 (2026-11-10) | abstract and excerpts |
| Nam et al. (Google). *DS-STAR: Data Science Agent via Iterative Planning and Verification.* https://arxiv.org/abs/2509.21825 | research-blog summary |
| *Automatic Metadata Extraction for Text-to-SQL.* https://arxiv.org/abs/2505.19988 | abstract excerpt |
| Fan et al. *Table Discovery in Data Lakes: State-of-the-art and Future Directions.* SIGMOD 2023 tutorial. https://dl.acm.org/doi/10.1145/3555041.3589409 | search excerpt only |
| SemTab challenge (cell entity, column type, column property annotation). https://sem-tab-challenge.github.io/2025/ | search excerpt only |
| *Survey on Semantic Interpretation of Tabular Data: Challenges and Directions.* https://arxiv.org/abs/2411.11891 | not read |
| Paper list: https://github.com/hkustdial/awesome-data-agents | not read |

Named inside those sources, not looked at: Pneuma, Solo, Birdie, AutoDDG, LakeQA, DABstep.
From memory, unverified: Aurum, table union search, JOSIE, Starmie, Auctus, Data Polygamy
(the last two are NYU work on open urban data), Sherlock, Sato.

### What the field knows (from what was read)
- The formulations are settled: keyword, natural-language and query-by-table search; joinable and unionable tables; goal-oriented variants (Freire §3).
- An agent that reasons over metadata beats single-pass retrieval for picking sources: 88.63% F1 on KramaBench data selection, 10.73 points over the strongest baseline. Interleaving selection with partial query execution adds 4.8 F1 points and 5.3 points of end-to-end accuracy on runtime-dependent tasks (Metadata Reasoner, abstract).
- Search is a bottleneck only when the lake is large. It is a major limit on LakeQA and less so on the smaller KramaBench; data analysis is the consistent bottleneck and planning less so (SANA, abstract). KramaBench's best system reaches 55% end to end and 62% with perfect retrieval.
- Per-column descriptions alone barely help an agent: +0.3 points on hard questions, against +52.9 for full domain documentation. Cross-table logic is what moves accuracy (Context Layer paper; one benchmark, one model).
- Grounding hints cut an agent's exploratory queries by more than 20% (agent-first paper, excerpt).
- On generated enterprise data estates, one retrieved document raises accuracy by 9 to 17 points over schema-only prompting, and multi-step agentic search adds another 12 to 20 (SynthCorp, excerpt).
- Generated descriptions of the data files matter to a data-science agent: without them DS-STAR's accuracy on hard DABStep tasks falls to 26.98% (DS-STAR blog).
- Table profiles built on an explicit ontology of column concepts support retrieval without task-specific training (Saturn; its own claim, experiments not read).

### What the field lists as open
- Freire §3.4: the semantics of numeric columns (this matters for numeric join keys); transitive joins over many tables; scale; hallucination; context limits; retrieval results that cannot be explained.
- Freire §5.1: metadata enrichment to improve join and union search; one pipeline that combines type annotation, relation extraction and matching; hybrids of LLMs with sketches and indexes; explainable discovery.
- Freire §5.4: agentic systems that combine efficient algorithms with LLM reasoning; cost; evaluations that analyze specific hard cases, not only F1.
- Context Layer §3.3, §4: how to get the signals that decide which data modeling to do; agentic retrieval beyond keyword search; moving knowledge from one person's notes to organization-wide fact.
- Agent-first paper §4: what metadata agents should store, how, and how to keep it current.
- SANA: telling apart failures of search, planning, analysis and the agent's stopping policy.

### Only ours (so far)
- The vocabulary and the map above.
- How any of it behaves on NYC Open Data. This is not untouched ground: the position paper's authors are at NYU and use NYC examples in it. Their earlier discovery systems on NYC urban data are unverified.

### Field's unknown or only ours?
Not answerable yet. No question is pinned, so there is nothing to check against the open list.

## Why this is more than a toy (*proposed*, to be argued)
Agents that query data act on whatever table they find and whatever they think a column
means. Where the semantics are unwritten, discovery decides whether the answer is right. A
non-toy test needs a catalog large enough that search is a real bottleneck, semantics that
cross tables, and gold answers that execute.

## Risks
- **Method looking for a problem.** "Semantic discovery" names a capability. It is not yet clear who it serves or what the task is. Fix by choosing objects 1 and 3 first.
- **Crowded field, rediscovery.** A mature database research line, plus four agent papers from 2026 found in one search. The question must be narrower than "agents can discover semantics".
- **Scale.** On a small pinned slice (three datasets) discovery may not be the bottleneck at all (SANA). Slice size is a design choice, not a detail.
- **Cost.** LLM profiling over many tables (Freire §5.4).
- **Gold semantics.** Reading B needs a hand-curated layer to score against, which is the same labor Idea 1 needs.

## Phase 0 gate
- [ ] Reading picked: A, B, or both in one loop
- [ ] Who it serves is picked
- [ ] 3–5 worked cases on real NYC pulls where discovery fails (evidence for object 2)
- [ ] Freire et al. read in full; prior-work check against the pinned question
