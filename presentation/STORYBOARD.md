# Storyboard

*Proposed* on 2026-12-08. Five sections, as we set them. One row per slide: what it claims,
the form it takes, the source it needs, and its state. A slide is written only after its row
is settled and its source is read.

## The thread

Two things are meeting.

1. **Analytics became engineering.** It was centred on a tool: a dashboard product. It moved
   to systems and engineering, starting when dbt named analytics engineering and warehouses
   such as Snowflake made the stack programmable. That move is not finished.
2. **Agents arrived.** The question is how agents can build analytics that is self-serving
   and scales, what is essential for that, and what its parts are: the stack, the semantic
   layer, evaluation, benchmarks, post-training.

The talk is a package for learning what is there. It asks where models and agents help in
doing analytics at enterprise scale.

What the package has to cover, as we listed it:

1. The problem, its parts, and why it needs solving.
2. What industry does: how it changed since 2018, from warehouses to today's offers.
3. What research does, and the argument over semantic layer, context layer and ontology, Palantir included.
4. Why the semantic layer is a feasible, small and valuable place to start, on pipelines that already exist.
5. Environments for analytics and for reinforcement learning, neuro-symbolic systems, evaluation and benchmarks.
6. The components: a minimal analytics stack for agents, and a scalable one.

## Version 4.1: more grounding before our system, 24 slides (2026-12-09, *proposed*; continue from here after a restart)

Five new slides (marked NEW); the rest are Version 4's, renumbered. Agenda: Why 3–4 · What 5–11 · Our system 12–15 ·
Results and learnings 16–24.

| # | Part | Title | Message | Figure | State |
|---|---|---|---|---|---|
| 5 | What | A semantic layer is what the agent computes through | anatomy | anatomy | kept |
| 6 | What | NEW Anatomy of agentic data analytics | the model chooses; code computes and checks | `agentic_loop` | added |
| 7 | What | Three words, three questions | | three-words | kept |
| 8 | What | Every platform ships a layer; agents pick a first path | | industry | kept |
| 9 | What | NEW Case studies: four teams, four designs | OpenAI, Anthropic, Meta, Hex | `case_studies` | added |
| 10 | What | NEW Nuances that decide whether a layer helps | five rows, each with its source | table | added |
| 11 | What | NEW Research: analytics after AGI | Shankar 2026; two abstracts | `after_agi` (redrawn) | added |
| 13 | Our system | MADS | | mads | kept |
| 14 | Our system | NEW MADS at work on one real lake: KramaBench legal | real numbers per stage | `mads_krama` | added |

Numbers for slide 14, from brains/kramabench/legal/build-built.json: 131 datasets, 80 parts, 74 kept, 6 refuted,
$0.0809; 138 integer fields after the reader fix (DECISIONS.md 2026-12-09).

## Version 4, simplified: 19 slides in four parts (2026-12-09, *proposed*; the plan a restart continues from)

One message per slide; at most one headline number; a one-line footnote; detail moves to speaker notes or the
appendix, never deleted. Agenda: Why · What · Our system · Results and learnings.

| # | Part | Title | Message | Reuses |
|---|---|---|---|---|
| 1 | — | Semantic Layers and Agentic Data Analytics | — | title |
| 2 | Agenda | Four parts: why, what, our system, results | — | agenda rows |
| 3 | Why | Clean SQL, no error, and still the wrong number | the rule lives in prose, not in a table | hook-compare |
| 4 | Why | Agents fail on meaning, not on SQL | one team: 21% → 95% with a semantic layer first | accuracy chart (old 4) |
| 5 | What | A semantic layer is what the agent computes through | the model chooses; the layer computes | anatomy figure (old 5 + 6) |
| 6 | What | Three words, three questions: number, meaning, action | semantic, context, ontology differ | three-words (old 11) |
| 7 | What | Every platform ships a layer; agents pick a first path | semantic-first or retrieval-first | new figure `industry` (old 8 + 9) |
| 8 | Our system | Discover once, check, then compute on every task | the architecture in one picture | new figure `architecture` (replaces old 12, 13, 16) |
| 9 | Our system | MADS: agents discover the layer, code admits it | eight stages; only checked parts graduate | mads (old 14) |
| 10 | Our system | At hundreds of tables, structure prunes the search | the agent holds an outline, never all columns | scale-answer (old 15) |
| 11 | Results | Results at a glance | five rows with verdicts | table (old 17, five rows) |
| 12 | Results | Context alone: 43%; with the semantic layer: 64–80% | the manual as prose is not enough | dabstep-result (old 18) |
| 13 | Results | With the layer, small models come within 7 points | the layer does the fee logic | small-models-test (old 19) |
| 14 | Results | The layer learned from its own traces: +7.9 points | learning matched our hand-made layer | learning-delta (old 20) |
| 15 | Results | On dbt tasks, a steady +6 that is not yet proven | side by side, one frozen copy | ade-clean (old 21) |
| 16 | Results | KramaBench: what a fair test of a layer needs | check the harness; result pending | krama-check (old 22) |
| 17 | Results | Five things we learned | five one-line findings | new text slide |
| 18 | Results | Next: both layers, for answering and for building | three scales; three open problems | next-experiment (old 23 + 24) |
| 19 | Results | Three ideas to keep | — | closing (old 25) |

Moved to the appendix, intact: old 5 (model chooses), 7 (authored, discovered, used), 8 (platforms table),
9 (company table), 10 (stack), 12 (Ossie layer map), 13 (bridge), 16 (modules and rule 23), 17 (the full
experiments table), 24 (limits and open).

## Version 7: arranged around today's work (2026-12-09, *proposed*)

Our system: Ossie layer (12), bridge (13), MADS (14, DESIGN.md section 23), hundreds of tables (15), modules with the
rule-23 gate (16). Experiments: at a glance (17), DABstep result (18), small models with their trace totals (19),
learning (20), ADE clean protocol interim (21), KramaBench and what a fair test needs (22), next (23). Moved to the
appendix: the agent-built layer's estate figure, the query-count chart, the old ADE noise slide.

## Version 5.2: fundamentals added, 25 slides kept by merging (2026-12-09, *proposed*)

New: the anatomy of a semantic layer (6), how a layer is authored, discovered and used (7), company data
agents and their layers (9, from scratchpad/company-layers.md, every row read in part), and the answer to
"how do you do this with hundreds of tables?" (15, from DECISIONS.md and DESIGN.md 21.2). Merged: the failure
causes into the 21% to 95% chart (4); small models' trace totals into the query chart (19); edits sooner and
silent failures into the ADE noise slide (22). The frontier snapshots, the three-cause panels, the small-model
table and the edits table moved to the appendix.

## Version 5: legible from the back of the room (2026-12-09, *proposed*)

Same 25 slides and order as version 4, in the reference language throughout. Rules: no text
under 18 px on a 1280×720 page except the footnote (14) and axis ticks (16 or more), measured
from the PDF; body and tables 22–24 px; one-line headlines; content centred in the body. Every
figure is redrawn: the hook as two panels; the model and code as two lanes of marks; the stack
as thin bands; the layer as field bars and query curves; the bridge in the composition of
reference 2; DABstep, query counts, small models and learning as dot-and-interval charts beside
a big-number callout. Slide 10 follows one running example, the shop's fees, through the three
lenses. Slide 15 is the table of every experiment with coloured verdicts. A standalone worldview
card for social media lives outside the deck: worldview.md and worldview-portrait.md, exported
to build/worldview-3840x2160.png and build/worldview-1080x1350.png.

## Version 4: five parts, the reference page language (2026-12-09, *proposed*)

The page follows the speaker's four reference slides: a grey eyebrow names the part above the
headline; a charcoal headline states the claim; a regular-weight subheader, one term at most
highlighted; a one-sentence takeaway under a figure; a grey footnote with sources and
definitions; the page number at the bottom right. Mostly monochrome; fern marks what is ours or
new; verdict words in colour (helped fern, inconclusive bark, no gain grey). Figures: few
outlined nodes, plain-text inputs and outputs, thin bezier connectors, detail from many small
marks. Two figures are redrawn as templates (build-flow, three-words) and one chart (ade-delta);
the rest wait for approval of the templates.

| # | Part (eyebrow) | Claim (headline) | Form | Source | State |
|---|---|---|---|---|---|
| 1 | — | Semantic Layers and Agentic Data Analytics | title, Socrates hero | painting credit | done |
| 2 | Agenda | From the problem to what is still open, in five parts | rows | — | done |
| 3 | Fundamentals | An agent writes clean SQL and still gets the number wrong | figure, hook-compare; takeaway | our build task | figure to redraw as two panels (ref 1) |
| 4 | Fundamentals | Agents fail on ambiguity, staleness and retrieval | three panels with dividers | Anthropic 2026, read in part | done |
| 5 | Fundamentals | With the missing layer, accuracy went from one in five to above 95% | bar chart and three notes | Anthropic 2026 | chart to restyle |
| 6 | Fundamentals | A semantic layer lets the model choose and the layer compute | figure, neuro-symbolic; takeaway | our design; Ye 2026, abstract | figure to redraw |
| 7 | Industry | The large platforms each ship a semantic layer that agents call | table | references 26–43, checked 2026-12-09 | done |
| 8 | Industry | Frontier data teams add a context layer and keep it current | three snapshots | Anthropic, MotherDuck, GitHub, read | done |
| 9 | Industry | The agentic data stack adds one interface between agent and data | figure, stack; takeaway | our map | figure to redraw |
| 10 | Industry | Semantic layer, context layer and ontology answer different questions | figure, three-words (template) | Shankar 2026 read; references 31, 41 | template |
| 11 | Our system | We write the layer in Apache Ossie and test every part on the data | figure, layer-map | our layer file | figure to restyle |
| 12 | Our system | The layer reaches the agent in five steps, inside Harbor's container | figure, bridge-flow | our harness | figure to redraw as ref 2 |
| 13 | Our system | Agents build the layer before any ticket, and code checks every part | figure, build-flow (template) | our builder, A17 | template |
| 14 | Our system | What helped became modules anyone can rerun from the records | table with commands | our repository | done |
| 15 | Experiments | Three projects test one claim: a checked layer helps agents | table and setup | our runs | done |
| 16 | Experiments | With the layer the same agent answers 64% to 80%, not 43% | range chart and three notes | our runs; Adyen scores | chart to restyle as ref 3 |
| 17 | Experiments | With the layer the agent writes fewer queries and computes sooner | dot chart and three notes | our traces | chart to restyle |
| 18 | Experiments | With the layer, small open models come within 7 points of gpt-6-luna | dot chart and three notes | our runs | chart to restyle |
| 19 | Experiments | Small models gain because the layer does the fee logic for them | table and caveat | our traces, totals | done |
| 20 | Experiments | Learning from 90 questions matched our hand-made layer on 323 others | interval chart and three notes | our runs | chart to restyle |
| 21 | Experiments | On dbt tasks, the agent against itself moved more than any layer | forest plot, big-number callout | our records, ade_variance.py | clean rerun (ade-v2) pending |
| 22 | Experiments | With a layer the dbt agent edits sooner, but every failure is silent | table and caveat | ade_reasoning.py, ade_variance.py | done |
| 23 | Experiments | Next: one layer that computes the numbers and finds the text behind them | three panels: question, test, where | catalog listings only | planned; ALPHA entry to come |
| 24 | Open | Our results have limits, and three problems stay open | two panels | our results; Shankar 2026 | done |
| 25 | Open | Three ideas to keep | closing | our results | done |

Moved to the appendix: the Ossie format slide, how we judge, the dbt gaps table. Dropped from the
appendix because the main deck now holds them: the neuro-symbolic split, the three words.

## Version 3: 25 still slides for a 20-minute talk (decided 2026-12-09)

The speaker's rules: one slide a minute, at most 25. An agenda first. Static slides, with no walkthroughs and no corner labels. A talking header and a visible subheader on each. Arial Black headers and Arial body text, in the speaker's palette. Research and open problems in three or four slides. Everything else goes to the appendix after the references.

| # | Talking header | Part |
|---|---|---|
| 1 | Semantic Layers and Agentic Data Analytics | Title |
| 2 | Agenda: from the problem to what is still open, in five parts | Agenda |
| 3 | An agent writes clean SQL and still gets the number wrong | The problem |
| 4 | On large data estates, agents fail on ambiguity, staleness and retrieval | The problem |
| 5 | With the missing layer, accuracy went from one in five to above 95% | The problem |
| 6 | The large platforms each ship a semantic layer that agents call | What companies do |
| 7 | Frontier data teams add a context layer and keep it current with agents | What companies do |
| 8 | The agentic data stack adds one interface between agent and data | What companies do |
| 9 | A semantic layer computes the number; a context layer explains it | What companies do |
| 10 | We write our layer in Apache Ossie, an open format | What companies do |
| 11 | The layer describes five tables and computes fees in three queries | Our stack |
| 12 | The layer reaches the agent in five steps, inside Harbor's container | Our stack |
| 13 | Agents can build the layer before any ticket, for cents | Our stack |
| 14 | Five experiments test one claim: a checked layer helps agents | Experiments |
| 15 | We judge by the benchmark's own verdicts wherever they are known | Experiments |
| 16 | With the layer the same agent answers 64% to 80%, not 43% | Results |
| 17 | With the layer the agent explores less and computes sooner | Results |
| 18 | With the layer, small open models come within 7 points of gpt-6-luna | Results |
| 19 | Small models gain because the layer does the fee logic for them | Results |
| 20 | Learning from 90 questions matched our hand-made layer on 323 others | Results |
| 21 | On dbt tasks, no layer we built helped measurably | Results; updated when the per-task, larger-builder and dbt-bridge runs finish |
| 22 | On dbt tasks, the layer must cover the models and speak dbt | Results |
| 23 | Our result has limits: one model, one logic family, no dbt gain yet | What is open |
| 24 | What is open: building the layer, keeping it true, and trusting it | What is open |
| 25 | Three ideas to keep | Close |
| — | References | Not presented |

## Sections

| Section | Question it answers | After it, a listener can | Share of the talk |
|---|---|---|---|
| The problem | Why does an agent that writes correct SQL still give wrong answers on a large estate? | Name the failures and say why they grow with thousands of tables and many sources | 15% |
| What enterprises do today | What do Snowflake, Databricks and others ship for agents on data, and where do they agree? | Place any product on one map: where meaning lives, who keeps it current, how it is tested | 20% |
| First principles | What must an agentic data stack hold for analytics engineering to scale? | List the layers and the kinds of statement, and say what each is for | 25% |
| Our experiment | Can an agent build that layer, and does it help on a realistic estate? | Read our result and say what it does and does not show | 25% |
| What is still open | Which problems remain once agents execute, and who is working on them? | Leave with problems worth taking up: evaluation, post-training, trust, governance | 15% |

## Slides

State: **ready** means the source is read and the slide can be written. **draft** means a
first version is in `slides.md`. **placeholder** means the slide waits for a source, a
decision or a result.

### The problem

| Working header | Form | Source | State |
|---|---|---|---|
| The problem has four parts: the estate, its meaning, the agent, the check | Diagram: four blocks in a row, drawn | Ours | draft |
| Agents take over execution first, then decisions, then the choice of questions | Matrix: level by stage, drawn | Shankar 2026, read in full | draft |
| On a real estate an agent fails on meaning, staleness and finding, not on SQL | Three panels | Anthropic 2026, read in part | draft |
| The failures grow with the size of the estate | Chart: estate sizes of public benchmarks | Benchmark sizes: being gathered | draft |
| With the missing layer, accuracy went from one in five to above 95% | Bar chart, drawn, with its caveat | Anthropic 2026, read in part | draft |

### What enterprises do today

| Working header | Form | Source | State |
|---|---|---|---|
| Since 2018 analytics moved from a tool to a system, then to agents | Timeline: what each platform introduced, and when | Primary sources with dates: being gathered | draft, from scout candidates; verify before sharing |
| The large platforms each ship a semantic layer that agents call | Table: platform by what it ships | Primary pages: being gathered | draft, from scout candidates; verify before sharing |
| Frontier data teams add a context layer and keep it current with agents | Gallery: snapshots of three of the articles | Shankar 2026 for the list; primaries being gathered | draft |
| OpenAI stacks six layers of context and rebuilds them every day | Flow diagram on the shared template, drawn | Xu, Suresh & Tang 2026, read in full | draft |
| Anthropic routes every question to a semantic layer first | Flow diagram on the shared template, drawn | Anthropic 2026, read in part | draft |
| Hex rates every item in a knowledge graph it rebuilds nightly | Flow diagram on the shared template, drawn | As reported by others; Hex's site refused our fetch | draft, from scout candidates; verify before sharing |
| MotherDuck lets a model write the layer, tuned on the questions | Flow diagram on the shared template, drawn | Matson 2026, read in full | draft |
| GitHub keeps context as markdown, changed through pull requests | Flow diagram on the shared template, drawn | Vasirani & Joseph 2026, read through a fetch summary | draft |
| Research and practice argue over three words: semantic layer, context layer, ontology | Table: the word, what it holds, who uses it | Position sources; Palantir's documentation, known from a search summary only | draft, from scout candidates; verify before sharing |
| A semantic layer computes the number; a context layer explains it | Table | Shankar 2026; Anthropic 2026 | draft |
| Vendors are converging on one open format for semantic models | Diagram | Apache Ossie, formerly Open Semantic Interchange: search summary only | draft |
| Where the platforms agree, and what none of them shows | Two lists | All of the above, once read | draft, from scout candidates; verify before sharing |

### First principles

| Working header | Form | Source | State |
|---|---|---|---|
| The agentic data stack adds one interface between agent and data | Architecture: four lanes on a four-column grid, drawn | Our map; Anthropic 2026 for the layers | draft |
| The interface holds four kinds of statement about a business | Four panels | Ours ([FRAMING.md](../FRAMING.md) section 11) | draft |
| Six requirements force the design of the layer | Table | Ours ([structure.md](structure.md) section 3) | draft |
| The brain is one model of an organization; analytics engineering is one use | Four panels | Ours; portability across models is untested | draft |
| A semantic layer is the lean place to start, on existing pipelines | Argument with measured results from others | MotherDuck on DABstep, read in full; two papers, abstracts read (arXiv 2609.22259, 2604.25149); dbt Labs' study, summary only | draft |
| A statement moves through five states, and only a passing check admits it | State diagram, drawn | Ours ([BRAIN.md](../BRAIN.md) section 9) | draft |
| Agents use the layer in three ways: read, compute, act | Table | Ours ([FRAMING.md](../FRAMING.md) section 11.4) | draft |
| The model chooses and the layer computes: a neuro-symbolic split | Two lanes and one task, drawn | Ours ([DESIGN.md](../DESIGN.md) section 3.4); sources on neuro-symbolic systems to gather | draft |
| Recent systems let the model plan and a compiler or graph execute | Table: system, what the model does, what code does, result | arXiv 2606.31041, 2608.16663, 2609.17107: abstracts read | draft |
| At scale the layer has to be built and kept by machines, and checked | Argument with one warning | Anthropic 2026: model-written metric definitions did worse than a curated layer | draft |
| A minimal stack for agentic analytics, and what a scalable one adds | Table: component, minimal choice, scalable choice | Ours | draft |

### Our experiment

Rewritten 2026-12-08 from our runs. Every number is ours unless the source says otherwise.

| Working header | Form | Source | State |
|---|---|---|---|
| One question: does a tested layer help more as the estate grows? | The prediction, and how it can fail | Ours, written before any run | draft |
| We ran the smallest scale whole and counted the largest | Table: three environments, their estate, their judge, their state | DABstep data and scorer (read); data-eng-bench database counted by us | draft |
| The harness is small on purpose: one prompt, a few tools, a meter | Table, and the state | Ours, run with `gpt-6-luna` | draft |
| The semantic bridge is how the agent reads and queries the layer | Table: our bridge beside boringdata's Boring Semantic Layer | boringdata README and two posts (read through a reader); our runs | draft |
| The layer goes into Harbor's container; the bridge queries it there | Figure: the brain, our harness on the host, the trial's container and verifier | Our harness; Harbor 0.28, run | draft |
| The layer describes five tables and computes fees in three queries | Figure generated from the Ossie file | `brains/dabstep/semantic_model.yaml` | draft |
| We judge by the benchmark's own verdicts wherever they are known | Three regions: how, our judge's leniency, why a range | DABstep public task scores, Adyen (read); our comparison | draft |
| With the layer the same agent answers 64% to 80%, not 43% | Chart: ours as ranges, outside agents as points | Our runs; outside agents from DABstep's public task scores | draft |
| The gain holds on 413 questions never used for tuning | Chart: paired differences with 95% intervals | Our runs | draft |
| Prose lost the hard questions; tested datasets won them back | Table: four versions of the layer | Our runs and traces; Ossie specification and validator (read in part) | draft |
| Traces show the agent reaching for the layer, then querying less | Table: use of the layer by condition | Our traces | draft |
| With the layer the agent explores less and computes sooner | Figure: four measures from traces, without and with layer version 2 | Our traces, 36 development questions | draft |
| With the layer, hard build tasks pass 4 of 4, not 1 of 4 | Table, and the caveat | Our runs in Harbor's containers | draft |
| With the layer, small open models come within 7 points of gpt-6-luna | Figure: each model without and with the layer on the frozen test set; official verdicts and development beside | Our runs on the 120 test questions and 36 development questions | draft |
| Small models gain because the layer does the fee logic for them | Table: four measures from traces, two small models, without and with the layer | Our traces, totals only on the test set | draft |
| Learning from 90 questions matched our hand-made layer on 323 others | Figure: each layer version minus the start, paired, with intervals | runs/learn-dabstep-1; EVAL.md section 5.1 | draft |
| On dbt tasks, no layer we built helped measurably | Figure: four layers against no layer, paired, with intervals; why | Our ADE-bench runs and traces | draft |
| Agents now build each project's layer before any task | Figure: the build pipeline; cost, isolation, what is tested | Our builder, build.json | draft |
| At 579 tables, plain profiling drowns; structure prunes the search | Table | Our measurement on data-eng-bench's database | draft |
| Next: an agent proposes each statement, and a check admits it | Flow with a fork, drawn | Ours, designed | draft |
| What failed, and what is not built | List | Ours; MotherDuck, its own result; Anthropic 2026 | draft |

### What is still open

| Working header | Form | Source | State |
|---|---|---|---|
| Testing the builder of the context layer is still open | Text, with a snapshot of the article | Shankar 2026, read in full | draft |
| Public benchmarks test execution more than meaning | Map of benchmarks | Being gathered | placeholder |
| Environments for analytics agents are where testing and training meet | Table | Being gathered | draft |
| Models are being trained on data work | Table | Being gathered | placeholder |
| Trust, governance and intent sit above the layer | Three panels | Shankar 2026, read in full | draft |
| Problems worth taking up | List for discussion | All of the above | draft |

## What we build under the talk, one aspect at a time

| Aspect | The question | What we use | State |
|---|---|---|---|
| Environments and tasks | Which format do tasks take? | The Harbor task format, which Prime Intellect's verifiers also loads ([DESIGN.md](../DESIGN.md) section 19) | To adopt |
| Agents and harness | How lean can the harness be? | LangGraph and LangChain; the kit in `src/brainharness/harness/kit/` | Floor built |
| Semantic layer | Which format holds metrics, dimensions and joins? | Apache Ossie to check first, so that we do not invent one | Not read |
| Context layer | What holds meaning, pitfalls and procedures? | The brain's typed statements, each with a check | Core built |
| Data plane and estate | Where do thousands of tables come from? | A public benchmark as published. No generated estate, no added tables | To choose |
| Showing the layer | How do people see and check what the layer holds? | Generated pages and a graph view | Designed |
| Validation | How is each part of the layer checked? | A runnable check per statement; a person's endorsement | Checks built |
| Tasks and grades | What can be asked, and how hard is each task? | The benchmark's own tasks and grades | To choose |
| Evaluation | Who judges, and on what? | The benchmark's hidden checks; our records and traces | Primitives built |
| Scales | What runs where? | Small on this laptop; the benchmark on a VM | Small only |

## The shared deck, 2026-12-10

Exactly 25 slides, references included; the appendix is `appendix.md`. Slide 17 is new: the bridge, replacing "At hundreds of tables", which moved to the appendix.

| # | Part | Header | Figure |
|---|---|---|---|
| 1 | — | Semantic Layers and Agentic Data Analytics | text |
| 2 | About me | From decision science to foundation models and LLMs | intro-timeline |
| 3 | Agenda | Six parts, from why to what comes next | text |
| 4 | Why | Clean SQL, no error, and still the wrong number | hook-compare |
| 5 | Why | Agents fail on meaning, not on SQL | accuracy |
| 6 | What | A semantic layer is what the agent computes through | anatomy |
| 7 | What | Many formats, one anatomy | formats-anatomy |
| 8 | What | Anatomy of agentic data analytics | agentic-loop |
| 9 | What | Three words, three questions: number, meaning, action | three-words |
| 10 | What | In a live data stack, context and definitions travel with the data | streamhouse |
| 11 | What | Case studies: four teams, four designs | case-studies |
| 12 | What | Five nuances decide whether a layer helps | text |
| 13 | What | Analytics after AGI: agents take over, step by step | after-agi |
| 14 | Our system | Discover once, check, then compute on every task | architecture |
| 15 | Our system | MADS: agents discover the layer, code admits it | mads |
| 16 | Our system | MADS at work on one real lake: KramaBench legal | mads-krama |
| 17 | Our system | The bridge is how an agent uses the layer: by name, through tools | bridge-anatomy |
| 18 | Results | On DABstep, our layer helped three ways | text |
| 19 | Results | Prose context is not enough; the layer computes the rule | dabstep-result |
| 20 | Results | With the layer, small models come within 7 points | small-models-test |
| 21 | Results | The layer learned from its own traces: +5 to +8 points | learning-delta |
| 22 | Scaling up, work in progress | Scaling up: from 5 tables to thousands, in progress | text |
| 23 | Learnings | Next: both layers, for answering and for building | next-experiment |
| 24 | Learnings | Three ideas to keep | text |
| 25 | References | References | text |
