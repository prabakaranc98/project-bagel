# References and benchmark guide

Last updated: 2026-12-06. This file says what each benchmark and source is, what we can learn
from it, and how far we have actually read it.

**Read status** appears on every entry:
*read* (whole thing), *read in part* (sections named), *abstract only*, *listing only*
(a repository description or a search summary), *from memory* (not looked at this time).
Nothing here has been run.

## 1. Benchmarks we need to understand well

### 1.1 data-eng-bench — proposed first environment
Snowflake Labs with Bespoke Labs. https://github.com/Snowflake-Labs/data-eng-bench ·
Apache-2.0 · *read in part: README, blog post, two task statements, one runner config, the
file listing. Solutions and tests deliberately not opened.*

- **What it is.** One retail warehouse in a single DuckDB file of about 489 MB: 579 source tables, 19 schemas, about 8,000 columns (publisher's figures). It ships a dbt project with 1,526 staging, 41 intermediate and 786 mart SQL files (our count from the listing). Source folders include sap, sfdc, wms, pos, procurement and inventory.
- **What a task looks like.** A ticket in plain language with an objective, background, file paths and the required output columns. A sealed sandbox. A hidden check. A reference solution. There are 103 tasks: 65 analytics, 16 fixes, 9 dimensional modeling and snapshots, 13 data engineering.
- **How it is scored.** A test suite builds the agent's models and compares the resulting tables with a reference, using 10 to 50 assertions per task. A task counts only if every assertion passes. The share of assertions passed is reported as well.
- **How it runs.** Through the Harbor runner, one config file per agent. The default is 3 attempts per task and 4 tasks at once. Each task asks for 2 CPUs, 8 GB of memory and 10 GB of storage, with a 3-hour limit. The agent's web tools are switched off during a run.
- **How we could hand an agent a brain.** Every task image starts from one shared base image. A base image with a brain folder added would reach every task with no task edited. Not tested.
- **What it teaches us.** Cost belongs beside accuracy. One shared warehouse makes a brain reusable across tasks. A hidden check keeps scoring honest.
- **What to check before trusting it.**
  - *How much the ticket already tells the agent.* In the two statements we read, the output columns are given exactly, and one statement names its source table. If most tickets do this, finding the right table is not the hard part here, and a brain can only help through meaning and rules.
  - *Who measured.* The published results come from Snowflake, and Snowflake's own agent ranks first.
  - *The data.* Whether it is synthetic, and whether it holds personal data, is not checked.
  - *Exposure.* It is public. Its files carry a marker asking that they not be used for training.

### 1.2 ADE-bench — the one we first had in mind
dbt Labs with Benn Stancil. https://github.com/dbt-labs/ade-bench · Apache-2.0 · *read in
part: README, the design post, the file listing.*

- **What it is.** Ten dbt projects of 2 to 57 models each on shared DuckDB databases, with 65 tasks: fix a bug, update a model, refactor, answer an analytical problem.
- **What a task looks like.** A `task.yaml` with one required prompt and optional harder variants that give less detail, a setup script that can break something on purpose, and solution tables.
- **How it is scored.** dbt tests. For each solution table it generates an existence test and an equality test. All tests must pass.
- **How we hand an agent a brain.** It has this built in. A *plugin set* is a named bundle of skills, tool servers and allowed tools applied to a run, with `none` as the baseline. Agent instruction files can also be set per run.
- **What it teaches us.**
  - *Ticket detail is a variable.* Prompt variants let us test a brain against vague tickets, where it should matter most.
  - *Prove a task is solvable.* A "sage" agent just runs the reference solution, and every test must pass.
  - *Its authors name context as the lever.* They write that the biggest gains come from context, and that a sandbox benchmark cannot fully test this.
- **What to check.** Projects are small, so search is not stressed. Its tool-server plugin set works on Snowflake only, because DuckDB does not allow several connections at once. A brain delivered as files avoids that limit.

### 1.3 SynthCorp — the closest picture of a "foundry" estate
Google (Zhang, Garg, Lai, Zhen, Sharma, Pan, Lin, Halevy). https://arxiv.org/abs/2611.14765 ·
*abstract and excerpts. Not released.*

- **What it is.** A generator of enterprise data estates: relational databases, a document store and an incomplete catalog, produced by simulating business events. First set: 7 estates of up to 1K tables, 256 analytics tasks, 5 domains.
- **Why it matters to us.** It already compares context settings across three model tiers. One retrieved document adds 9 to 17 points over schema only, and multi-step agentic search adds 12 to 20 more. That is our idea 1 comparison, on synthetic data.
- **What it teaches us.** Put rules in documents so they cannot be guessed from data. Leave stale copies beside the trusted table. Derive the reference answers from a log of how the data was made.
- **What it does not cover.** A built semantic layer or ontology as a setting, and data-engineering tasks. Read it in full before we pin our question.

### 1.4 KramaBench — discovery and data science over files
MIT. https://github.com/mitdbg/Kramabench · no license listed · *abstract only.*

- 104 tasks over 1,700 files from 24 sources in 6 domains. It scores the end result and also the pipeline design and its steps.
- The best system reaches 55% end to end, and 62% when given perfect retrieval. So finding the data is only part of the difficulty.
- DS-STAR, Google's data-science agent, was scored on this, on DABstep and on DA-Code.

### 1.5 DAB — one question across several database systems
UC Berkeley. https://github.com/ucbepic/DataAgentBench · no license listed · *README and
abstract.*

- Questions that need PostgreSQL, MongoDB, SQLite and DuckDB together, with join keys that do not match cleanly. The paper reports 104 queries and a best score of 57%; the README still lists 54 queries.
- **What it teaches us.** Its leaderboard states, per entry, whether a tuned prompt and a hints file were used, and footnotes entries that gave the agent task-specific tools. Declaring what the agent was given is a reporting rule we should copy.

### 1.6 Others, in one line each
| Benchmark | What it adds | Read status |
|---|---|---|
| DABstep (Adyen) | 450 payment-analysis questions with domain documentation, and 10 development questions with answers; used by the Context Layer paper and by DS-STAR | Used 2026-12-08: data and the scorer downloaded and read; the dataset card's licence field read. Of the questions, only the 36 for development were read. Harbor's adapter for it: README and templates read, code read in part. MotherDuck's open project for it: README read; its inferred answers are used by our judge and were not read by us |
| DiscoveryBench (Allen Institute for AI) | Scores the search for and checking of hypotheses in datasets; a hypothesis is a context, variables and a relation | Abstract and review excerpts |
| InsightBench (ServiceNow) | Business analytics end to end: ask questions, interpret, summarize insights | Abstract excerpt |
| AssetOpsBench (IBM) | Agents for plant asset maintenance over sensor data, failure modes and work orders; 141 scenarios | Abstract and README excerpt |
| SALT-KG (SAP) | Real ERP sales-order tables linked to a graph of field meanings and business objects | Abstract only |
| Spider 2.0 | Enterprise text-to-SQL; 68 dbt tasks on DuckDB | Site excerpt |
| DAComp | Data engineering plus open-ended analysis, 210 tasks | Abstract only |
| ELT-Bench | 100 pipelines needing Airbyte, dbt and Snowflake | Abstract only |
| DataSpace, CoDA-Bench | Evidence scattered across file types and large file trees | Abstract only |
| dbt-llm-sl-bench | Semantic layer against text-to-SQL on 11 questions; near ceiling | Blog summary |

Full rows with links are in `../_commons/catalog/benchmarks.md`.

## 2. What the benchmarks teach us about building a harness

1. **A task has three sealed parts:** a statement, a sandbox and a hidden check. A reference solution proves the task can be solved.
2. **Run each setting at least three times.** Report the average pass rate and the share that passes every time.
3. **Declare what the agent was given.** Name the context, the prompt and any tools, as DAB and ADE-bench do.
4. **Close the web during a run.** Otherwise an agent can look up the answers.
5. **Treat ticket detail as a variable.** A brain should matter more when the ticket says less.
6. **Report cost beside accuracy.** Tokens, dollars and the number of exploratory queries.
7. **Prefer one shared environment.** A brain built once can then be tested on every task.
8. **Mark our own test data** so it can be kept out of training sets.

## 3. Open-source projects already in this space

Found on 2026-12-06 with the built-in web search, then checked against each repository's
public listing.

| Project | What it says it does | License | Read status |
|---|---|---|---|
| [ktx](https://github.com/Kaelio/ktx) (Kaelio) | A "self-improving context layer" for data agents. It samples tables, detects joinable columns, builds a semantic layer with a join graph, ingests wiki content, flags contradictions for review, and serves agents through a command line and a tool server. Read-only by design. Works with DuckDB and dbt | Apache-2.0 | README, first part |
| [Wren AI](https://github.com/Canner/WrenAI) (Canner) | An open context layer and semantic engine for agents, with its own modeling language covering models, relationships, metrics and access rules | Not stated in the listing | Listing only |
| [nao](https://github.com/getnao/nao) (nao Labs) | A framework for analytics agents with a context builder, optional MetricFlow layer, and a test folder of questions with expected SQL | Not stated in the listing | Listing only |
| [context-ontology-accelerator](https://github.com/aws/context-ontology-accelerator) (AWS) | An ontology-based semantic context layer for agents | Apache-2.0 | Listing only |
| Agents Schema (dbt Labs) and Fivetran's [Context Layer](https://fivetran.com/docs/context-layer) | A standard that makes one warehouse schema the shared context for agents; in public preview | Not checked | Search summary only |

**Projects that model actions as well as meaning.** Found on 2026-12-06 for [FRAMING.md](FRAMING.md) section 11.

| Project | What it says it does | Read status |
|---|---|---|
| Palantir Foundry Ontology. https://palantir.com/docs/foundry/ontology/overview/ | Semantic elements (objects, properties, links) and kinetic elements (actions, functions, dynamic security); a language, an engine and a toolchain. Closed | Search summary of the documentation only |
| Semantica | An open-source layer that ingests enterprise data and builds a context graph; one write-up says it models objects, relationships, rules and actions | Search summary only |
| NVIDIA Auto Ontology | A semantic, graph-based layer over relational sources, with a tool server. No actions, in what the summary shows | Search summary only |
| ibl.ai Agentic Ontology | A self-hosted layer serving databases and other systems to agents, with roles, named operations and an audit trail | Search summary of the vendor's own post |
| Open Ontology SDK | One developer's early project to bring ontology-driven orchestration to open source | Search summary only |

**What this means for us.**

- **Building and serving a brain is not new.** At least four open-source projects do it, and ktx is close to our whole idea for analytics.
- **What we have not seen in them, in what we read:**
  - an independent test on public benchmarks with held-out tasks and cost;
  - evidence and a runnable test attached to every statement;
  - data-engineering work, since ktx is read-only;
  - discovery beyond finding and defining, meaning explaining, predicting and exploring.
- **Decided since:** we build our own setup. These projects are comparisons at most, never dependencies.
- **Why build anyway:** our definition is wider (constraints, dynamics, engineering and inquiry) and every statement is tested. That reasoning is a claim to validate, not a result.
- **Unread parts could change this.** Reading the ktx repository and documentation is the first item in the reading order below.

## 4. Papers and position statements

| Source | What we take from it | Read status |
|---|---|---|
| Freire et al., *Large Language Models for Data Discovery and Integration: Challenges and Opportunities*, IEEE Data Engineering Bulletin 49, 2025. https://par.nsf.gov/servlets/purl/10656713 | The settled forms of dataset discovery, and the open list: numeric columns, joins across many tables, cost, explainable results | Read in part: abstract, §3 intro, §3.3–3.4, §5.1, §5.4 |
| Liu et al., *Supporting Our AI Overlords: Redesigning Data Systems to be Agent-First*, CIDR 2026. https://arxiv.org/abs/2509.00997 | Agents explore heavily before solving; hints cut that by more than 20%; what agents should store is open | Excerpts |
| Döhmen, Matson, Tigani, *Towards a Context Layer for Self-Improving Data Agents*, 2026. https://bauplanlabs.github.io/SAO-workshop/papers/73.pdf | Context as "a discovery problem rather than a definition problem"; per-column notes add little, logic across tables adds a lot | Pages 1–3 of 5 |
| Zhang et al., *An Agentic Approach to Metadata Reasoning*. https://arxiv.org/abs/2604.20144 | An agent that reasons over metadata picks sources better than one retrieval call | Abstract only |
| Wijaya et al., *SANA: What Matters for QA Agents over Massive Data Lakes?* https://arxiv.org/abs/2606.13904 | How to tell search, planning, analysis and stopping failures apart; search limits results only on large lakes | Abstract only |
| Wu et al., *Saturn: Agentic Natural Language-Driven Tabular Data Discovery*, PVLDB 20(3), 2026. https://www.vldb.org/pvldb/vol20/p811-li.pdf | An ontology of column concepts built by agents, used to profile tables for search | Pages 1–3 of 15 |
| Nam et al., *DS-STAR*. https://arxiv.org/abs/2509.21825 | A plan, code, verify loop for data science; generated file descriptions matter | Research-blog summary |
| Majumder et al., *Position: Data-driven Discovery with Large Generative Models*, ICML 2024. https://arxiv.org/abs/2402.13610 | The position statement behind hypothesis-driven discovery | Existence checked; not read |
| Farid and Shafiee, *LLM-Based Agentic AI in Manufacturing: A Scoping Review*, preprint 2026. https://www.preprints.org/manuscript/202610.2479 | "Shared manufacturing data and benchmarks" is its first research priority; 92 of 164 studies used synthetic or author-built data | Abstract and §7.2 |
| *Automatic Metadata Extraction for Text-to-SQL*. https://arxiv.org/abs/2505.19988 | Metadata from profiling alone already helps text-to-SQL | Abstract excerpt |

| Gupta and Garg, *AI's trillion-dollar opportunity: Context graphs*, Foundation Capital, December 2025. https://ashugarg.substack.com/p/ais-trillion-dollar-opportunity-context | Decision traces: systems record what changed and rarely why. A critique: fidelity is the hard part, not storage | Search summary only |
| Pang and Sayama, *Business World Model*. https://arxiv.org/pdf/2606.10044 | A world model for organizations in which agents test actions and estimate effects under constraints | Search summary only |
| *From Business Events to Auditable Decisions: Ontology-Governed Graph Simulation*. https://arxiv.org/pdf/2604.08603 | Event-driven simulation over an enterprise ontology | Search summary only |
| CascadeBench study. https://arxiv.org/html/2605.12178v1 | Enterprise world models trained offline degrade when configurations shift; proposes "discovery agents" that recover dynamics at run time | Search summary only |
| boringdata, *Boring Semantic Layer*. https://github.com/boringdata/boring-semantic-layer (MIT). Posts: https://juhache.substack.com/p/boring-semantic-layer-mcp and https://juhache.substack.com/p/building-a-boring-chat-bi-agent | A light semantic layer on Ibis with an MCP server and an agent: `list_models`, `get_model`, `get_time_range`, `query_model`, `get_documentation`. No raw SQL. No accuracy numbers given | README and two posts read, 2026-12-08, through a reader |
| *Harbor Adapters and Harbor-Index*. https://arxiv.org/abs/2609.04298, and https://github.com/harbor-framework/harbor (Apache-2.0) | The runner behind data-eng-bench. A task format, 85 adapters, a trajectory format, skills for handing context to an agent, custom agents | Abstract; README; six documentation pages; file listing |
| Zhang et al., *Agentic Context Engineering*, ICLR 2026. https://arxiv.org/abs/2510.04618 | Contexts grown by small structured updates; "context collapse" when a model rewrites the whole context | Search summary only |
| Graphiti, the temporal graph library from Zep. https://github.com/getzep/graphiti | Contradicted facts are invalidated with timestamps and kept; two timelines per fact | Search summary only |
| *LongMemEval* (https://arxiv.org/pdf/2410.10813), Memora, and *MEME* (https://arxiv.org/html/2605.12477) | Benchmarks for memory that updates, for chat assistants. MEME tests dependent facts after an update | Search summary only |
| Slite, *What is a Company Brain?* https://slite.com/learn/company-brain | Where the term came from; what a company brain must do | Article, in part |
| Vectorize, *How to Build a Company Brain for AI Agents*. https://vectorize.io/articles/how-to-build-company-brain | Four layers: ingestion, consolidation, retrieval, action; quotes Colrows on a typed, versioned semantic graph | Article, in part |

**Position on where analytics is going.** Read on 2026-12-08 for the talk.

| Source | What we take from it | Read status |
|---|---|---|
| Shankar, *What Happens to Data Analytics After AGI?*, Full Stack Data Lab, 30 November 2026. https://fsdatalab.github.io/blog/analytics-after-agi/ | Three steps in which agents execute, then decide, then direct. The line between a semantic layer (deterministic, compiles to SQL) and a context layer (informal knowledge and skills). Testing the jobs that build the context layer is named an open problem. Notes are in [presentation/references.md](presentation/references.md) | Read in full. Its 32 cited sources are not read |

**Semantic layers for agents on dbt projects.** Read on 2026-12-09, after asking whether dbt recommends a layer for ADE-bench. None of the three is independent: dbt Labs wrote two, and a Fivetran employee wrote the third. None tests a layer on ADE-bench itself.

| Source | What we take from it | Read status |
|---|---|---|
| Kohlleffel, *What a dbt project is worth to an AI agent*, Fivetran, 24 September 2026. https://www.fivetran.com/blog/what-a-dbt-project-is-worth-to-an-agent | Five interfaces to one dbt project, 25 join questions and 10 "why" questions on 4 demo retail tables, Haiku 4.5 and Opus 5, 3 runs each. "The Semantic Layer was the only interface that brought both models to 0 wrong answers." With the docs available but not required, Haiku "consulted the documentation only 0.09 times per run"; required, it made 0 errors. The Semantic Layer could not fix a reasoning error on "why" questions. Not ADE-bench | Read in part, through the fetch tool's extraction; the cost charts were not extracted; quotes not checked by eye |
| Ganz and Perigaud, *Semantic Layer vs. Text-to-SQL: 2026 Benchmark Update*, dbt Labs, 7 April 2026. https://docs.getdbt.com/blog/semantic-layer-vs-text-to-sql-2026 | 11 questions × 20 runs. After 3 dbt models were added: Semantic Layer 98.2% (Sonnet 4.6) and 100% (GPT-5.3 Codex), against 90.0% and 84.1% for text-to-SQL. On the original schema both were lower, and questions needing many entity hops scored 0% through MetricFlow. The layer says it cannot answer rather than returning wrong data | Read in part, through the fetch tool's extraction; quotes not checked by eye |
| Ganz, *What data agent benchmarks do and don't tell us*, dbt Roundup, 17 May 2026. https://roundup.getdbt.com/p/what-data-agent-benchmarks-do-and | ADE-bench "is not an iterated game - it's a series of disconnected tasks." "Organizational context and memories improve their output, but we don't have any great mechanisms for tracking them." No recommendation to build a layer for ADE-bench | Read in part, through the fetch tool's extraction |
| dbt Labs, *Building a better data agent benchmark* (ADE-bench write-up). https://docs.getdbt.com/blog/building-a-better-data-agent-benchmark | The biggest gains "were unlikely to come from better models, but from more context". A sandboxed benchmark "will always be incomplete" without business context; teams should run it on their own project and context | Read in part (saved copy, 2026-12-06) |

**How data agents at companies use a layer.** Read on 2026-12-09 for the talk's "who uses what" slide. Every page went through a fetch tool's extraction, so every row is read in part, and quotes are to be checked on the live page before they are quoted. Full table: the talk's source notes.

| Source | What we take from it | Read status |
|---|---|---|
| OpenAI, *Inside our in-house data agent*, 29 Jan 2026. https://openai.com/index/inside-our-in-house-data-agent/ | Metadata, lineage, curated descriptions, Codex-derived table definitions, docs with metric definitions, memory; a daily offline pipeline; retrieval, then SQL | Read in part (an earlier full read is recorded above) |
| Anthropic, *How Anthropic enables self-service data analytics with Claude*, 3 Jun 2026. https://claude.com/blog/how-anthropic-enables-self-service-data-analytics-with-claude | Semantic layer as "the mandatory default path"; skills in one repo with CI; an agent opens PRs every few hours; ~95% fell to ~65% in a month without upkeep | Read in part |
| Analytics at Meta, *Inside Meta's home-grown AI analytics agent*, 30 Mar 2026. https://medium.com/@AnalyticsAtMeta/inside-metas-home-grown-ai-analytics-agent-4ea6779acfb3 | Query history processed by offline LLMs; Cookbooks linking semantic models, metric definitions and examples; memories from feedback | Read in part, through Medium's feed (the page returned 403) |
| Meta Engineering, agents for warehouse data access, 13 Aug 2025. https://engineering.fb.com/2025/08/13/data-infrastructure/agentic-solution-for-warehouse-data-access/ | Data-access requests, not analytics | Read in part |
| Ramp, *Meet Ramp Research*. https://engineering.ramp.com/post/meet-ramp-research | Domain owners' docs in a file system; "update context, run tests, and confirm improvements" | Read in part; date from a search listing |
| Replit, data connectors, 19 Nov 2025. https://replit.com/blog/data-connectors | No published semantic layer; the agent explores the schema | Read in part |
| Hex docs, Threads and Context Sync. https://learn.hex.tech/docs/explore-data/threads | "Heavily prioritizes semantic models and endorsed data sources"; context synced from a repo | Read in part (product pages returned 429) |
| Databricks, Genie knowledge store. https://docs.databricks.com/en/genie/knowledge-store | Keys "automatically saved as join relationships"; trusted assets; suggestions mined from feedback | Read in part |
| Snowflake, semantic views and verified query repository. https://docs.snowflake.com/en/user-guide/views-semantic/overview | Semantic view plus verified queries; Autopilot drafts | Read in part |
| Omni, *Improving AI quality with context*, 25 Feb 2026. https://omni.co/blog/improving-ai-quality-with-context | Semantic layer plus AI context at four levels; edits guided by usage | Read in part |

**Context in a streaming data stack.** Read on 2026-12-09 for one slide that marks our two layers on a vendor's architecture. A vendor explainer, not evidence for our claims.

| Source | What we take from it | Read status |
|---|---|---|
| Aquino and Scapicchio, *What is a streamhouse?*, IBM Think, 22 October 2026. https://www.ibm.com/think/topics/streamhouse | A data flow from sources through processing to "Add business context" and then to "AI agents, applications, dashboards and reports". Metadata describes "origin, ownership, meaning and permitted uses"; "consistent business definitions" travel with the data. We read the metadata as our context layer and the definitions as our semantic layer; the page never says "semantic layer". Its figure labels "MCP, API, SQL"; its text does not mention MCP. Streaming freshness is outside what our benchmarks test | Read in full through a fetch tool; the figure seen as an image |

**Neuro-symbolic systems, kept for the ontology direction.** Read on 2026-12-10, for later design work on an ontology-centred brain (DECISIONS 2026-12-10). None is about data analytics or semantic layers.

| Source | What we take from it | Read status |
|---|---|---|
| An, C., Bayless, S., Cook, B., et al. (30 authors; Amazon Web Services, with UCL, Toronto and Queen Mary). *A Neurosymbolic Approach to Natural Language Formalization and Verification*. arXiv 2511.09008; v1 12 Nov 2025, v2 13 Jul 2026. https://arxiv.org/abs/2511.09008 | Automated Reasoning checks (ARc). Offline, LLMs turn a natural-language policy into a policy model in SMT-LIB, with typed variables. People vet it by linting, inspection and tests. At answer time, k LLMs translate the answer and an SMT solver checks it; agreement among the translations gives a confidence score. It trades recall for soundness: "false approvals are far more costly than false rejections". Abstract: "exceeds 99% soundness". On ConditionalQA-logic, precision 94.4 and recall 14.9 (from the summarized part). Close to our design: discover once and check on every task; a formal model that refuses what it cannot cover. No ontology, SQL or agents in the text read | Read in part through a fetch tool: abstract, sections 1–3 and the start of 4. The rest only through the tool's summary. The PDF did not extract |
| Freitas, A., Valentino, M., and Carvalho, D. S. *Neuro-Symbolic Natural Language Processing*. Tutorial, EMNLP 2025, 8 November 2025, Suzhou. https://neuro-symbolic-ai.net/talks-and-tutorials/2025-emnlp-neuro-symbolic-nlp/ | The landing page only: title, presenters, venue, and a link to 181 slides | Landing page read. Slide text read in full on 2026-12-10, from a local text extraction of the 14 MB PDF; figures not seen. Summary in `field-study/01-neuro-symbolic.md`, section 2 |
| Neuro-Symbolic AI Group (Idiap Research Institute and The University of Manchester). Talks and tutorials. https://neuro-symbolic-ai.net/talks-and-tutorials/ | An index of the group's material. For us: "Autoformalization & Mathematical Reasoning" (EMNLP 2026 tutorial); "Biomedical knowledge graphs meet language models" ([BC]² 2025); "Formal Semantic Controls over Language Models" (LREC-COLING 2024); "Agentic Reasoning: Principles, Limits and the Role of Formal Methods" (20 Nov 2026); "Controlling Agentic Reasoning" (27 May 2026). No page names ontologies | Index read in full; the items listing only |

**Field study, 2026-12-10: ontologies, neuro-symbolic AI, autoformalization and verification, reasoning, evals, trust, and applications.**

We studied the field on its own terms, not from our project's point of view. There are five notes, each with a full table of sources and their read status:
- [01 neuro-symbolic AI](field-study/01-neuro-symbolic.md), 65 sources;
- [02 ontologies and knowledge graphs](field-study/02-ontologies-knowledge-graphs.md), 45;
- [03 autoformalization and verification](field-study/03-autoformalization-verification.md), 45;
- [04 reasoning, evals and trust](field-study/04-reasoning-evals-trust.md), 40;
- [05 applications](field-study/05-applications.md), 100.

The synthesis is [field-study/MAP.md](field-study/MAP.md). Those tables belong to this reference list. Most entries are abstract only, and quotes came through a fetch tool that summarises pages, so the citation verifier checks them before any is published.

The key sources:

| Source | What we take from it | Read status |
|---|---|---|
| Kautz, *The Third AI Summer*, AI Magazine 43(1), 2022. https://ojs.aaai.org/index.php/aimagazine/article/view/19122 | Six designs for neuro-symbolic systems | Read in part |
| Garcez and Lamb, *Neurosymbolic AI: The 3rd Wave*, AI Review 56, 2023. https://arxiv.org/abs/2012.05876 | Types 1–6; three challenges, among them sound knowledge extraction at scale | Read in part |
| Marra et al., *From Statistical Relational to Neurosymbolic AI: a Survey*, AIJ 328, 2024. https://arxiv.org/abs/2108.11451 | Seven dimensions for describing neuro-symbolic systems | Abstract only |
| Hamilton et al., *Is Neuro-Symbolic AI Meeting its Promise in NLP?*, Semantic Web, 2022. https://arxiv.org/abs/2202.12205 | Critical review: of the designs reviewed, logic compiled into the network met the most stated goals | Abstract only |
| Yang et al., *Neuro-Symbolic AI: Towards Improving the Reasoning Abilities of LLMs*, IJCAI 2025. https://arxiv.org/abs/2508.13678 | Survey for the LLM era: Symbolic→LLM, LLM→Symbolic, LLM+Symbolic | Abstract only |
| Freitas, Valentino, Carvalho, *Neuro-Symbolic NLP*, EMNLP 2025 tutorial (181 slides) | Outline, classification and open problems: real-world autoformalization, material plus formal reasoning, evaluation beyond gold standards | Slide text read in full, from a local text extraction; figures not seen |
| Hogan, Dong, Vrandečić, Weikum, *LLMs, Knowledge Graphs and Search Engines: A Crossroads*, 2025. https://arxiv.org/abs/2501.06699 | Where each technology is strong; filling gaps in knowledge graphs without polluting them | Read in part |
| Pan, Razniewski, Kalo et al., *LLMs and KGs: Opportunities and Challenges*, 2023. https://arxiv.org/abs/2308.06374 | Open: disambiguation, long tail, provenance; unifying knowledge editing with retrieval | Read in part |
| Allen, Stork, Groth, *Knowledge Engineering using LLMs*, 2023. https://arxiv.org/abs/2310.00637 | "How do we evaluate knowledge systems with LLM components?" | Read in part |
| Hogan, *The Semantic Web: Two Decades On*, Semantic Web 11(1), 2020. https://semantic-web-journal.net/content/semantic-web-two-decades-0 | What was adopted, what failed, and why | Read in part |
| Neuhaus and Hastings, *The Illusionary Goal of Automating Ontology Development*, FOIS 2024 | Ontology work is building consensus, which LLMs cannot automate | Read in part |
| Dalrymple, Bengio, Russell, Tegmark et al., *Towards Guaranteed Safe AI*, 2024. https://arxiv.org/abs/2405.06624 | World model, safety specification, verifier; compositional verification without compositional specifications | Read in part |
| Yang, Poesia, He et al., *Formal Mathematical Reasoning: A New Frontier in AI*, 2024. https://arxiv.org/abs/2412.16075 | Open: scaling autoformalization; automatic metrics for its faithfulness | Read in part |
| Lahiri, *Intent Formalization: A Grand Challenge*, 2026. https://arxiv.org/abs/2603.17150 | "No oracle for specification correctness other than the user" | Abstract only |
| *Beyond Compilation*, 2026. https://arxiv.org/abs/2606.31002 | 87.2% of Lean statements compile; 57.7% are judged faithful | Abstract only |
| Kapoor et al., *AI Agents That Matter*, 2024. https://arxiv.org/abs/2407.01502 | Accuracy-only evaluation, cost, and weak holdouts | Abstract only |
| Zhu et al., *Agentic Benchmark Checklist*, 2025. https://arxiv.org/abs/2507.02825 | Flaws in a benchmark's setup misstate agent performance by up to 100% relative | Abstract only |
| Kambhampati et al., *LLMs Can't Plan, But Can Help Planning in LLM-Modulo Frameworks*, ICML 2024. https://arxiv.org/abs/2402.01817 | LLMs need external verifiers in a two-way loop | Abstract only |
| Korbak et al., *Chain of Thought Monitorability*, 2025. https://arxiv.org/abs/2507.11473 | "A new and fragile opportunity" for safety | Abstract only |
| Nasr, Carlini, Tramèr et al., *The Attacker Moves Second*, 2025. https://arxiv.org/abs/2510.09023 | Adaptive attacks bypass 12 recent defenses | Abstract only |
| Sequeda, Allemang, Jacob, *A Benchmark to Understand the Role of Knowledge Graphs on LLM Accuracy for Question Answering on Enterprise SQL Databases*, 2023. https://arxiv.org/abs/2311.07509; and Allemang and Sequeda, *Ontologies to the Rescue!*, 2024. https://arxiv.org/abs/2405.11706 | GPT-4: 16% on SQL, 54% over a knowledge graph, 72% with an ontology check and repair (their own benchmark) | Abstract only |
| Colelough and Regli, *Neuro-Symbolic AI in 2024: A Systematic Review*, 2025. https://arxiv.org/abs/2501.05435 | Explainability, trust and meta-cognition are under-explored | Abstract only |
| Dantas, Cordeiro, Nowroozi, Tihanyi, *Toward Safe LLM Agents: Specification, Verification, and Enforcement*, 2026. https://arxiv.org/abs/2608.14590 | "Specification is the bottleneck": 24.8–34.2% of NL-to-PDDL translations are semantically correct | Abstract only |

**Agent harnesses.** Read on 2026-12-06 for the lean agent kit ([DESIGN.md](DESIGN.md) section 18).

| Source | What we take from it | Read status |
|---|---|---|
| Zeng et al., *Freehand: The Bitter Lesson Comes to Agent Harnesses*, Microsoft Research, 2026. https://arxiv.org/abs/2612.02442, and https://github.com/microsoft/FreeHand (MIT) | A harness reduced to a prompt of about 200 words, one `bash` tool and a context the model prunes itself, with a meter for context, cost and time. Its authors report the highest score at the lowest cost in 11 settings with frontier models, and the reverse order with three smaller models. It has no sandbox. It ships a Harbor integration | README in full; repository file listing. Paper not read. Numbers not checked by us |
| LangChain, *Deep Agents overview*. https://docs.langchain.com/oss/python/deepagents/harness | The pattern our words come from: tools, a virtual file system with backends, skills on demand, memory from `AGENTS.md`, summarization and offloading, subagents through a `task` tool, and a planning tool that became opt-in in version 0.7 | Page read in part |
| Microsoft Agent Framework, harness. https://learn.microsoft.com/agent-framework/agents/harness | A second Microsoft harness with shell and file access, approval flows and context management | Search summary only |
| Agrawal et al., *GEPA: Reflective Prompt Evolution*. https://arxiv.org/abs/2507.19457 | Prompts improved by a model that reads traces and feedback, with candidates kept when each is best on some task | From our own notes. Paper not read for this project |

How others define "company brain", "context layer" and related words is in [BRAIN.md](BRAIN.md)
section 3. Tools for representing a brain, with read status, are in [FRAMING.md](FRAMING.md)
section 7.

## 5. Reading order

1. **The ktx repository and documentation.** Does it attach evidence and tests? How does it judge itself?
2. **SynthCorp in full.** What are its four context settings, and what is left for us?
3. **Twenty more data-eng-bench task statements.** How much does a ticket give away?
4. **The Context Layer paper, pages 4–5.** Its open problems in full.
5. **Freire et al. in full.**
6. **The Majumder position paper.** Before any work on open discovery.

## Sources for the web searches used on 2026-12-06
- [Kaelio/ktx](https://github.com/Kaelio/ktx) and its [launch page](https://www.ycombinator.com/launches/QYZ-kaelio-open-source-context-layer-for-data-agents)
- [Canner/WrenAI](https://github.com/Canner/WrenAI/wiki)
- [getnao/nao](https://github.com/getnao/nao)
- [aws/context-ontology-accelerator](https://github.com/aws/context-ontology-accelerator)
- [Fivetran Context Layer](https://fivetran.com/docs/context-layer)

- [microsoft/FreeHand](https://github.com/microsoft/FreeHand), with search results from [ai-tldr.dev](https://ai-tldr.dev/releases/microsoft-freehand-agent-harness/) and [emergent.sh](https://emergent.sh/news/microsoft-freehand-agent-harness-cuts-cost-49)
- [Deep Agents harness page](https://docs.langchain.com/oss/python/deepagents/harness) and [langchain-ai/deepagents](https://github.com/langchain-ai/deepagents)
- [Microsoft Agent Framework harness](https://learn.microsoft.com/agent-framework/agents/harness)
- [What Happens to Data Analytics After AGI?](https://fsdatalab.github.io/blog/analytics-after-agi/), given to us as a reference on 2026-12-08
- [Palantir Ontology overview](https://palantir.com/docs/foundry/ontology/overview/) and [the Ontology system](https://palantir.com/docs/foundry/architecture-center/ontology-system/)
- [Semantica write-up](https://themenonlab.blog/blog/semantica-open-source-palantir-alternative-ai-agents), [ibl.ai post](https://ibl.ai/blog/palantir-ontology-alternative-self-hosted), [Open Ontology SDK post](https://levelup.gitconnected.com/why-im-building-an-open-ontology-sdk-and-what-palantir-got-right-about-ai-orchestration-b68830a6b41f)

Earlier sources in this file were retrieved the same day with Firecrawl, before we set the
rule to use the built-in web search only.
