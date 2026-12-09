# The brain

Status: **our working view, 2026-12-06. Not yet validated.** This file says what a brain is,
what is inside it, how it connects to the harness, how it keeps itself right, how others
build theirs, and which claims we have to test.

The project has two components. **The brain** is this file. **The harness** uses the brain
to do work and is described in [DESIGN.md](DESIGN.md).

## 1. Our working view

A **brain is an interoperable semantic model of an organization.** It is a usable model that
states what things mean, how they connect, what limits them, how they change, and how work
is really done. With it, a person or an agent can understand what is going on in the
business, including its policies and its nuances.

Semantic layer, ontology, context layer, company brain, context graph and business world
model are, in our view, **other names for the same thing or for parts of it**. We call the
whole thing the brain.

Three words in the definition carry weight:

- **Usable.** An agent can act on it. A statement can be run as a query or as a test, not only read.
- **Interoperable.** It is not tied to one tool, one agent or one environment.
  - *Across agents:* the same brain works with different models and agent designs.
  - *Across tools:* its parts export to formats other tools read.
  - *Across environments:* the same schema and the same builder work on another warehouse.
- **Semantic model.** It carries meaning and behaviour, where a schema carries only structure.

A brain also has to be readable by people, so that they can correct it.

## 2. What a brain holds: five levels

![Five levels of a brain, from descriptive up to predictive](figures/fig8-brain-levels.svg)

| Level | Holds | Our words for it |
|---|---|---|
| 1 Descriptive | What exists and what it means: things, fields, codes, units | Meaning |
| 2 Relational | How things connect, what is the same thing across systems, which source to trust | Meaning, how things work |
| 3 Normative | Rules, constraints, policies, permissions | Constraints, policies |
| 4 Dynamic | How things change: processes, states, events, timing | Dynamics, how things work |
| 5 Predictive | What would happen if we act | Understanding what is going on |

**Scope of the first version:** levels 1 to 3, built from data and code. Levels 4 and 5 need
event data and experiments, which the first benchmark does not have.

## 3. Inside the brain: six layers

![Six layers of the brain, with typed statements as the source of truth](figures/fig12-inside-the-brain.svg)

| Layer | Holds | Form | Written by |
|---|---|---|---|
| 6 Interface | The calls in section 5 | Python calls, agent tools, plain files | Us |
| 5 Search index | Finds statements by words; by meaning later | Derived | Rebuilt from layer 2 |
| 4 Pages | One readable page per entity, table and system, plus an index page | Markdown, generated | Rebuilt from layer 2 |
| 3 Graph view | Things, joins, identity links, lineage, as a typed graph | Derived | Rebuilt from layer 2 |
| 2 Typed statements | **The source of truth.** Each statement has a type, a level, anchors, evidence, a test, a status and a validity | One YAML file each, in git | Discover, and people |
| 1 Evidence | Profiles, lineage, samples, document extracts, traces | JSON files, regenerable | Evidence tools |
| Outside | The organization: data, code, documents, logs | Not in the brain | The brain points at it and never copies it |

So the brain is three kinds of system held together by one rule:

- **A file system:** evidence files and markdown pages.
- **A typed system:** the statements, with a fixed set of types.
- **A graph:** the statements seen as nodes and links.
- **The rule:** only layers 1 and 2 are written. Layers 3 to 5 are rebuilt from them, so they can never disagree with the source of truth.

**Modules inside the brain** (*proposed*):

| Module | Job |
|---|---|
| `schema` | The statement types and their fields |
| `store` | Read and write statements |
| `checks` | Run a statement's test and record the result |
| `consolidate` | Merge duplicates, flag conflicts, move a statement from candidate to tested to endorsed to retired |
| `graph` | Build the graph view and walk it |
| `pages` | Render the markdown pages |
| `index` | Build and query the search index |
| `export` | Write standard formats: a semantic-layer file for metrics and joins, an ontology file for things and constraints |
| `bundle` | Pack and open a brain folder; read its manifest |
| `api` | The interface in section 5 |

## 4. One connected, portable system

A brain is one folder. Copy the folder and the brain moves.

```
<brain>/
  manifest.yaml     name, version, schema version, the environment it describes, how it was built
  statements/       one YAML file per statement, grouped by type
  evidence/         the files that statements cite
  pages/            generated markdown: an index, and a page per entity, table and system
  index/            generated search index
  exports/          generated: semantic-layer file, ontology file
```

Four rules keep it portable (*proposed*):

1. **The brain holds no connection to the organization.** When a test must run, the harness supplies the function that runs a query.
2. **Statements point at data and never copy it.**
3. **Nothing in the folder depends on one agent or one model.**
4. **The manifest names the schema version,** so a harness can refuse a brain it cannot read.

## 5. What goes in and out

| Call | Direction | Used by | What it does |
|---|---|---|---|
| `index` | Read | Every agent | A short map of what the brain covers |
| `get` | Read | Every agent | One statement with its evidence |
| `search` | Read | Every agent | Statements matching words and types |
| `neighbors` | Read | Every agent | Follow joins, identity links and lineage from one object |
| `page` | Read | Agents and people | The readable page for one object |
| `checks_for` | Read | Engineer | The tests that apply to a set of objects, ready to run on its own output |
| `propose` | Write | Every agent | Add a candidate statement |
| `check` | Write | Discover | Run a candidate's test through a query function the harness supplies |
| `commit`, `retire` | Write | Discover, people | Change a statement's status |
| `record_use` | Write | The runner | Note which statements a trial was given and which it used |
| `export` | Read | Anyone | Standard formats |

How the harness should *use* these calls, from the model deciding to the harness deciding, is
in [DESIGN.md](DESIGN.md) section 3.4.

**Five ways to reach the same interface**, so that any harness can use a brain:

| Way | For | Needs |
|---|---|---|
| Python calls | Our own harness | Nothing extra |
| Agent tools | Our LangGraph agents | A thin wrapper over the Python calls |
| Plain files | Any agent that can read a folder | The generated pages |
| A skills folder | Any agent run through Harbor | The pages packed as a skill; Harbor uploads it into the sandbox |
| A tool server | Other people's agents | Later |

## 6. How others build theirs

| Who | Structure | Read status |
|---|---|---|
| [Vectorize](https://vectorize.io/articles/how-to-build-company-brain) | Four layers: ingestion, consolidation, retrieval, action. Consolidation is where "raw ingested signals become beliefs" and contradictions are reconciled | Article, in part |
| Colrows, as quoted by Vectorize | "A typed, versioned semantic graph" that every consumer compiles through; a "shared, enforceable, evolving agreement" | Second-hand |
| The LLM wiki idea, as described by [Slite](https://slite.com/learn/company-brain) | A persistent layer between raw sources and retrieval: a model keeps reading what comes in and writes interlinked pages | Second-hand |
| Slite | A persistent context layer that must map what the organization knows, brief people and agents, respect permissions, resolve conflicting sources and track decisions that change | Article, in part |
| [ktx](https://github.com/Kaelio/ktx) | Wiki content plus a semantic layer with a join graph, served through a command line and a tool server | README, in part |
| Palantir Foundry | Objects, properties and links, plus actions and functions | Documentation excerpts |

We did not find "typed graph plus markdown" stated on the Slite page we read. The typed graph
is Colrows's wording and the pages are the LLM-wiki idea; Slite and Vectorize report both.

**What we take and what we leave:**

| Idea | From | Our choice |
|---|---|---|
| A typed, versioned model as the one thing everyone compiles through | Colrows | **Take.** Layer 2 |
| Readable interlinked pages | The LLM wiki | **Take, as a derived view.** Layer 4 |
| Consolidation as its own step | Vectorize | **Take.** The `consolidate` module |
| A test on every statement | Ours | **Add.** We saw it nowhere else |
| A vector store | Common | **Leave for now.** Add only if word search proves too weak |
| Per-person permissions | Slite, Vectorize | **Leave for now.** A benchmark has one reader |
| Live ingestion from chat and tickets | Vectorize | **Leave for now.** The first environments have no such sources |
| Actions the brain can take | Foundry | **Leave.** Acting belongs to the harness |

## 7. How others use the words

| Term | Who uses it | What they mean | Levels it reaches | Read status |
|---|---|---|---|---|
| Semantic layer | dbt Labs; the Apache Ossie spec | Datasets, fields, relationships and metrics, compiled to queries | 1–2 | dbt post summary; Ossie repository description |
| Ontology | Palantir Foundry | "Semantic elements (objects, properties, links) and kinetic elements (actions, functions)" | 1–3, part of 4 | Documentation excerpts |
| Company brain | Slite, Vectorize, [NeuralTrust](https://neuraltrust.ai/blog/what-is-a-company-brain) | A persistent, shared memory that gathers company knowledge for people and agents | 1, parts of 3, mostly as text | Articles in part; one search summary |
| Context layer | Döhmen et al.; ktx | Knowledge an agent needs about the data, gathered from use, code and documents | 1–2 | Paper pages 1–3; README in part |
| Context graph | [Foundation Capital](https://ashugarg.substack.com/p/ais-trillion-dollar-opportunity-context), December 2025 | Decision traces: what happened in a case, under which policy and exception. Systems record what changed and rarely why | Part of 4 | Search summary only |
| Business world model | [Pang and Sayama](https://arxiv.org/pdf/2606.10044) | A model in which agents test action sequences and estimate effects under constraints | 4–5 | Search summary only |

- **No single term covers all five levels.** Our definition is the union. That breadth is a risk, and the levels are how we keep the first version small.
- **"Company brain" is a 2026 word.** Slite traces it to the personal second brain, enterprise search, context graphs, the LLM wiki, an open-source project called GBrain and a startup-funding request from mid-2026.
- **Dynamics is the least built part.** One [study](https://arxiv.org/html/2605.12178v1) proposes "discovery agents" that recover system dynamics at run time. Search summary only.
- **A [critique](https://www.forrester.com/blogs/context-graphs-are-a-convergence-not-an-invention/) that applies to us:** storing statements is never the hard part, fidelity is. This is why every statement carries a test.

## 8. Claims we have to validate

| # | Claim | How we test it | It is wrong if | When |
|---|---|---|---|---|
| C1 | A brain improves known work | Same tasks with and without a brain | The difference is inside run-to-run spread, on both pass rate and cost | Proof 1 |
| C2 | Structure matters | The same content as typed, tested statements against plain prose | Prose does as well | Proof 1 |
| C3 | Agents can build levels 1 to 3 | A discovered brain against a hand-written one; known joins recovered | The discovered brain is far behind, or costs more than it saves | Proof 2 |
| C4 | Tests keep a brain right | Plant wrong statements; run with and without checks | Checks do not catch them, or catching them changes nothing | Proof 2 |
| C5 | It works across agents | Same brain, a smaller model and a second agent | The gain disappears with another agent | After the proofs |
| C6 | It works across environments | Same builder, unchanged, on a second environment | It needs re-tuning to work | After the proofs |
| C7 | It works across tools | Export metrics and joins to a standard format and read them back | The export loses what made the statements useful | Later |
| C8 | Rules and constraints add value beyond meaning | Remove level 3 statements and rerun | Results do not change | Later |
| C9 | A brain makes open questions answerable | Inquiry tasks with and without a brain | No difference in findings that hold up | Proof 3 |
| C10 | Dynamics can be modelled and discovered | Needs an environment with event data | Not testable on the first benchmark | Open |
| C11 | One source of truth with derived views is enough | Run with pages and word search only | Agents cannot find what they need without a vector store | Proof 1 |
| C12 | The names are the same thing | Express a published semantic layer, an ontology and a context layer in our statement types | Something important in one of them has no place in our schema | Later |
| C13 | The brain keeps itself true after a change | Drift sets: change an environment in known ways | Stale statements go unnoticed, or repair costs more than rebuilding | Proof 4 |
| C14 | The brain improves from use | A learning curve scored on the test set | Gains show on development tasks only | Proof 4 |

## 9. Keeping the brain right: self-updating and self-improving

These are two different problems.

- **Self-updating** keeps the brain true as the organization changes: a column is renamed, a code gets a new meaning, a table is replaced.
- **Self-improving** makes the brain better from use: a task fails because a statement was missing or wrong, and the brain learns from it.

![The states of a statement and the three loops that move it](figures/fig14-statement-life.svg)

### 9.1 The life of a statement

| State | Meaning | Delivered to agents? |
|---|---|---|
| Candidate | Proposed, not yet checked | No |
| Tested | Its check passes | Yes |
| Endorsed | A person approved it | Yes, and it wins a conflict |
| Stale | Its check now fails, or what it points at changed | No |
| Retired | Could not be repaired, or was replaced | No, but kept |

Each statement carries two pairs of dates: when it was true in the organization, and when
the brain believed it. A replaced statement links to its replacement. So we can always ask
what the brain said on a given day.

### 9.2 Three loops

| Loop | Purpose | Triggered by | Steps |
|---|---|---|---|
| Refresh | Self-updating | The data version, the schema or the code changed; a scheduled recheck fails | Find the statements that point at what changed. Follow the graph to those built on them. Recheck. Mark stale. Rediscover only those |
| Learning | Self-improving | Failed development tasks; proposals from Engineer and Inquire; a person's correction; statements delivered but never used | Decide what was at fault: a missing statement, a wrong one, one not delivered, or the agent. Propose one small edit. Admit it only through the gate |
| Builder | Improving Discover itself | A plateau in what Discover finds | Change Discover's prompts or agenda with a fixed set of edit operations. A person approves |

### 9.3 Rules (*proposed*)

1. **The proposer never admits its own statement.** A deterministic check does, with a model from a different family as a second reader.
2. **Small edits, never a rewrite.** One statement is added, changed or retired at a time.
3. **Invalidate, never delete.**
4. **Follow the graph.** When one thing changes, everything built on it is rechecked.
5. **Deduplicate, do not summarize.** Merging statements into a shorter one loses detail.
6. **Prune delivery, not the store.** A statement that is delivered often and never used drops out of the brief. It stays in the brain.
7. **Only development traces feed learning.** Test and held-out results never do.
8. **A budget and a stop rule.** When gains flatten, the loop stops and reports.
9. **The builder loop cannot change its own edit operations.** People change those.
10. **Every change is a commit with its reason,** so any version can be restored.

### 9.4 Where these rules come from

| Source | What it shows | What we take | Read status |
|---|---|---|---|
| [ACE](https://arxiv.org/abs/2510.04618), ICLR 2026 | A context grown by small structured updates from execution feedback. It names "context collapse": a model that rewrites the whole context each time shortens it and loses detail | Rule 2 | Search summary only |
| A later critique of ACE | Its released code only appends, so the context keeps growing | Rule 6 | Search summary only |
| [Graphiti](https://github.com/getzep/graphiti) (Zep) | A contradicted fact is marked invalid with a timestamp and kept. Each fact has two timelines | Rule 3; the two pairs of dates | Search summary only |
| [MEME](https://arxiv.org/html/2605.12477) benchmark | Tests whether a dependent fact changes after the fact above it is updated | Rule 4 | Search summary only |
| A [memory-architecture paper](https://arxiv.org/pdf/2605.08538) | Merging memories reduced accuracy; "consolidation should deduplicate, not summarize" | Rule 5 | Search summary only |
| The Context Layer paper | A note decays when the table it cites is deprecated or renamed; a trust ladder of rumor, lore, canon | The stale state; the status ladder | Pages 1–3 of 5 |
| ktx | Re-ingests, removes duplicates and flags contradictions for review. We saw no learning from task results | The baseline behaviour | README, in part |
| Our own notes on ten self-improving systems | What to refuse: a maker checking its own work, mutators that rewrite themselves, improvement with no stop rule | Rules 1, 8 and 9 | Our notes |

### 9.5 How we would test it

Benchmarks do not change over time, so we have to make them change.

- **Self-updating: drift sets.** Copy an environment and change it in known ways: rename a column, change what a code means, move a table to a legacy schema, change a key's format, change a metric in the code. Then measure:
  - how many affected statements are marked stale, and how many false alarms there are;
  - how many dependent statements are caught;
  - how many are repaired correctly;
  - task results before the change, after it with no update, and after the update;
  - the cost and time to recover, against rebuilding the brain from nothing.
- **Self-improving: a learning curve.** Run rounds of learning on development traces and score each round on the test set. Report gain per round, regressions, brain size, and the share of admitted edits that still help on the test set. Compare with no learning and with admitting every proposal.

Benchmarks for memory that updates exist for chat assistants (LongMemEval, Memora, MEME). We
found none for a model of data. Search summaries only.

## 10. Where the view may not hold

- **Small environments.** If everything fits in one prompt, a brain adds little.
- **Specific tickets.** If a task statement already names tables and columns, there is little left to understand.
- **Strong models.** A capable agent can explore a warehouse cheaply by itself. The gain may be cost only.
- **Unwritten rules.** A rule that lives only in someone's head cannot be discovered from data, code or documents.
- **Breadth.** Five levels may be too wide to build well. Levels 1 to 3 may be one project and levels 4 and 5 another.

## 11. What we still have to settle

1. Is "interoperable" the right word for all three senses in section 1?
2. Are the statement types enough to hold a published semantic layer and a published ontology (claim C12)?
3. Which environment could ever test levels 4 and 5?
4. Which sources in sections 6 and 7 do we read in full first?
5. An action type, and a test for it that is not a query on today's data ([FRAMING.md](FRAMING.md) section 11, alpha A15).

Sources and their read status are also listed in [REFERENCES.md](REFERENCES.md).
