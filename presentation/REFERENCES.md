# References for the talk

Each source carries its read status. Numbers are the source's own unless we say we checked them.

## Links added to the deck's reference slide, 2026-12-10

Since 2026-12-10 the reference slide lists author, title and link only. Read status stays here. These six links had
no row of their own; each status comes from the note named.

| Source | URL | Status | Recorded in |
|---|---|---|---|
| BEAVER | https://beaverbench.github.io/ | Read in part: paper (v2 and v3 HTML), README, site, collection page | `scout/benchmarks-evaluation.md`, row 11 |
| LiveSQLBench | https://livesqlbench.ai/ | Read in part: site and README | `scout/benchmarks-evaluation.md`, row 14 |
| TACO | https://huggingface.co/datasets/Akanezora/TACO-Benchmark | Read in part: paper (first 100,000 characters of the HTML) and dataset card; its data downloaded and used | `scout/benchmarks-evaluation.md`, row 30 |
| Cube, AI context layer | https://cube.dev/product/ai-context-layer | Read: product page and one article | `scout/industry-practice.md`, row 53 |
| dbt MetricFlow | https://github.com/dbt-labs/metricflow | Read: the announcement and the repository page. Also used: its validator runs in our gate | `scout/industry-practice.md`, row 16 |
| Open Knowledge Format (OKF) | https://github.com/open-knowledge-format/open-knowledge-format | Read in part: README, spec v0.2 and its Ossie use case | `DECISIONS.md`, 2026-12-09; `scout/unified-context-research-2026-12-09.md` |

## Status of every source cited in the deck

Read in full or in part means we read it ourselves. It does not mean anyone else checked it.

| # | Citation | URL | Main claim | Status |
|---|---|---|---|---|
| 1 | Shankar, S. (2026, November 30). What happens to data analytics after AGI? Full Stack Data Lab, Carnegie Mellon University | https://fsdatalab.github.io/blog/analytics-after-agi/ | Responsibility in analytics moves to agents in three shifts; a context layer extends a semantic layer; testing the jobs that build it is open | Read in full |
| 2 | Chang, C., Peng, C., Leder, J., Jiao, J., & Cherry, J. (2026, June 3). How Anthropic enables self-service data analytics with Claude. Anthropic | https://claude.com/resources/articles/how-anthropic-enables-self-service-data-analytics-with-claude | Accuracy in analytics is a context and verification problem; at most 21% without skills and above 95% with them, on the team's own evaluation | Read in part: the stack, the skills, the ablation, maintenance |
| 3 | Zeng, Z., et al. (2026). Freehand: The bitter lesson comes to agent harnesses. arXiv:2612.02442 | https://github.com/microsoft/FreeHand | A harness with a short prompt, one tool and a meter does best with frontier models and worse with smaller ones | README read; paper not read |
| 4 | Apache Ossie (incubating), formerly Open Semantic Interchange | https://ossie.apache.org/ | A vendor-neutral YAML specification for exchanging semantic model definitions | Search summary only. Not to be cited on a slide yet |
| 5 | Matson, J. (2026, June 8). The Surprising Truth About AI-Native Semantic Layers. MotherDuck | https://motherduck.com/blog/oops-maybe-we-do-need-semantic-layers/ | All 445 kept DABstep questions answered with a hierarchical semantic layer over raw tables, written by one model and served by a cheaper one. Tuned on the evaluated questions themselves | Read in full. A vendor's own result, not on the official leaderboard |
| 6 | Ye, Q. (2026). Which part of the context layer does the work? Separating semantic content from retrieval scaffolding in text-to-SQL agents. arXiv:2609.22259 | https://arxiv.org/abs/2609.22259 | A four-arm ablation on DABstep with four models: the semantic content raises hard-task accuracy most, and beats the same knowledge pasted into the prompt | Abstract only |
| 7 | Rumiantsau, M., & Fokeev, I. (2026). Semantic layers for reliable LLM-powered data analytics. arXiv:2604.25149 | https://arxiv.org/abs/2604.25149 | On 100 questions, a 4 KB hand-written document of measures and conventions adds 17 to 23 points for three frontier models, which are then indistinguishable | Abstract only |
| 8 | Li, G., et al. (2026). Data agents: agentic data systems. arXiv:2609.24137 | https://arxiv.org/abs/2609.24137 | A data agent system in six components, with open challenges | Abstract only |
| 9 | Prime Intellect, verifiers | https://github.com/PrimeIntellect-ai/verifiers | A library for environments to train and evaluate models; it loads Harbor tasks through `HarborTaskset` | README read; `docs/harbor.md` read in part |
| 10 | Snowflake Labs, data-eng-bench README | https://github.com/Snowflake-Labs/data-eng-bench | 103 tasks; a 30-task subset; a three-hour agent limit; a full sweep is dominated by token cost | Read in part. The launch post returned an error to us, so its cost table is known second-hand |
| 11 | Kim, H. J., Khoeurn, S., & Yoon, Y. J. (2026). A semantic-layer-mediated agent for natural language to SQL over heterogeneous enterprise databases. arXiv:2606.31041 | https://arxiv.org/abs/2606.31041 | The agent plans over a curated semantic layer in an intermediate form and a deterministic compiler writes the SQL; 94.15% on Spider 2.0-Snow | Abstract only |
| 12 | Ai, Y. (2026). Bounded semantic planning and deterministic compilation for reliable enterprise text-to-SQL. arXiv:2608.16663 | https://arxiv.org/abs/2608.16663 | A planner picks from governed options and code does joins, grain, SQL and checks; correct on every run for 37 of 38 questions against 21 for the baseline | Abstract only |
| 13 | Davletiyarov, B., Khan, J. A., & Bartolini, A. (2026). Symbolic separation. arXiv:2609.17107 | https://arxiv.org/abs/2609.17107 | An agent may act on data only through an ontology-constrained graph with validation before execution; task success from 43% to 86% | Abstract only |
| 14 | Tuan, T. L., & Sanyal, A. (2026). Ontology-constrained neural reasoning in enterprise agentic systems. arXiv:2604.00555 | https://arxiv.org/abs/2604.00555 | A three-layer ontology grounds enterprise agents; coupled agents beat ungrounded ones on metric accuracy | Abstract only |
| 15 | Apache Ossie (incubating) | https://ossie.apache.org/ | A vendor-neutral YAML standard for metrics, dimensions and joins; formerly Open Semantic Interchange | Home page read. Specification not read |
| 16 | Xu, B., Suresh, A., & Tang, E. (2026, January 29). Inside OpenAI's in-house data agent. OpenAI | https://openai.com/index/inside-our-in-house-data-agent/ | Six layers of context, merged daily and retrieved at question time; evaluations on golden SQL; meaning lives in the code that builds a table | Read in full |
| 17 | Vasirani, M., & Joseph, C. (2026, June 19). How we built an internal data analytics agent. GitHub Blog | https://github.blog/ai-and-ml/github-copilot/how-we-built-an-internal-data-analytics-agent/ | Context in markdown by data tier, owned by the teams that own the data, changed by pull request, evaluated before a change ships | Read through a fetch tool's summary, not the page itself |
| 18 | Hex, "Introducing the Knowledge Engine" (2026-11-19) and "Introducing Evals" (2026-08-04) | https://hex.tech/blog/knowledge-engine/ | A knowledge graph built nightly by a curator agent, each item rated from verified to debunked | **Not read.** Hex's site refused our fetch twice. Known through Shankar 2026 and a scout's extracts |
| 19 | Snowflake, "Building an Internal Context Layer for AI Agents at Snowflake" (2026-08) | https://www.snowflake.com/en/blog/snowflake-internal-context-layer-for-ai-agents/ | Not known | **Not read.** The site refused our fetch |
| 20 | Adyen with Hugging Face. DABstep: data, questions, scorer and public task scores | https://huggingface.co/datasets/adyen/DABstep | 450 payment-analysis questions with a manual; every scored public submission is published | Read: data, scorer, dataset card's licence field, and the public task scores as totals; used in our runs |
| 21 | boringdata. Boring Semantic Layer, README; Hache, J., two posts (July and December 2025) | https://github.com/boringdata/boring-semantic-layer | A light semantic layer on Ibis that gives a model four tools and no raw SQL | Read through a reader, 2026-12-08; tool arguments not given in what we read |
| 22 | Apache Ossie, core specification and validator, at commit 937eaec | https://github.com/apache/ossie | A source may be a query; core meaning must not depend on an extension; a validator with a portability report | Read in part: datasets, metric scoping, non-portable extensions, AI context; validator run on our layer |
| 23 | MotherDuck labs, agentic-sql-claude-edition, README | https://github.com/motherduckdb/labs/tree/main/projects/agentic-sql-claude-edition | 419 of 419 on DABstep's cleaned set with a tuned layer and Gemini 3 Flash, by its own count | README read |
| 24 | dbt Labs with Benn Stancil. ADE-bench | https://github.com/dbt-labs/ade-bench | 65 dbt tasks on ten projects with DuckDB databases, judged by dbt tests; Harbor's port has 48 | Read in part: README, the design post, the file listing; run through Harbor |
| 25 | Harbor framework | https://harborframework.com | A runner for agent benchmarks: it builds each task's container, runs an agent, and judges with the task's hidden tests | Read in part: docs and the DABstep and ADE-bench adapters; used in our runs |
| 26 | Snowflake documentation, "Overview of semantic views" (no date on the page). Platforms slide: Snowflake, semantic layer, "semantic views" | https://docs.snowflake.com/en/user-guide/views-semantic/overview | A semantic view is "a schema-level object" that stores "semantic business concepts directly in the database"; "You can use Semantic Views in Cortex Agents", and Cortex Analyst takes one in its REST request | **Confirmed.** Read in part on 2026-12-09, through a fetch tool's extracts; not checked by eye |
| 27 | Snowflake documentation, "Horizon Context" (no date on the page). Platforms slide: Snowflake, context for agents, "Horizon Context" | https://docs.snowflake.com/en/user-guide/snowflake-horizon/horizon-context | "Horizon Context is the governed context layer built into Horizon Catalog", so that "people, BI tools, and AI agents all work from the same trusted definitions"; it serves Cortex Agents and Cortex Analyst. No release stage for the whole; only metadata connectors are marked Preview | **Confirmed.** Read in part on 2026-12-09, through a fetch tool's extracts; not checked by eye |
| 28 | Snowflake documentation, "Cortex Analyst" and "Cortex Agents" (no dates on the pages). Platforms slide: Snowflake, agent, "Cortex Analyst" | https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-analyst · https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents | Cortex Analyst "uses Semantic Views to understand your data and generate accurate SQL queries", and its page says "Snowflake recommends transitioning to Cortex Agents, which supports every Cortex Analyst capability". Cortex Agents is "a fully managed agentic platform for building and running AI agents" and calls Cortex Analyst as one of its tools | **Confirmed** as a current name. The vendor now presents Cortex Agents as the agent and Cortex Analyst as a tool inside it. Read in part on 2026-12-09, through a fetch tool's extracts; not checked by eye |
| 29 | Snowflake documentation, "Overview of Snowflake CoCo" (no date on the page). Platforms slide: Snowflake, agent, "CoCo" | https://docs.snowflake.com/en/user-guide/cortex-code/cortex-code | "Snowflake CoCo is an AI-driven intelligent agent integrated into the Snowflake platform"; Snowsight, Desktop and CLI are Generally Available, and the Excel, Sheets and Agent SDK forms are in Preview. The docs path still says cortex-code | **Confirmed.** Full name "Snowflake CoCo". Read in part on 2026-12-09, through a fetch tool's extracts; not checked by eye |
| 30 | Databricks documentation, "Unity Catalog metric views" (last updated 2026-11-24). Platforms slide: Databricks, semantic layer | https://docs.databricks.com/aws/en/uc-semantics/metric-views/ | "Metric views are the core implementation of Unity Catalog semantics in Unity Catalog"; "Query metric views from SQL editors, notebooks, dashboards, Genie Agents, and alerts" | **Confirmed.** Read in part on 2026-12-09, through a fetch tool's extracts; not checked by eye |
| 31 | Databricks documentation, "Genie Ontology" (last updated 2026-12-02), and the AI/BI and Genie One release notes for 2026. Platforms slide: Databricks, context for agents | https://docs.databricks.com/aws/en/genie/genie-ontology · https://docs.databricks.com/aws/en/ai-bi/release-notes/2026 | "Genie Ontology is the unified context layer that gives AI agents a business-aware map of your organization." Release notes, 2026-08-06: "Genie Ontology enabled by default (Public Preview)" | **Confirmed.** In Public Preview. Read in part on 2026-12-09, through a fetch tool's extracts; the release notes were read from December back to late June 2026 only |
| 32 | Databricks documentation, "Genie" (last updated 2026-12-02). Platforms slide: Databricks, agent, "Genie" | https://docs.databricks.com/aws/en/genie/ | "Genie is the Databricks AI experience for users"; the family is Genie One, Genie Agents and Genie Code. Release notes, 2026-07-09: Genie Spaces were renamed Genie Agents | **Confirmed** as the family name. The member that queries metric views is Genie Agents (row 30). Read in part on 2026-12-09, through a fetch tool's extracts; not checked by eye |
| 33 | dbt documentation, "dbt Semantic Layer" (last updated 2026-09-29). Platforms slide: dbt Labs, semantic layer, "Semantic Layer on MetricFlow" | https://docs.getdbt.com/docs/use-dbt-semantic-layer/dbt-sl | "The dbt Semantic Layer, powered by MetricFlow" lets teams define metrics on existing models; "AI tools like Claude and ChatGPT can connect to the Semantic Layer through the dbt MCP server". Needs a Starter or Enterprise-tier account | **Confirmed.** Name "dbt Semantic Layer". Read in part on 2026-12-09, through a fetch tool's extracts; not checked by eye |
| 34 | dbt Labs, Agents Schema, GitHub README; Fivetran + dbt Labs press release (2026-09-16). Platforms slide: dbt Labs, context for agents, "Agents Schema" | https://github.com/dbt-labs/agents_schema · https://www.fivetran.com/press/fivetran-dbt-labs-announces-new-capabilities-to-make-enterprise-data-agent-ready-at-dbt-summit-2026 | "Agents Schema puts that context in the warehouse itself, in a standard `AGENTS` schema"; MIT licence. The press release calls it "an open source standard" and says Fivetran Context Layer uses it | **Confirmed.** The press release names the company "Fivetran + dbt Labs". Read in part on 2026-12-09, through a fetch tool's extracts; not checked by eye |
| 35 | dbt documentation, "About dbt Model Context Protocol (MCP) server" (last updated 2026-12-02) and "About dbt Wizard" (last updated 2026-12-07). Platforms slide: dbt Labs, agent, "MCP server" | https://docs.getdbt.com/docs/dbt-ai/about-mcp · https://docs.getdbt.com/docs/platform/wizard-overview | The dbt MCP server lets connected AI tools act, including "querying the Semantic Layer", and "MCP clients like dbt Wizard, Claude, and Cursor connect to the server and call its tools". "dbt Wizard is an AI agent purpose-built for governed data development in dbt": Beta in the dbt platform, Public preview as Desktop and CLI | **Corrected.** The "dbt MCP server" exists, but it is a server that agents call, not an agent. The vendor's own agent is "dbt Wizard". Read in part on 2026-12-09, through a fetch tool's extracts; not checked by eye |
| 36 | Google Cloud documentation, Looker, "What is LookML?" (no date seen); Google Cloud blog, Kuzma and Gella (2026-07-28). Platforms slide: Google, semantic layer, "Looker's LookML" | https://docs.cloud.google.com/looker/docs/what-is-lookml · https://cloud.google.com/blog/products/data-analytics/conversational-analytics-in-google-data-cloud-in-q326 | LookML "is the language that is used in Looker to create semantic data models"; "Looker's semantic layer (LookML) grounds agent responses in centrally governed metric definitions" | **Confirmed.** Read in part on 2026-12-09, through a fetch tool's extracts; not checked by eye |
| 37 | Google Cloud documentation, Knowledge Catalog overview (no date seen). Platforms slide: Google, context for agents, "Knowledge Catalog" | https://docs.cloud.google.com/dataplex/docs/overview | "Dataplex Universal Catalog has evolved to Knowledge Catalog"; it lets teams "Expose metadata, schemas, lineage, and business rules directly to AI agents using local or remote MCP servers" | **Confirmed.** Formerly Dataplex Universal Catalog. Read in part on 2026-12-09, through a fetch tool's extracts; not checked by eye |
| 38 | Google Cloud documentation, BigQuery "Conversational analytics overview" (no date seen). Platforms slide: Google, context for agents, "verified queries" | https://docs.cloud.google.com/bigquery/docs/conversational-analytics | Verified queries are "Deterministic SQL that executes when it matches a user prompt", and "Verified queries were previously known as golden queries". The 2026-07-28 blog post (row 36) still says "Golden Queries" for the Conversational Analytics API | **Confirmed** for BigQuery data agents. Read in part on 2026-12-09, through a fetch tool's extracts; not checked by eye |
| 39 | Google Cloud blog, Krishnan and Wu (2026-06-30), and Kuzma and Gella (2026-07-28). Platforms slide: Google, agent, "Conversational Analytics" | https://cloud.google.com/blog/products/data-analytics/conversational-analytics-in-bigquery-now-ga · https://cloud.google.com/blog/products/data-analytics/conversational-analytics-in-google-data-cloud-in-q326 | "Conversational Analytics is now generally available for BigQuery and Looker, and in preview for AlloyDB, Cloud SQL, and Spanner"; its context "comes from the Knowledge Catalog ..., BigQuery Graph ..., and your own verified queries and custom agent instructions" | **Confirmed.** The agents built in it are called data agents in the docs. Read in part on 2026-12-09, through a fetch tool's extracts; not checked by eye |
| 40 | Microsoft Learn, "Power BI Semantic Models - Microsoft Fabric" (updated 2026-07-06). Platforms slide: Microsoft, semantic layer, "Power BI semantic models" | https://learn.microsoft.com/en-us/fabric/data-warehouse/semantic-models | "Power BI semantic models are a logical description of an analytical domain, with metrics, business friendly terminology, and representation"; renamed from Power BI datasets | **Confirmed.** Page text read in full through a fetch tool on 2026-12-09 |
| 41 | Microsoft Learn, "What is Fabric IQ?" (updated 2026-11-20). Platforms slide: Microsoft, context for agents, "Fabric IQ ontology" | https://learn.microsoft.com/en-us/fabric/iq/overview | Fabric IQ delivers context "through two core items in the Fabric IQ workload, ontology (preview) and semantic model"; "Ontology (preview) is a shared, machine-understandable representation of your business" that grounds AI agents | **Confirmed.** The ontology and the IQ workload are both in preview. Page text read in full through a fetch tool on 2026-12-09 |
| 42 | Microsoft Learn, "Prepare Your Data for AI to Improve Copilot Results (Preview)" (updated 2026-11-20) and "Semantic model best practices for data agent" (updated 2026-11-30). Platforms slide: Microsoft, context for agents, "verified answers" | https://learn.microsoft.com/en-us/power-bi/create-reports/copilot-prepare-data-ai · https://learn.microsoft.com/en-us/fabric/data-science/semantic-model-best-practices | "Verified answers are user-approved visual responses that specific questions trigger"; they are stored on the semantic model, "so they work across any data agent that uses the same model", and Power BI Copilot uses them too | **Confirmed.** A Power BI feature (Prep data for AI, in preview), not a Fabric IQ item. Page text read in full through a fetch tool on 2026-12-09 |
| 43 | Microsoft Learn, "Fabric data agent creation" (updated 2026-11-30). Platforms slide: Microsoft, agent, "Fabric data agent" | https://learn.microsoft.com/en-us/fabric/data-science/concept-data-agent | "Data agent in Microsoft Fabric is a generally available feature that enables you to build your own conversational Q&A systems by using generative AI"; it answers read-only over warehouses, lakehouses, Power BI semantic models, KQL databases, ontologies and Microsoft Graph, with the asker's permissions | **Confirmed.** Page text read in full through a fetch tool on 2026-12-09 |
| 44 | dbt Labs, *Building a better data agent benchmark* (ADE-bench write-up). Slide 21, subheader and footnote | https://docs.getdbt.com/blog/building-a-better-data-agent-benchmark | The biggest gains "were unlikely to come from better models, but from more context". It tests no semantic layer on ADE-bench | Read in part (saved copy, 2026-12-06); entry in the root REFERENCES.md |
| 45 | Kohlleffel, *What a dbt project is worth to an AI agent*, Fivetran, 24 September 2026. Slide 22, note and footnote | https://www.fivetran.com/blog/what-a-dbt-project-is-worth-to-an-agent | Five interfaces to one dbt project; "The Semantic Layer was the only interface that brought both models to 0 wrong answers"; with docs optional, Haiku "consulted the documentation only 0.09 times per run". Not ADE-bench | Read in part, through a fetch tool's extraction; quotes not checked by eye |
| 46 | Ganz and Perigaud, *Semantic Layer vs. Text-to-SQL: 2026 Benchmark Update*, dbt Labs, 7 April 2026. Slide 7, footnote | https://docs.getdbt.com/blog/semantic-layer-vs-text-to-sql-2026 | 11 questions × 20 runs: Semantic Layer 98.2% and 100% against text-to-SQL 90.0% and 84.1%, after 3 dbt models were added. dbt's own benchmark, not ADE-bench | Read in part, through a fetch tool's extraction; quotes not checked by eye |
| 47 | Adyen, DABstep manual, section 5, "Understanding Payment Processing Fees" (data/dabstep/context/manual.md). Slide 10, context passages | local copy | "If a field is set to null it means that it applies to all possible values of that field"; "Monthly volumes and rates are computed always in natural months" | Read (the section) |

Candidates found by the scouts are in `scout/`. A candidate is not a source until it is read.

## 1. Shankar, "What Happens to Data Analytics After AGI?"

- **Source:** Shreya Shankar, Full Stack Data Lab (Carnegie Mellon University), 30 November 2026. https://fsdatalab.github.io/blog/analytics-after-agi/
- **Read status:** read in full on 2026-12-08, including the notes. None of its 32 cited sources has been read by us.
- **What kind of source:** a position piece and a roadmap of open problems. The author states it is not written to sell a product.

### The argument in five lines

1. Analytics is about making good business decisions. It is hard because it is a search for truth and for agreement between people, on messy data.
2. Systems for analytics have always been designed around human limits. That should stay true. They should not be designed around today's limits of models.
3. Responsibility moves to agents in at least three steps, each called a left shift: agents execute, then agents decide, then agents direct the questions.
4. Each step makes human attention the bottleneck again, one level higher.
5. No problem on the roadmap goes away with a stronger model.

### The part our abstract leans on: semantic layer and context layer

| | Semantic layer | Context layer |
|---|---|---|
| What it is | Business metrics mapped to exact formulas and official joins | A semantic layer plus the informal knowledge analysts learn on the job |
| Nature | Deterministic. It compiles to SQL | Operational knowledge and skills |
| Examples given | A measure such as qualified leads, with its expression and dimensions | A deprecated table, a date on which a definition changed, synonyms, a skill for diagnosing a drop |
| Older names | LookML, dbt MetricFlow | MotherDuck's Guides, kept in the warehouse as tables |

The post's worked example: signups fall 18% in a quarter. With only a semantic layer, an
agent computes the fall correctly and blames lower ad spend. With a context layer, it knows
the definition of a signup changed in the middle of the quarter, and it runs the team's
usual checks for a measurement break before blaming anything.

**For the talk:** this is the cleanest statement we have found of "semantic and context
layers work together". One computes the number. The other says whether the number means
what it seems to mean.

### Evidence the post reports

All from the post's cited sources. We have read none of them.

| Claim | Its source in the post |
|---|---|
| An agent answered 21% of analytics questions correctly on its own. Giving it raw access to thousands of earlier queries changed that by less than 1% | Anthropic, June 2026 |
| The same agent rose to over 95% once earlier queries were distilled into structured reference documents per domain | Anthropic, June 2026 |
| Accuracy fell from 95% to 65% in one month with no maintenance of the context layer | Anthropic, June 2026 |
| Tools that let an agent write SQL to select only what it needs made some runs about 40% cheaper than tools returning raw responses | Datadog, March 2026 |
| Curator agents work best when they fill in structured fields and not free text | One post on X. The author calls it anecdotal |
| 41% of organizations use agentic AI in production and 15% feel fully prepared | A vendor survey. The author adds "whatever that means" |

### What frontier teams built, as the post lists it

| Problem | What was built | Named examples |
|---|---|---|
| Agents lack the knowledge | A context layer | MotherDuck Guides |
| The layer goes out of date | Background curator agents that maintain it from query logs, code changes, traces and documents | Hex's Knowledge Engine, which rates knowledge from verified to debunked; LangChain's Knowledge Factory, which turns traces into skills; OpenAI's data agent, rebuilt daily; Snowflake's Semantic View Autopilot |
| Trust in answers | Evals: fixed tasks, each run several times, deterministic rubrics where possible | Hex grades the answer and whether the right resource was used |
| Permissions | The agent acts as the person who asked and inherits their rights | BigQuery, Databricks, Snowflake |
| Access to data | Tool servers built for querying, with reading and writing kept apart | Datadog, MotherDuck |

Two sentences in it match rules we already hold: "Agents should definitely not grade their
own work", and evals that count how many of k trials pass and average across tasks.

### Open problems it names

| Step | Open problem |
|---|---|
| Agents execute | Keeping the human effort of agreeing on definitions small while the context layer stays complete and consistent |
| Agents decide | **Testing the jobs that build the context layer, and not each analysis** |
| Agents decide | One consistent view of data and context for agents that run for hours |
| Agents decide | Checking a conclusion at run time: does it hold under small variations, and does it agree with analyses already verified? |
| Agents decide | Showing people large amounts of agent work so that they can review it |
| Agents decide | Traces as a first-class data source to query |
| Agents decide | Governing actions by how reversible they are and how bad the worst case is; audit logs built on traces |
| Agents direct | Designing the model, the harness and the data system together |
| Agents direct | An intent layer: capturing, reconciling, checking and revising what people want |

### What it means for our project

- **Where we sit.** Our work is in the first step (a context layer, evals, automatic maintenance) and on one problem of the second: testing the builder of the context layer. That second one is named open in the post, and it is our alpha A4.
- **Support for choices we made.** Structured statements over free text. A status on each statement. Maintenance as a loop. Traces kept and studied. A builder that never grades itself.
- **What frontier teams already have.** Curator agents, and a rating on each piece of knowledge. So "a context layer that maintains itself" is not ours to claim. What we have not seen in this post is a runnable test on each statement.
- **A gap in our own types.** Of the post's four context examples, two have no clear home in our statement types: a synonym, and a diagnostic skill. A deprecated table may fit the authority type, and a dated change may fit a statement's validity dates. To settle.
- **Agreement on actions.** The post's proposal for governing writes, by reversibility and worst case with an audit log, is close to what we proposed for `act` ([FRAMING.md](../FRAMING.md) section 11.4).
- **On the bitter lesson.** The post answers the objection that stronger models make this unnecessary: curating context and optimizing execution always cut latency and cost. That is an argument, not a measurement.

### To read next from its notes

1. Anthropic, "How Anthropic enables self-service data analytics with Claude", June 2026. It is the source of every accuracy number above.
2. Ian Macomber, "The Shape and Feel of the Post-AI Data Stack", August 2026. Consensus as the scarce resource.
3. MotherDuck, "Context belongs in the warehouse", 2026.
4. Hex, "Introducing the Knowledge Engine", November 2026, and LangChain, "How to build a knowledge factory", November 2026. The closest existing work to our Discover and to our learning loop.
5. Parameswaran et al., "Intelligence is Free, Now What? Data Systems for, of, and by Agents", BAIR blog, July 2026.
6. Tristan Handy, "Five things I believe about the future of analytics", April 2026.

## 2. Anthropic, "How Anthropic enables self-service data analytics with Claude"

- **Source:** Chen Chang, Clement Peng, Justin Leder, Johanne Jiao and Josh Cherry, Anthropic, 3 June 2026.
- **Read status:** read in part on 2026-12-08: the framing, the stack, the skills, the ablation and maintenance. A team reporting on its own system.

| What it says | Where it matters for us |
|---|---|
| Accuracy in analytics is a context and verification problem, not a code generation problem | The premise of the talk |
| Three causes behind most wrong answers: a concept maps to many plausible fields; knowledge goes stale; the agent does not find what exists | The problem section. The first and third grow with the size of the estate |
| The stack: data foundations; sources of truth (a semantic layer first, then lineage, a query corpus, business context); skills; evaluation | The stack figure |
| Without skills at most 21% on their evaluation; with them above 95% | The evidence slide |
| Raw access to thousands of earlier queries moved accuracy by less than a point, though the answer was in the corpus about 80% of the time | Retrieval alone does not carry meaning |
| Accuracy drifted from about 95% to about 65% in a month before maintenance became an engineering task | Self-updating (claim C13) |
| Letting a model write metric definitions from raw tables and query logs was worse than a smaller layer curated by people | **Against our Discover.** Their advice: let the model draft, and have a person own the definition |
| An adversarial review skill raised accuracy by 6% at 32% more tokens and 72% more latency | The separate verifier, and its cost |

## 5. MotherDuck on DABstep, and the ablation paper beside it

**The post, read in full.** What it did, in its own account:

- Reached 88% with vector search over context fragments, 93% by putting everything in the prompt and into the warehouse (comments, macros, views), and 100% by leaving the data as shipped and moving all domain knowledge into a layer beside it.
- The layer is plain text reached through one tool with three steps: list the domains, list one-line summaries in a domain, fetch the full text of chosen items. No embeddings.
- A strong model wrote the layer from the benchmark's manual. Then a loop: run the questions with a cheap model, give the misses and their traces to the strong model, let it reshape the layer, rerun.
- The most important rules had to be always in the prompt, because the cheap model would not fetch them.
- A full run cost about $8 with the cheap model and about $160 with the strong one.

**What to keep in mind when citing it.**

- It was tuned on the same questions it reports. The author says so: the aim was to answer every evaluated question, not to generalise to held-out ones. Five questions were set aside as having wrong gold answers, and the gold answers were inferred from public submissions.
- It is a vendor's post and not an entry verified on the leaderboard.
- Its own conclusion: **the layer is coupled to the model it was tuned for.** A different model may read the same layer differently.

**The paper, abstract only (arXiv 2609.22259).** A controlled version of the same question on
the same benchmark: with the tool surface held fixed, emptying the prose of a YAML "data
contract" removes most of the gain; the content beats the same knowledge pasted into the
prompt on all four models; compiling the contract's expressions into views reaches the gold
answer on every task it covers.

**For us.**

- That a semantic or context layer raises accuracy on analytics questions is shown by others. We do not need to show it again, and must not present it as ours.
- What these do not cover: data-engineering tasks, an estate too large to read, a layer built without seeing the test questions, and a check on each statement.
- The coupling to one model is a finding against a claim of ours: that a brain does not depend on one agent or one model ([BRAIN.md](../BRAIN.md) section 4, rule 3). To test with two models.
