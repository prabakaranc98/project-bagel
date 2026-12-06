# Brain harness: system design

Status: **proposal, 2026-12-06.** Nothing is built. Choices marked *proposed* are not yet
decided. Phase 0 of `../_commons/FRAMEWORK.md`.

Related files: [README.md](README.md) (index), [FRAMING.md](FRAMING.md) (the problem, with
figures), [REFERENCES.md](REFERENCES.md) (benchmarks and sources), [EVAL.md](EVAL.md)
(evaluation spec), [DATA_CARD.md](DATA_CARD.md) (the data), [DECISIONS.md](DECISIONS.md) (log).

## 1. What we are building

A generic, open-source **harness** with two halves:

- **Develop a brain.** Fill a tested model of an organization's data from evidence. The model
  combines an ontology (things and relations) with a semantic layer (metrics and join logic).
- **Use a brain.** Hand it to agents doing engineering tasks and discovery tasks, and measure
  what it changes.

It is generic in three ways. The environment plugs in through an adapter, so the same harness
runs on any benchmark or warehouse. The brain plugs in through one interface, so a brain we
write by hand, a brain our loop discovers, and a brain built by another tool can all be
tested the same way. The task agent is an existing coding agent, held fixed.

```
 warehouse + dbt project ──► DISCOVERY LOOP ──► BRAIN (entries, each with a runnable check)
                                  ▲                      │ delivery: files or one search tool
                                  │                      ▼
   failed traces (dev only) ◄── VERIFIER ◄── TASK AGENT does one ticket in a sandbox
```

**Open-source projects that build and serve a brain already exist** (ktx, Wren AI, nao; see
[REFERENCES.md](REFERENCES.md) section 3). So the part of this harness most likely to be new
is the testing half: any brain, public benchmarks, held-out tasks, cost reported. *Proposed:*
build that half first and treat existing tools as brains under test.

## 2. Use cases

| # | Use case | Who it serves | Kinds of discovery it needs | Benchmark available | First version? |
|---|---|---|---|---|---|
| U1 | Put an agent onto an existing warehouse to take analytics-engineering tickets | Analytics engineer | Meaning, same-thing, connections, authority, rules | data-eng-bench, ADE-bench | **Yes** (*proposed*) |
| U2 | Build and fix pipelines | Data engineer | Connections, authority, rules | data-eng-bench, ADE-bench, Spider 2.0 dbt set | **Yes** (*proposed*) |
| U3 | Answer business questions | Analyst | Meaning, rules, authority | DAB, DABstep, SynthCorp (not released) | Later |
| U4 | Data science over a pile of files | Data scientist | What exists, meaning | KramaBench, DA-Code | Later |
| U5 | Open discovery: explain, predict, explore | Manager, analyst | All descriptive kinds, then hypotheses and tests | DiscoveryBench, InsightBench | Later |
| U6 | Merge two systems after a migration or acquisition | Data architect | Same-thing, connections | None found | No |
| U7 | Data quality and governance | Data steward | Rules, what is risky | None found | No |
| U8 | Trace an order through a factory: order, work order, lot, sensor | Plant or quality engineer | Same-thing across systems, connections, process, causes | None found (AssetOpsBench covers maintenance only) | No |

U1 and U2 share one benchmark and one harness, which is why they come first. The kinds of
discovery are mapped in [2-semantic-discovery/PROBLEM.md](2-semantic-discovery/PROBLEM.md).

## 3. Generalization

**What should not transfer:** the content of a brain. It describes one organization.

**What should transfer:** the entry schema, the tools, the discovery procedure, the delivery
modes and the evaluation protocol.

| Step | Question | How to test | Cost |
|---|---|---|---|
| G1 | Across tasks in one warehouse | Build on development tasks, score on held-out tasks | Built into the plan |
| G2 | Across task families | Per-category results: analytics, fixes, dimensional models, engineering | Free; small groups (9 and 13 tasks) give wide intervals |
| G3 | Across models and agents | Same brain, a smaller model and a second agent | One more run per setting |
| G4 | Across environments | Same procedure, unchanged, on ADE-bench's 10 projects | A second adapter |
| G5 | Across data shapes | A lake of files (KramaBench) needs different evidence tools | New tools |
| G6 | Across domains | Manufacturing has no ready benchmark | A separate build |

*Proposed measure:* gain on the new environment with no re-tuning, divided by gain on the
home environment. With one environment there is no generalization claim. G4 is the minimum.

## 4. Objects

Four families. The brain holds the second. It points at the first and never copies it.

### 4.1 Data objects (they exist in the environment)
| Object | Example in data-eng-bench |
|---|---|
| Source system | sap, sfdc, wms, pos, procurement, inventory (folder names in the shipped project) |
| Schema, table, column | 19 schemas, 579 source tables, about 8,000 columns (publisher's figures) |
| Transformation model | 1,526 staging, 41 intermediate and 786 mart SQL files (our count from the listing) |
| Macro, snapshot, seed, test | Present in the shipped project |
| Lineage edge | Model-to-model and source-to-model references |
| Document | None ship with this benchmark. SynthCorp has them |
| Query log, event log | None ship |

### 4.2 Semantic objects (what the brain asserts)
| Type | Says | Discovery kind |
|---|---|---|
| Entity | "A customer is a thing we track" | Meaning |
| Key | "This column identifies one customer; one row is one order line" | Structure |
| Relationship | "Order lines join products on this key, many to one" | Connections |
| Identity link | "This ID in one system is that ID in another, under this mapping" | Same-thing |
| Attribute | "This column is the net price in cents; status 7 means cancelled" | Meaning |
| Metric | "Revenue is this expression with these filters" | Rules |
| Rule | "Exclude test accounts"; "this column is never null" | Rules |
| Authority | "This table is the source of truth for stock; that one is a stale copy" | Authority |
| Process step | "An order moves through these states in this order" | Process (later) |

Every entry carries the same fields. The names below are illustrative and were not read from
the warehouse.

```yaml
id: rel.order_line__product
type: relationship
statement: "Each order line refers to exactly one product."
anchors: [orders.order_lines.product_id, product.products.product_id]
evidence:
  - kind: profile          # profile | code | lineage | document | trace | human
    ref: evidence/profile/orders.order_lines.json
check: |                   # passes when it returns zero rows
  select l.product_id from orders.order_lines l
  left join product.products p using (product_id)
  where p.product_id is null
status: tested             # candidate | tested | endorsed | retired
found_by: discovery-run-0007
valid_for: retail.duckdb@<file hash>
cost_usd: 0.04
```

Two rules for entries (*proposed*):
- An entry states something about the warehouse, never about a ticket.
- An entry without a passing check stays a candidate and is not delivered.

How this envelope relates to existing formats is in [FRAMING.md](FRAMING.md) section 7.

### 4.3 Context objects (what reaches the model)
Built from semantic objects at run time. This is where context engineering happens.

| Object | What it is | When used |
|---|---|---|
| Index | One short file listing what the brain covers | Always in view |
| Card | Summary of one table or entity | Read on demand |
| Brief | The few entries chosen for one ticket | Start of a task |
| Tool response | Answer from a brain search | During a task |
| Annotated schema | Descriptions written into the project's schema files | Standing |
| Materialized rule | A view or macro that encodes a rule | Standing |
| Worked pattern | A short SQL example | On demand |

Each delivered piece cites the entry it came from, so a trace can show which entries were
used.

### 4.4 Run objects (the record)
Run, trial, trace (every tool call), verdict (per assertion), cost record (tokens, dollars,
wall time), failure label, brain edit proposal, brain version. Every record is keyed by task,
brain version, agent configuration and run number.

## 5. Data layers

![Six layers and which run modes read and write them](figures/fig7-layers-and-run-modes.svg)

| Layer | Holds | Lives in | Written by | Changes? |
|---|---|---|---|---|
| L0 Source data | The warehouse file | Benchmark image | Publisher | Read-only |
| L1 Transformation code | The shipped dbt project | Benchmark image; a copy per trial | Publisher; task agent inside its sandbox | Per trial |
| L2 Evidence | Profiles, lineage graph, value overlaps, query results | `evidence/` | Tools, no model involved | Regenerable |
| L3 Brain | Entries and their checks | `brain/` under git | Discovery loop, improvement loop, people | Versioned |
| L4 Context | Index, cards, briefs | Built per run from L3 | Delivery component | Derived |
| L5 Runs | Traces, verdicts, cost, labels | `runs/` | Harness | Append-only |

## 6. Components

| Component | Job | Lean first form | Left out at first |
|---|---|---|---|
| Environment adapter | Run one ticket in a sealed sandbox and score it | data-eng-bench on DuckDB through its runner, Harbor | ADE-bench adapter; Snowflake variant |
| Brain interface | Let any brain be delivered and tested the same way | A folder of entries plus an index file | A tool-server interface |
| Evidence tools | Let an agent look at data and code | Five tools: read-only SQL, profile a table, read the project and its lineage, search the brain, write an entry | Documents and query logs (none ship) |
| Brain store | Hold entries, run checks, version them | YAML files in git and one script that runs every check | Graph or vector database, permissions |
| Discovery loop | Fill the brain under a budget | One agent, one prompt: pick a target, gather evidence, write an entry and its check, run the check | Several agents; discovery that sees tickets |
| Delivery | Choose what reaches the task agent | Mode A: brain folder plus index file | One search tool; views, macros, schema annotation |
| Task agent | Do the ticket | An existing coding agent with a pinned configuration | A custom agent |
| Run store | Keep traces, verdicts and cost | The runner's output parsed into one table | Dashboards |
| Improvement loop | Turn failed development traces into tested edits | By hand on ten failures first, then scripted | Automatic promotion |
| Meta loop | Tune the discovery procedure | Not built | All of it |

Files come first as the delivery mode for a reason. ADE-bench notes that DuckDB does not
allow several connections at once, which rules out its tool-server plugin on DuckDB. A brain
delivered as files has no such limit.

## 7. Run time

Three modes. They never share a container.

| Mode | When | Sees | Produces | Limits |
|---|---|---|---|---|
| Build | Before any ticket | Warehouse (read-only), shipped project | Brain version N | Token, dollar and time budget set in advance |
| Task | Per ticket | Ticket text, sandbox, brain (read-only) | Edited project, trace, verdict | Benchmark limit is 3 hours per task; a shorter limit must be reported |
| Improve | After development runs | Development traces and verdicts only | Proposed brain edits | An edit is kept only if all checks pass and the development score does not drop |

Isolation rules (*proposed*):
- Build mode cannot read any task's `solution/` or `tests/` folder. Both ship in the repository.
- Held-out task results never enter improve mode.
- The web is closed to the task agent during a run, as the benchmark's own config does.
- The brain is read-only in task mode at first. Letting the task agent write back is a later option, because it can carry answers from one ticket to another.

Pinned and recorded for every run: model identifier, agent version, runner version, benchmark
revision, brain version, time limit, number of concurrent trials, and exactly what context
the agent was given.

**How the brain reaches a task (not yet tested).** In data-eng-bench every task image starts
from one shared base image, so a base image with a brain folder added would reach all tasks
with none edited. In ADE-bench a plugin set already does this job.

## 8. Evaluation

Full spec in [EVAL.md](EVAL.md). In short:
- Five settings on the same tasks: no brain; mechanical profile cards; a small hand-written brain; a brain built by an existing open-source tool; a brain our loop discovers.
- The primary measure is the share of held-out tasks resolved, averaged over three runs. Cost per task is reported beside it.
- The 30-task subset is for development. The other 73 tasks are held out.
- The brain has its own tests: every entry's check must pass.

## 9. Environment setup and what it takes

Checked on this machine on 2026-12-06.

| Need | State |
|---|---|
| Docker | Installed (29.5.3), with 8 GB of memory assigned |
| uv | Installed |
| Git LFS | **Not installed** |
| Harbor (the runner) | **Not installed.** `uv tool install harbor`, version 0.21.0 or newer |
| Model API key | Needed in the benchmark's `.env` |
| Disk | **14 GB free.** Each task asks for 10 GB of storage, so this is too little |
| Memory | Each task asks for 8 GB and 2 CPUs. With 8 GB assigned to Docker, run one task at a time. The machine has 24 GB, so two at a time is possible after raising Docker's share |

Commands from the benchmark's README (not run here):

```bash
uv tool install harbor
git lfs pull                                  # fetches retail.duckdb, about 489 MB
cp .env.example .env                          # add the model API key
docker build base-image/ -t ghcr.io/snowflake-labs/data-eng-bench-base:1.0.0
harbor run --config configs/data-eng-bench-duckdb.claude-code.yaml --path tasks -i dbt-fix-division-by-zero
harbor run --config configs/data-eng-bench-duckdb.claude-code.yaml --path tasks $(sed 's/^/-i /' configs/fast-30.txt)
```

**Cost, estimated from the publisher's figures.** Snowflake reported $0.36 to $2.96 per trial
in August 2026, depending on model and agent. Our costs will differ.

| Block | Trials | Estimate |
|---|---|---|
| One setting on the 30 development tasks, 3 runs | 90 | $32 to $266 |
| Five settings on development | 450 | $161 to $1,332 |
| Three settings on the 73 held-out tasks, 3 runs | 657 | $235 to $1,944 |
| Discovery loop | Unknown | Capped by a budget set in advance |

**Proposed layout**, following the framework:

```
brain/        entries as YAML, under git
evidence/     regenerable profiles and lineage (ignored by git)
src/          adapters, tools, brain store, discovery loop, delivery
eval/         split files, run configurations
notebooks/    one notebook per experiment, reading runs/
runs/         traces and verdicts (ignored by git)
external/     benchmark checkouts (ignored by git)
```

## 10. Build order

Each step ends in a result that stands alone.

| Step | Work | Result |
|---|---|---|
| 0 | Name who it serves, pin the question, choose the primary measure, freeze the task split | Phase 1 gate |
| 1 | Read the ktx repository; read twenty more task statements | Whether to build a brain or test existing ones first |
| 2 | Set up the environment; run one task end to end | Proof the harness works here |
| 3 | No-brain baseline on the 30 development tasks, 3 runs | Pass rate, cost, run-to-run spread |
| 4 | Evidence tools; mechanical profile cards | A baseline with no model in the loop |
| 5 | Hand-written brain, written in one day | Whether a brain can help at all here |
| 6 | An existing open-source tool's brain, on the same tasks | Whether the problem is already solved well |
| 7 | Our discovery loop under a fixed budget | Discovered against hand-written against existing against none |
| 8 | One held-out run of each frozen setting | The reportable number |
| 9 | Improvement loop on development traces | Whether loop edits survive on held-out tasks |
| 10 | Same procedure on a second environment | First generalization evidence |

**Stop rule:** if the hand-written brain in step 5 does not beat the baseline by more than the
run-to-run spread, on pass rate or on cost, this benchmark does not need a brain. Change the
environment or the question before building the discovery loop.

**A reason the stop rule may fire.** In the two task statements we read, the ticket gives the
exact output columns and one names its source table. If most tickets are that specific, the
agent has little to discover here, and ADE-bench's vaguer prompt variants become the better
test.

## 11. What each part answers in the field

| Part | Open problem it addresses | Source, read status |
|---|---|---|
| Discovered brain | Context as "a discovery problem rather than a definition problem"; how to get the signals that decide data modeling | Döhmen, Matson, Tigani 2026; pages 1–3 of 5 |
| Brain store with checks | What agents should store about data and how to keep it current | Liu et al., CIDR 2026; excerpts |
| Failure labels | Telling apart search, planning, analysis and stopping failures | Wijaya et al. 2026 (SANA); abstract only |
| Context settings across model tiers | Already measured with retrieved documents on synthetic estates | Zhang et al. 2026 (SynthCorp); abstract and excerpts |
| Explainable entries | Discovery results that can be explained | Freire et al. 2025, §5.1; read in part |

Not verified: whether a comparison of no brain, a hand-written brain, an existing tool's brain
and a discovered brain, with a held-out split and cost accounting, already exists.

## 12. Still to look into

- **Freshness.** Entries go stale when the schema changes. Each entry is tied to one data version; re-running checks is the first defense.
- **Leakage.** Entries that encode a ticket's answer. A lint rule plus the isolation rules above.
- **Contamination.** The benchmark is public and may be in model training data.
- **Granularity.** Too many small entries overwhelm delivery; too few large ones cannot be tested.
- **Conflicts.** Two entries that disagree. Checks settle some; the rest need a person.
- **What data alone cannot show.** Rules that live in memos or in people. This benchmark ships no documents.
- **Negative knowledge.** Pitfalls and stale tables are entries too.
- **Cost accounting.** Discovery cost is paid once and spread over every later task; report both.
- **Human review.** When a person must endorse an entry, and how much time that takes.
- **Permissions.** Who may see which entry. Out of scope at first.
- **Safety of actions.** Discovery uses read-only SQL only.
- **License and name.** Apache-2.0 would match both benchmarks. The harness has no name yet.

## 13. Open decisions

1. Who the first version serves, and the moment they would use it.
2. The first question to pin.
3. Build our own brain builder first, or test existing ones first (section 1).
4. Primary measure: pass rate or cost.
5. Task agent and model tiers to run.
6. Budget for runs and for discovery.
7. Whether discovery may read development tickets, or no tickets at all.
8. Domain after the first environment: enterprise, manufacturing, or NYC civic data.
