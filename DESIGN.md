# Brain harness: system design

Status: **proposal, 2026-12-06.** Nothing is built. Items marked **decided** are settled.
Items marked *proposed* are not. Phase 0 of `../_commons/FRAMEWORK.md`.

Related files: [README.md](README.md) (index), [BRAIN.md](BRAIN.md) (the brain),
[BANK.md](BANK.md) (environments and tasks), [ALPHA.md](ALPHA.md) (what we add),
[EVAL.md](EVAL.md) (evaluation), [FRAMING.md](FRAMING.md) (the problem),
[REFERENCES.md](REFERENCES.md) (sources), [DECISIONS.md](DECISIONS.md) (log).

## 1. What we are building

One generic, open-source project with **two components**.

- **The brain** is an interoperable semantic model of an organization, kept as one portable
  folder. It is specified in [BRAIN.md](BRAIN.md).
- **The harness** uses the brain to do work, connects to an organization or a benchmark
  environment, and proves on benchmarks whether the idea holds. This file specifies it.

**Decided:**
- **We build our own setup.** Our own agents, our own harness, our own brain store.
- **Very few outside tools.** LangGraph and LangChain for the agents. Nothing else for agent logic.
- **Three operations:** Discover, Engineer, Inquire.
- **Benchmarks are the proof.** Every claim is shown on a benchmark or it is not claimed.

| Operation | What it does | Fixed in advance | Output |
|---|---|---|---|
| **Discover** | Fills and repairs the brain from evidence | The environment and a budget | A brain version |
| **Engineer** | Does known work on a ticket: build, fix, automate | The goal and the check | A built thing that passes or fails |
| **Inquire** | Answers open questions: explain, explore, decide | Sometimes a question; never the answer | A finding, and how sure we are |

Existing open-source tools that build a brain (ktx, Wren AI, nao) are not dependencies. At
most they are something to compare against. See [REFERENCES.md](REFERENCES.md) section 3.

## 2. The stack

| Need | Choice | Why |
|---|---|---|
| Agent graphs | LangGraph (`StateGraph`, checkpointer, `Send`, `interrupt`) | **Decided.** Resumable runs, parallel fan-out, a pause for a person to endorse a statement |
| Model calls, tools, typed output | LangChain (chat models, `@tool`, structured output) | **Decided.** One interface, so model tiers and families can be swapped |
| Model access | OpenRouter for most models; OpenAI and others directly where needed | **Decided.** One key reaches many model families, which the verify role needs. Keys go in `.env` |
| Reading the data | The environment's own engine. DuckDB for the first benchmark | Required by the benchmark |
| Sandbox | Docker, with each benchmark's own image | Required for comparable scores |
| The hidden check | Each benchmark's own verifier | Required for comparable scores |
| Brain store | YAML files in git, typed with Pydantic | *Proposed.* No database to run |
| Search over the brain | File listing and keyword search | *Proposed.* Add embeddings only if this proves too weak |
| Traces | Local JSON-lines files | *Proposed.* No hosted service |
| Experiments | One YAML file per experiment, one notebook per result | *Proposed* |

Left out on purpose: vector databases, graph databases, agent frameworks other than
LangGraph, hosted tracing, and other people's context layers.

## 3. Two components and what connects them

![The organization, the harness and the brain, joined by two sets of connectors](figures/fig9-modules.svg)

### 3.1 Inside the brain
Six layers and ten modules, described in [BRAIN.md](BRAIN.md) sections 3 to 5. The brain
holds no connection to the organization and takes no action.

### 3.2 Inside the harness

| Module | Job | First form |
|---|---|---|
| `connect/` | Environment connectors: query engine, transformation code, files, documents, sandbox shell, task format | The three that data-eng-bench needs |
| `adapters/` | One per environment. Each answers the same five questions: fingerprint, probe, tasks, a read-only query function, verify | **Exists** for the mini-shop. The probe lives here |
| `evidence/` | Tools that look at data and code through the connectors | Read-only SQL, table profile, lineage reader, file reader |
| `kit/` | What every agent has: the meter and limits, one piece of middleware for trace, meter and limits, the `sql` tool, a scripted model for offline tests | **Exists** (section 18.8) |
| `discover/` | Fill and repair the brain | **Exists** two ways: a mechanical baseline with no model, and an agent on the floor of the kit with a `propose` tool. The agent has run with a scripted model only |
| `engineer/` | Do a ticket in a sandbox | One graph around a tool loop |
| `inquire/` | Answer an open question | Designed here, built after the first two proofs |
| `deliver/` | Build what an agent sees from the brain | A brief per ticket; the brain packed as a skills folder |
| `tasks/` | Named task lists with fixed splits | YAML and CSV files |
| `runner.py`, `trace.py`, `diagnose.py` | Run one attempt, record every step, read the trace for trouble | **Exist** (section 17). An experiment file comes later |
| `eval/` | The nouns of evaluation, scoring, and the one-change rule | **Exists** ([EVAL.md](EVAL.md) section 7) |
| `improve/` | The refresh, learning and builder loops that keep the brain right ([BRAIN.md](BRAIN.md) section 9) | By hand first |

### 3.3 The two sets of connectors
- **Environment connectors** join the harness to an organization or a benchmark. They are listed in [BANK.md](BANK.md) section 4.
- **Brain connectors** join the harness to a brain. They are the calls in [BRAIN.md](BRAIN.md) section 5.
- **The brain never touches the organization directly.** When a statement's test must run, the harness hands the brain a function that runs a query. This is what lets one brain work with any harness, and one harness with any environment.

### 3.4 How the harness uses the brain

![Five ways to use a brain along the timeline of one task](figures/fig13-using-the-brain.svg)

Handing an agent some brain tools and hoping it calls them is the weakest way to use a brain.
*Proposed:* the graph uses the brain wherever a rule can decide, and the model is asked only
for what needs judgement.

| Way | Who decides | What happens | Where it lives |
|---|---|---|---|
| Push | The harness | A node picks the statements this ticket needs and puts them in front of the model | The `brief` node |
| Pull | The model | The agent calls a brain tool when it thinks it needs one | Tools |
| Compile | The model picks, the brain computes | The agent names a metric, its dimensions or a join path. Code writes the query from tested statements | A `compile` tool |
| Constrain | The harness | Every query the agent writes is checked against the brain before it runs. Untested joins and retired tables are flagged | A guard on the query tool |
| Verify | The harness | The brain's rules run as tests on the agent's output | The `self_check` node |

- **Division of labour.** The model reads the ticket, chooses and writes. The brain's graph, compiler and checks do what can be computed. This is the neural and symbolic split, placed in the graph and not left to the model.
- **Evidence for leaning this way.** dbt Labs reports 98 to 100% with a compiled semantic layer against 84 to 90% for free-written SQL, on 11 questions. The Context Layer paper found notes reachable through a tool added 0.3 points, while moving logic into views added 10.5. Both are small studies.
- **A tool server is for other people's agents.** Inside our harness these are direct calls.
- **It is a variable to test,** not a settled answer: pull only, against push and verify, against all five.

## 4. The three operations as graphs

Each operation is one LangGraph `StateGraph`. They share a small, fixed set of node kinds:
`plan`, `act`, `check`, `write`, `fallback`, `finish`. A new node kind is an exception that
has to be justified.

**Rules that hold for all three** (*proposed*):
- **One tool, one verb.** No tool that finds, creates and updates in one call.
- **Each agent gets the fewest tools its job needs.** The allowed set is written down and checked in code before the graph is compiled.
- **Guards are structural.** A forbidden path is not mounted. We do not rely on the model refusing.
- **Errors are written for the agent.** A failed query returns the engine's message, not a stack trace.
- **Three model roles:** a cheap model to explore, a strong model to reason, and a strong model from a different family to verify.
- **Every run is checkpointed,** so a long build can stop and resume.

### 4.1 Discover

| | |
|---|---|
| State | The environment profile, an agenda of targets, gathered evidence, candidate statements, the budget left |
| Nodes | `agenda` picks the next target. `gather` collects evidence. `propose` writes a statement and its check. `check` runs the check. `verify` reviews it with a different model. `commit` saves it as tested or as a candidate |
| Fan-out | `Send` runs `gather` for many tables at once |
| Tools | Read-only SQL, profile a table, read the project and its lineage, read the brain, write a statement |
| Model roles | Explore for `gather`, reason for `propose`, verify for `verify` |
| Stops when | The budget is spent or the agenda is empty |
| Person in the loop | `interrupt` pauses for a person to endorse a statement. Optional |

### 4.2 Engineer

| | |
|---|---|
| State | The ticket, a brief from the brain, a plan, the edits made, self-check results |
| Nodes | `brief` picks the statements that matter for this ticket. `plan` outlines the work. `act` edits files and runs commands in the sandbox. `self_check` tests the result against the brain's rules. `finish` hands over |
| Tools | Search and read the brain, compile a metric or join path into a query, run a command in the sandbox, read and write a file in the sandbox |
| How the brain helps | Four times: the brief at the start, the compile tool and the query guard while working, and checks at the end. A rule such as "revenue excludes test accounts" becomes a query run on the agent's own output |
| Where it runs | The agent runs outside the sandbox and acts inside it through its tools |

### 4.3 Inquire (designed now, built later)

| | |
|---|---|
| State | A question or none, hypotheses, tests run, findings |
| Nodes | `frame` restates the question in the brain's vocabulary, or proposes questions from gaps and anomalies. `hypothesize` writes candidate explanations. `test` runs queries and comparisons using joins the brain has tested. `judge` decides whether the evidence supports each one, and how strongly. `record` saves the finding and proposes statements |
| Tools | Search and read the brain, read-only SQL, a statistics tool |
| Limit | Stored data allows observation only. A true experiment needs a live process |

Engineer and Inquire may propose statements. Only Discover's `check` admits them.

### 4.4 What each agent does when something fails

| Failure | Behaviour |
|---|---|
| A tool times out | Retry once. Then return a partial result and name what was missing |
| A statement's check fails | Keep it as a candidate. Never deliver it |
| The budget runs out | Stop, save state, report coverage reached |
| Low confidence | Say so in the output. Do not guess |
| A capability is missing | Record it as a blocker in the profile. Do not work around it silently |

## 5. Environments, and how the harness configures itself

An **environment** is a benchmark or a warehouse. An **adapter** answers five questions for
the harness:

1. How do we start a sealed sandbox for one task?
2. How do we give an agent extra files or tools?
3. How do we run the hidden check and read its verdict?
4. What may the builder see, and what is sealed?
5. Where do cost and trace records come from?

The sandbox image and the check stay the benchmark's own. Everything around them is ours.

**The probe** makes the harness fit a new environment by itself. It is a fixed inspection
with a budget, run before anything else:

| Step | Finds out | How |
|---|---|---|
| 1 | The task format and the sealed paths | Looks at the file layout |
| 2 | Which query engines exist, and whether they answer | Connects and lists schemas |
| 3 | Size: schemas, tables, columns, row counts | Metadata queries |
| 4 | Whether transformation code exists, and its layers | Reads the project files |
| 5 | Whether documents, query logs or event data exist | Looks for them |
| 6 | What each task needs: CPU, memory, storage, time limit, web policy | Reads the task settings |
| 7 | A few sample rows from a few tables | Bounded queries |

It writes a **profile**, then the harness configures itself from it:

- Which kinds of discovery are possible. With no event data, process discovery is off. With no documents, rules from documents are off.
- Which evidence tools are switched on.
- How large the budgets are, scaled to the size found.
- How many tasks can run at once on this machine.
- Any blockers. With a blocker, the harness stops and reports. It does not continue around it.

The probe is cached. The same environment gives the same profile without new work.

**What we know about the first two environments** (from reading, not from a probe):

| | data-eng-bench | ADE-bench |
|---|---|---|
| Data | One warehouse: 579 source tables, 19 schemas | Ten small projects |
| Code | 1,526 staging, 41 intermediate, 786 mart SQL files | 2 to 57 models per project |
| Documents, logs, events | None | None |
| Sealed | Each task's `solution/` and `tests/` | Each task's solution script and seeds |
| Giving an agent extra files | A shared base image under every task. Not tested | Built in, as "plugin sets" |
| Ticket detail | High in the two we read | Variants with less detail exist |
| Per task | 2 CPUs, 8 GB memory, 10 GB storage, 3 hours | Not checked |

**What we take from Harbor.** Harbor is the open-source runner behind data-eng-bench
(Apache-2.0). We read its README, six documentation pages and its file listing.

| Harbor idea | What it is | What we do with it |
|---|---|---|
| Task format | A folder: `instruction.md`, `task.toml`, `environment/`, `solution/`, `tests/` | **Adopt as our task format.** Our task connector reads it |
| Adapters | 85 benchmarks ported into that format, including ADE-bench, Spider 2.0 dbt, DABstep, DA-Code, KramaBench, BIRD and CRMArena | One connector reaches most of the environment bank |
| Task, dataset, trial, job | One attempt at one task is a trial; a job is many trials | Use the same words for our runs |
| Verifier and reward | The task's own tests write the verdict | We read the verdict. We never rescore a benchmark task ourselves |
| Trajectory format | One JSON record of messages, tool calls, observations and metrics per trial | **Write our traces in this format,** so other tools can read them |
| Skills | A folder of context files uploaded into the sandbox for any agent | One way to deliver a brain to any agent |
| Custom agents | An agent can run inside the sandbox, or outside it and act through an interface. There is a LangGraph integration | Our agents run outside and act inside |
| Parity experiments | Each adapter is checked against the original benchmark's numbers | Our trust level T3 in the bank |

We adopt Harbor's formats, and since 2026-12-08, when we decided the stack, its runner too
for benchmark tasks (section 20.8). It is the fastest way to a first verdict and to parity
with published numbers. It stays outside our dependencies: it is installed as a tool, and
only `harness/harbor_agent.py` imports it.

## 6. Task sets

A task set is a named list of tasks from one environment, with a fixed split.

| Field | Meaning |
|---|---|
| Operation | Engineer, Inquire or Discover |
| Split | Development, test or held-out |
| Tags | Category, difficulty, how much the ticket gives away |

Three kinds of task set:

- **Taken from a benchmark.** For example the 103 data-eng-bench tasks, split three ways.
- **Varied from a benchmark.** The same tasks with vaguer tickets, where a brain should matter more.
- **Derived from the environment.** For Discover: hide the joins and keys that the shipped code already uses, and score how many the builder recovers. No hand labels are needed. *Proposed, and not yet checked against the project files.*

## 7. One project, many experiments

![Five slots: environment, task set, brain, agent, evaluation](figures/fig10-experiment-slots.svg)

Every experiment is one file that picks one item per slot, states its question and sets a
budget. The semantic-layer work, the discovery work, the data-engineering work and later the
data-science work are all choices of slots in the same project.

```
envs/<name>/                adapter, and profile.yaml written by the probe
tasks/<name>.yaml           task ids, split, tags
brains/<env>/<brain-id>/    statements, and a manifest saying how the brain was made
agents/<name>.yaml          graph, tools, model per role, limits
experiments/<id>.yaml       one choice per slot, the question, the budget
runs/<id>/                  traces, verdicts, cost (ignored by git)
notebooks/<id>.ipynb        the result of one experiment
src/brainharness/brain/     the brain: schema, store, checks (exists)
src/brainharness/harness/   the harness: connectors so far; agents, probe, runner come next
src/brainharness/workbench/ code that builds synthetic environments (exists)
workbench/                  synthetic environments, kept apart from benchmarks
external/                   benchmark checkouts (ignored by git)
```

## 8. Objects

Four families. The brain holds the second. It points at the first and never copies it.

- **Data objects** exist in the environment: source systems, schemas, tables, columns, transformation models, lineage edges, documents, logs.
- **Semantic objects** are what the brain asserts. Types: entity, key, relationship, identity link, attribute, metric, rule, authority, process step. They map to the levels in [BRAIN.md](BRAIN.md).
- **Context objects** are what reaches a model: an index, cards, a brief, a tool response. Each cites the statement it came from.
- **Run objects** are the record: trial, trace, verdict, cost, failure label, proposed edit, brain version.

A statement, with illustrative names:

```yaml
id: rel.order_line__product
type: relationship
level: 2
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

Two rules (*proposed*): a statement is about the environment, never about a ticket. A
statement without a passing check is not delivered.

## 9. Data layers and run modes

![Six layers and which run modes read and write them](figures/fig7-layers-and-run-modes.svg)

| Mode | Operation | Sees | Never sees |
|---|---|---|---|
| Build | Discover | The data, read-only, and the shipped code | Any task, solution or test |
| Task | Engineer, Inquire | One ticket, its sandbox, the brain read-only | Other tasks, solutions, tests, the web |
| Improve | The loops | Development traces and verdicts | Test and held-out results |

Recorded for every run: models, agent file, benchmark revision, brain version, limits, and
exactly what the agent was given.

## 10. Evaluation

![Eight things we evaluate](figures/fig11-evaluation-map.svg)

The full map, the splits and the rules are in [EVAL.md](EVAL.md). The environments and tasks
we can use are in [BANK.md](BANK.md). What we claim as our own contribution is in
[ALPHA.md](ALPHA.md).

## 11. Proof of concept

Five proofs, in order. Each is small, runs on a benchmark and can fail.

| | Question | Environment and tasks | What we compare | The effect we look for |
|---|---|---|---|---|
| **P0** | Does our setup run a task end to end? | data-eng-bench, one task | Our Engineer agent, no brain | A verdict from the hidden check, a trace and a cost |
| **P1** | Does a brain improve known work? | data-eng-bench, 30 development tasks | No brain; the same content as prose; a hand-written brain | More tasks resolved, or the same at lower cost and fewer exploratory queries |
| **P2** | Can Discover build the brain? | The same tasks, plus joins hidden from the shipped code | A discovered brain against the hand-written one | Most hidden joins recovered; task results close to the hand-written brain |
| **P3** | Does a brain help open questions? | To choose: DABstep or InsightBench | Inquire with and without a brain | More findings that hold up |
| **P4** | Does the brain keep itself right? | data-eng-bench, changed in known ways; development traces | Refresh against rebuilding; learning against none | Stale statements caught and repaired; gains that hold on the test set |

**Two safeguards for P1.**
- **A reference agent.** We also run one existing coding agent on the same tasks. If our Engineer agent is far weaker than it, P1 measures our agent, not the brain.
- **A stop rule.** If the hand-written brain does not beat no brain by more than the run-to-run spread, on pass rate or cost, this benchmark does not need a brain. We then try vaguer tickets or another environment before building Discover.

**Why P1 may fail on this benchmark.** In the two task statements we read, the ticket gives
the output columns exactly and one names its source table.

## 12. Setup, and what it takes

Checked on this machine on 2026-12-06.

| Need | State |
|---|---|
| Docker | Installed, with 8 GB of memory assigned |
| uv, Python 3.13 | Installed |
| Git LFS | **Not installed.** Needed to fetch the 489 MB warehouse file |
| Disk | **14 GB free.** One task asks for 10 GB of storage |
| Memory | One task asks for 8 GB. One task at a time until Docker gets more |
| Model keys | Names are in `.env.example` |

- **Cost of our own agents is unknown.** P0 measures it. For orientation only, the publisher reports $0.36 to $2.96 per trial for existing coding agents.
- **Settled 2026-12-08:** we call Harbor's runner for benchmark tasks, with our agent as a custom agent. Our own runner stays for fast development runs on the same questions, and the two judges were compared (section 20.8).
- **Keys:** OpenRouter, OpenAI and one more platform will be supplied. They go in `.env`.

## 13. Use cases

| # | Use case | Operation | Benchmark | When |
|---|---|---|---|---|
| U1 | Analytics-engineering tickets on an existing warehouse | Engineer | data-eng-bench, ADE-bench | P1 |
| U2 | Building and fixing pipelines | Engineer | data-eng-bench, ADE-bench | P1 |
| U3 | Building the semantic layer and ontology of a warehouse | Discover | Derived task sets | P2 |
| U4 | Answering business questions | Inquire | DAB, DABstep | P3 |
| U5 | Data science over files | Engineer, Inquire | KramaBench, DA-Code | Later |
| U6 | Explaining a change; finding what is not measured | Inquire | DiscoveryBench, InsightBench | Later |
| U7 | A factory brain: orders, work orders, lots, sensors | All three | None found | Needs its own environment |

## 14. Generalization

What should transfer is the procedure, the statement schema, the tools and the evaluation.
A brain's content should not: it describes one organization.

| Step | Question | Test |
|---|---|---|
| G1 | Across tasks | Development to held-out |
| G2 | Across task families | Results per category |
| G3 | Across models and agents | Same brain, another model, another agent |
| G4 | Across environments | Same builder, unchanged, on ADE-bench |
| G5 | Across data shapes | A lake of files |
| G6 | Across domains | Manufacturing, when an environment exists |

With one environment there is no generalization claim. G4 is the minimum.

## 15. Risks and things still to look into

- **Scope.** Our own agents, harness and brain together are a lot. The proofs are ordered so that each one stands alone.
- **The Engineer agent is the most generic part.** It is closest to plumbing. We keep it lean and measure it against a reference agent.
- **Prior work.** Tools that build a brain exist. Why build anyway: our definition is wider, every statement is tested, and we cover engineering and inquiry. That reasoning is itself a claim to validate.
- **Leakage.** A statement that encodes a ticket's answer. A lint rule, plus the sealed paths.
- **Contamination.** Public benchmarks may be in model training data.
- **Freshness.** Statements go stale when the schema changes. Each is tied to one data version.
- **Conflicts.** Two statements that disagree. Checks settle some; the rest need a person.
- **License and name.** Apache-2.0 would match both benchmarks. The harness has no name yet.

## 16. Open decisions

1. Who the first version serves, and the moment they would use it.
2. The first question to pin: P1 as written, or another.
3. Primary measure for P1: tasks resolved, or cost.
4. Models for the three roles, and the reference agent.
5. Budgets for P0 to P2.
6. Settled 2026-12-08: Harbor's runner for benchmark tasks (section 20.8).
7. The environment for P3.
8. Domain after the proofs: enterprise, manufacturing, or NYC civic data.
9. Whether to depend on the `deepagents` package, or keep building with `create_agent` and LangChain's own middleware (section 18.6).
10. One `sql` tool for Discover, or one tool per kind of evidence (section 18.7).

## 17. Traces, and how the harness gets better

![From a trace to a kept change](figures/fig15-trace-to-change.svg)

A trace is a record we keep and study, not a debug log. Every run writes one line per step
to `trace.jsonl`: a node starting or ending, a model call with its tokens and cost, a tool
call with its arguments, result size, error and time, and anything done to a statement in
the brain. Beside it sits one `record.json`: the task, the setting, the verdict, the cost,
and three facts about the run (seed, environment fingerprint, harness version).

### 17.1 The parts of the harness that can change

Nine parts. Each has a version, held in the setting. *Proposed* as the full list.

| Part | What it is | What in a trace points at it | How it is changed |
|---|---|---|---|
| Prompt | The text a node's model sees first | Proposals failed by their own check; stated limits ignored; stopping early | A small edit by hand; later, an edit proposed by a model from development traces |
| Graph | Nodes, edges, retries, stop conditions | The same failure several times in a row; a node that starts and never ends; work continuing after the answer was right | By hand, one edge or one condition |
| Tool definition | One tool's name, description, arguments and error text | A high share of failed calls to that tool; arguments of the wrong shape | Rewrite the description or the error message |
| Tool set | Which tools exist | A tool never called; many steps doing what one tool could do | Add or remove one tool |
| Context handling | What is put in front of the model, in what order, and what is dropped | The same call made twice; tokens per step growing; a fact given early and ignored late | One rule: the order, a cut-off, what is kept |
| Brain use | Push, pull, compile, constrain, verify (section 3.4) | Statements delivered and not used; a used statement that was wrong; exploring for something the brain holds | Switch one way on or off |
| Model per role | Which model explores, reasons, verifies | The same trace shape with a different outcome under another model | Swap one role |
| Sandbox | What the agent can reach, and the limits on it | Infrastructure errors, timeouts, permission errors | Fix the adapter |
| Budget | Limits on steps, tokens, time and money | Runs that end at a limit | Raise or lower one limit |

`changed(a, b)` lists what differs between two settings. **A comparison counts only when
exactly one thing differs.**

### 17.2 Five uses of a trace

| Use | Question | How | State |
|---|---|---|---|
| Account | What did it cost, and where? | Counts per run and per node: calls, tokens, money, time | `summarize` exists |
| Diagnose | Where should we look first? | Rules with no model flag trouble and name a part. Then a failed run is labelled ([EVAL.md](EVAL.md) section 5) and compared step by step with a passing run of the same task | Six rules exist. The comparison does not |
| Improve the brain | Which statement was missing or wrong? | The learning loop: a failed development task yields a proposed statement, and the statement's own check admits it ([BRAIN.md](BRAIN.md) section 9) | Designed |
| Improve the harness | Which part held the agent back? | One part changed, the same development tasks rerun, results compared task by task | The pieces exist. The agent has not run with a real model |
| Guard | Did something that worked stop working? | Kept runs are rerun after every change. A new kind of failure becomes a new rule or a new workbench task. Seed, fingerprint and harness version tell a changed environment from a changed harness | The three facts are recorded |

The six rules today: the same call made twice, calls that fail, the same tool failing
several times in a row, proposals failed by their own check, a node that never ends, a run
ended at a limit.

### 17.3 The loop

1. Run the development tasks in one setting. Keep every trace and record.
2. Rules read the traces and say where to look. A person reads the worst ones.
3. Blame one part. A finding is a place to look, not a verdict.
4. Change that one part by a small edit. Give the part a new version.
5. Rerun the same tasks. Compare task by task, with an interval from resampling tasks.
6. Keep the change only if the gain is larger than the run-to-run spread. Otherwise discard it and write down that it did not help.
7. Every few kept changes, run the test set to see whether we are fitting the development tasks. The held-out set is run once, on a frozen setting.

**Who proposes a change.** We do, at first. Later a model can propose edits to prompts and
tool descriptions from development traces, in the manner of reflective prompt evolution
(GEPA: from our own notes, paper not read). A model does not change the graph, the tool set
or the sandbox. Those stay with us.

### 17.4 Rules

1. Development traces only. Test and held-out traces are never read by anything that proposes a change.
2. One part per change.
3. Whatever proposes a change never grades it. The environment's own check grades.
4. A change is a small edit, never a rewrite of a whole prompt or a whole brain.
5. Stop when two rounds in a row bring no gain beyond the spread.
6. Every kept change is a commit, with the records that justify it.
7. A result that did not help is kept too.

### 17.5 The first trace, and what it showed

The mechanical baseline (no model) ran on the mini-shop. Synthetic data, so this is a check
of the machinery and not evidence for any claim.

- It recovered 6 of 10 known truths on each of three seeds: the three single-column keys and the three joins. It missed the two-column key, the meaning of the status code, and both rules. That is the bar a Discover agent has to beat.
- It also admitted three statements that are not truths: two name columns and one price column, each unique in the data. Their checks pass. **A passing check shows a statement agrees with today's data. It does not show the statement is meant.**
- The rules found one thing: three queries run twice, because each join's check runs once to decide whether to propose it and once to admit it. *Proposed:* leave it. Admission should not trust the proposer's own run.

## 18. The lean agent kit

**Decided (2026-12-06):** every agent we build for study gets the same small kit, built
with LangChain and LangGraph. Its traces are recorded and studied. We take ideas from
Freehand and from the Deep Agents pattern and combine them. We keep it lean so that a
failure can be traced to one part.

### 18.1 The two references

| | Freehand (Microsoft Research) | Deep Agents (LangChain) |
|---|---|---|
| Idea | Leave the decisions to the model | The same tool loop, with capabilities built in |
| Prompt | About 200 words that describe the runtime. No rules | A system prompt, with memory, skills and tool prompts added to it |
| Tools | One `bash` tool. The model sets each command's time limit | Our tools, file tools, a sandboxed shell, tool servers |
| Context | The model prunes its own history. Automatic compaction is off by default | Summarization, and large tool results moved to files |
| Planning | None built in | A to-do tool, opt-in since version 0.7, described as useful for long tasks and less capable models |
| Subagents | None built in | A `task` tool that starts a worker with a fresh context and takes back one report |
| Instructions and memory | `AGENTS.md` and project skills, in trusted folders only | `AGENTS.md` files always loaded; skills loaded on demand |
| File system | The machine's own, through the shell | A virtual one with backends: state, disk, a store, or a mix, with permission rules |
| What the model sees each turn | A meter: context size, tokens, cost, elapsed time | Not stated in what we read |
| Sandbox | None. Commands run with the person's own permissions | Optional |
| Result its authors report | Highest score and lowest cost in 11 settings against each model's own harness, with three frontier models. **The order reverses with three smaller models** on one benchmark | None in what we read |
| Read status | README in full, repository file listing. Paper not read | Harness page, in part |

Freehand's numbers are its authors' own and we have not checked them. The two disagree on
how much to build in. They agree on one point: planning help is for weaker models.

### 18.2 The floor: what every agent has (*proposed*)

| Part | The floor | Taken from |
|---|---|---|
| Prompt | A short description of where the agent is: the environment, the tools, what a finished job looks like, the limits. No workflow rules. One file per agent | Freehand |
| One way to act | Discover and Inquire: a read-only `sql` tool. Engineer: `bash` inside the task's container | Freehand, narrowed |
| One way to write to the brain | Discover only: `propose`. The statement's check decides admission, never the agent | Ours |
| Meter | After each step the model sees context size, tokens, cost, time, and what is left of each limit | Freehand |
| Limits | Model calls, tool calls, time, money. One check of our own before each model call | Ours, on LangChain's middleware interface |
| Workspace | One run folder for the brain, the trace and the record. A long query result is cut to its first rows and says so. Moving large results to files comes with the shell, for Engineer | Deep Agents, narrowed |
| Trace | Every model call and tool call written to `trace.jsonl` by one piece of middleware | Ours (section 17) |
| Sandbox | Discover has a read-only connection and no shell. Engineer's shell exists only inside the benchmark's container | Ours |

Always separate, and not part of the kit: a verifying model from another family, with a
fresh context ([EVAL.md](EVAL.md) section 3).

### 18.3 Additions: off until a trace asks for one (*proposed*)

| Addition | What it is | Turn it on when traces show | Built with |
|---|---|---|---|
| Planning tool | A to-do list the model keeps | Long runs that lose the thread; finished steps done again | `TodoListMiddleware` |
| File tools | Read, write, edit and list in the workspace | An agent with no shell needing notes across many steps | Small tools of our own over the run folder |
| Instructions and memory file | A file loaded at the start of every run | The same mistake across runs. For facts about the organization, the brain is the memory | A plain file |
| Brain brief | Statements chosen by the harness and put first | Exploring for something the brain already holds | The `brief` node (section 3.4) |
| Skills | Folders loaded only when needed | A procedure that few tasks need | The brain packed as a skills folder |
| Subagent | A worker with a fresh context for one heavy subtask | One subtask filling the context | A LangGraph subgraph |
| Automatic compaction | Old steps summarized or cleared at a threshold | Runs ending at the context limit | `SummarizationMiddleware`, `ContextEditingMiddleware` |
| Model-edited context | The model drops its own old steps | The same, with a frontier model | We would write it. Freehand's approach |

All of these are present in our installed LangChain (1.5.2), or are a few lines of our own.

### 18.4 "Is this part really needed?" is something we test

- Each addition is a part with a version in the setting. Turn one on, rerun the development tasks, compare task by task (section 17.3).
- **Run it on two model tiers.** Freehand's authors report that built-in help raises weaker models and holds back the strongest. If that holds here, the right kit depends on the model, and a result is reported for a kit and a model together.
- Start from the floor. An addition comes in only after a trace shows the failure it is meant to fix.

### 18.5 Where this challenges our own design

Section 3.4 proposes that the graph uses the brain wherever a rule can decide. Freehand
argues the other way: with a frontier model, less structure does better. Both cannot hold
in the same setting. So the comparison in section 3.4 (pull only, against push and verify,
against all five) becomes a main experiment, run on two model tiers. We hold section 3.4 as
proposed, and it may fail with the strongest model.

What stays whatever that experiment shows, because it is about trust and not about skill:
checks admit statements, the verifier is separate, and the sandbox is closed.

### 18.6 What we do not take

- **Freehand's missing sandbox.** We need one, to keep benchmark tasks sealed and to stay read-only on an organization.
- **A shell for Discover.** Discover reads through a read-only connection.
- **The `deepagents` package as a dependency.** *Proposed:* we take the pattern and build with `create_agent` and LangChain's own middleware. Whether to depend on the package is open (section 16).

### 18.7 Open

- One `sql` tool for Discover, or one tool per kind of evidence as section 3.2 first listed (table profile, lineage reader, file reader). *Proposed:* start with `sql` alone on the mini-shop, and add an evidence tool only when traces show the model writing the same profiling query again and again.
- Which two model tiers.
- Whether the meter belongs after every tool result, where old meter lines stay in the history, or only at the end of the context.

### 18.8 What is built

The floor exists in `src/brainharness/harness/kit/`, and Discover is built on it in
`src/brainharness/harness/discover/agent.py`. It has run with a scripted model only. **No
real model has been called**, so nothing here says how well an agent discovers.

| Part | Where | What it does |
|---|---|---|
| Prompt | `discover/prompt.md` | 201 words. Describes the connection, the job, the two tools, the meter and how a run ends. No workflow rules |
| `sql` | `kit/tools.py` | One read-only query. Column names, at most 40 rows, a note when the result was cut. A database error comes back as text |
| `propose` | `discover/agent.py` | One statement with a type, a sentence, the columns it is about and a check. The brain runs the check: no rows admits, any rows keep it as rejected |
| Meter and limits | `kit/meter.py` | Model calls, tool calls, context size, tokens, seconds, and money when prices are given. Shown after each tool result |
| Middleware | `kit/middleware.py` | One class. Writes every model call and tool call to the trace, counts them, adds the meter, ends the run at a limit |
| Agent | `kit/agent.py` | `create_agent` with the prompt, the tools and that one piece of middleware. Nothing else |
| Versions | `kit/agent.py` | Nine parts of the agent, each with a version, placed in the setting. Editing the prompt shows as one change; so does a new limit |
| Scripted model | `kit/scripted.py` | Follows a fixed script, so the whole path runs with no key and no network |

The agent goes through the same runner and the same judge as the mechanical baseline, so
the two can be compared.

**Three guards inside `propose`** (*proposed*). They are about trust in the brain, not about
how to do the task, and each refusal says why:

1. Every anchor must be a column the probe found.
2. The check must read the tables the statement is about. This stops the crudest empty check, such as a query that can never return a row.
3. A check that does not run is refused, and nothing is recorded.

**Known limits of this version.**

- The check is written by whoever proposes the statement. Guard 2 catches only the crudest case. The real answer is the separate verifier, which is not built.
- A failing check fetches every offending row. That is fine on the mini-shop and not on a large warehouse.
- The tool-call limit is tested before each model call, so one step with several calls can pass it.
- `propose` offers six types: key, relationship, attribute, rule, metric, entity. The other three need several source systems or event data.
- Token counts come from the model's own usage report. Money is counted only when prices are passed in. Neither has been seen with a real provider.

## 19. Standards we use and keep to

*Proposed* on 2026-12-08. We do not rebuild what exists. Where a standard exists we write to
it, so that our environments, tasks, traces and layer can be used by others and theirs by us.

| What is standardized | Standard | Kept by | How we use it | How far we read it |
|---|---|---|---|---|
| A task with its environment and its hidden tests | The Harbor task format | Harbor, Apache-2.0 | Every environment we use or write is a Harbor task or dataset. The benchmarks arrive this way | README and six documentation pages |
| Running tasks to evaluate an agent | The Harbor runner and its dataset registry | Harbor | The runner for benchmark tasks, with our agent as a custom agent | Documentation, in part. Installed and used on DABstep |
| Running the same tasks to train a model | `HarborTaskset` in verifiers | Prime Intellect, MIT | A Harbor dataset loads as a task set for evaluation and for reinforcement learning. For later | README; `docs/harbor.md` in part |
| A record of what an agent did | Harbor's trajectory format | Harbor | Our `trace.jsonl` is exported to it, so that other tools can read our runs | One documentation page |
| Tools offered to an agent | Model Context Protocol | An open protocol | The brain's interface as a tool server, when someone else's agent needs it | From memory |
| Context an agent loads when needed | Agent Skills folders, and `AGENTS.md` | Open conventions | The brain packed as a skills folder | Named in a page we read in part |
| Semantic models: metrics, dimensions, joins | Apache Ossie (incubating), formerly Open Semantic Interchange | Apache | The semantic part of the brain is read from and written to this format | Its Python package is installed at one pinned commit and used. The specification is not read in full |
| Transformation code and lineage | The dbt project layout and manifest | dbt Labs | Models, tests and lineage are read as evidence | Not read as a specification |
| Agents | LangGraph, LangChain and Deep Agents | LangChain | The harness. Deep Agents is one setting of the kit's graph | Installed and used |

**What stays ours to keep:** the statement schema of the brain, the checks, the trace steps,
the evaluation records, and one adapter per environment.

**Checked:** Prime Intellect's verifiers states that it "supports single-step Harbor 0.24.0
tasks through the `HarborTaskset` class" and that a data set is named by its Harbor Hub id.
So one task format serves both evaluation and training.

## 20. Three experiments at three scales, on one stack

**Decided (2026-12-08):** we run three scaled experiments with the same setup. We start
with a very basic semantic layer on a small benchmark, then scale up to an estate of
thousands of tables. We first build the layer the conventional way, and from there we make
the case for the brain. The stack is Harbor, DuckDB, LangChain and Deep Agents, with our
own middleware and tools for the semantic layer, and Apache Ossie as its format. Models:
a cheap one first, then small open models through OpenRouter.

### 20.1 The stack

| Part | Choice | State |
|---|---|---|
| Engine | DuckDB | In use |
| Tasks and their judge | Harbor task format and runner (section 19) | Harbor 0.28.0 installed, not a dependency. Its own DABstep dataset is downloaded: 450 tasks. Our agent runs under it as an external agent (`harness/harbor_agent.py`): one task with a model so far, and 96 answers replayed for its verifier |
| Agent | LangChain with Deep Agents (`deepagents` 0.7.46, MIT), plus our trace, meter and limits | The Inquire agent is built on the kit floor and runs on either graph: the plain tool loop, or Deep Agents. The two settings differ in the graph only, and the subagent's spending is on the same meter |
| Semantic layer | Apache Ossie, read and validated with `apache-ossie` pinned to one commit | First model written and checked |
| Bridge to the model | Our own tools and middleware (section 20.4) | Built |
| Checks | Every part of the layer tested against the data | Built for datasets, fields, keys, joins and all metrics |
| Models | `gpt-6-luna` as the cheap model; Inkling Mini, Nemotron, Qwen and other small open models through OpenRouter | `gpt-6-luna` has run the whole of scale 1. `qwen/qwen4-35b-a3b` has run the development questions. The other two wait for OpenRouter credit |
| Money | A cap on each question and a cap on each model across all runs, counted from the records | Built, and read from the shared ledger before every task. $9 for `gpt-6-luna`, $5 for the OpenRouter models |

### 20.2 The three scales (*proposed*)

| Scale | Environment | Estate | Work | Judge | Runs on |
|---|---|---|---|---|---|
| 1, small | DABstep | 5 tables: 138,236 payments, 1,000 fee rules, 30 merchants, two lookups; a manual | Answer analytics questions | The benchmark's scorer | This laptop |
| 2, medium | A dbt benchmark on DuckDB: ADE-bench or Spider 2.0-DBT, to choose | dbt projects; size not confirmed | Data and analytics engineering tasks | Hidden tests | Laptop or VM |
| 3, large | data-eng-bench | 579 tables in 19 schemas, as its launch post states | dbt data engineering | Hidden tests | VM |

All three exist as Harbor tasks or adapters, so the same runner serves them.

### 20.3 The conditions, the same at every scale (*proposed*)

The same agent and the same model in each. One thing changes from one row to the next.

| Condition | What the agent has |
|---|---|
| A. No layer | Read-only SQL and the raw schema |
| B. Semantic layer, read | A plus the Ossie model through `outline` and `describe` |
| C. Semantic layer, compiled | B plus `semantic_query`: the agent names metrics and dimensions, and code writes the SQL |
| D. With context | C plus our statements with checks, for what the format cannot hold |
| E. Built by an agent | D, with the layer built by Discover and not by hand |

A to C is the conventional way. D and E are the brain.

### 20.4 The semantic bridge: how a model uses the semantic layer

Built, and named the semantic bridge on 2026-12-08 (it was the activation layer). The brain
side is `brain/compile.py`, which holds no connection. The harness side is `harness/bridge/`.

| Piece | What it does |
|---|---|
| Outline | The map: datasets, keys, joins, metric names. About 400 tokens for DABstep, so it goes in the first message and needs no tool |
| `semantic_describe` | For named datasets, metrics or fields: types, meanings, definitions, joins, and the free text for agents |
| `semantic_query` | Takes metrics, dimensions and filters by name. `compile_query` looks each name up, adds joins, writes the SQL, and the harness runs it. The reply shows the rows and the SQL |
| `sql` | Read-only SQL, for what the layer does not cover |
| Middleware and trace | Each semantic call writes which datasets, fields, metrics and joins it touched. One more piece of middleware reads every raw `sql` call for the model's tables it names. So a run without the layer can be asked the same question as a run with it: what did the answer rest on, and did it go through the layer or around it |

What the compiler will and will not do:

- **It follows a join only towards the "one" side.** Payments to merchants is safe: each payment has one merchant. Merchants to payments would repeat each merchant once per payment and inflate any sum, so it is refused, with the safe joins named in the refusal.
- **It refuses a name the model does not hold,** and a name that fits two datasets, and says which names exist.
- **Filter values are written as values.** A value is quoted by code and can never become part of the query.
- **A metric across datasets** names its fields as `dataset.field`. The compiler finds the dataset from which all the others can be reached safely, and counts rows there.
- **Not built:** filters on a metric's result, time grains, and metrics from two datasets in one query. An agent uses `sql` for these.

In a setting, the three conditions differ in `brain_use` and in nothing else: none; push
and pull; push, pull and compile. The semantic model's version is recorded in all three.

**Compared with boringdata's Boring Semantic Layer** (MIT; its README and two posts by its
author read, 2026-12-08: the MCP post of July 2025 and the chat-BI agent post of December
2025). Argument names and return shapes of its tools are not given in what we read.

| | Boring Semantic Layer | Our semantic bridge |
|---|---|---|
| The layer | Python, on Ibis: dimensions and measures on a table; YAML is mentioned, its form not shown in what we read | Apache Ossie YAML: datasets, fields, keys, joins, metrics, AI context, and datasets the layer defines as queries |
| What exists | `list_models`, `get_model` (its measures and dimensions) | The outline in the first message; `semantic_describe` for any part |
| Time | `get_time_range`; a `time_grain` in a query | Not built. Integer time grains carry `is_time` in version 3 |
| A query | `query_model`, which "returns or charts the results"; filters in JSON | `semantic_query` runs it; `semantic_compile` hands the SQL back for a script |
| Raw SQL | None: "You're trading SQL flexibility for reliability" | Kept, read-only, as a fallback, and every raw query is traced for which parts of the layer it read |
| Advanced patterns | `get_documentation`: prompts for advanced patterns | The layer's own notes, per dataset and field |
| Errors | The model "learns from the error message" | Refusals name what exists and which joins are safe |
| Checks | Not described | Every key, join, field and metric tested against the data |
| Measured | No accuracy numbers given | DABstep, with and without the layer, section 20.12 |

*Proposed, to borrow:* a tool for a field's values and a dataset's time range, because
traces show the agent spending queries on `SELECT DISTINCT` for exactly that. Each would be
one change to the bridge, measured on development first.

### 20.5 What the first step showed

Scale 1 has its database and a first semantic layer (`brains/dabstep/`). Checked against
the data: 61 checks pass and none fail, now that the compiler runs the metric that spans datasets.

- **The format runs out where the domain gets hard.** A fee rule matches a payment through nine conditions with wildcards. That is not an equality join, so it sits in free text.
- **The benchmark's own readme is wrong about two columns.** Its lists of card schemes and acquirer countries do not match the data.
- **A join needed a type fixed.** The category code is text in one file and a number in the others.
- **Free text for agents has no test.** Everything else in the model is now checked. That gap is the brain's reason to exist.

### 20.6 First runs with a model: development questions only

`gpt-6-luna`, the 36 development questions, one attempt each, the benchmark's own scorer.
The record is `notebooks/01-dabstep-semantic-layer.ipynb`. These are development
measurements, not a result: the 413 held-out questions were not run, and each setting ran
once where our rule asks for three.

| Condition | Correct | Model calls a question | Input tokens a question | Cost a question |
|---|---|---|---|---|
| A. No layer | 13 of 36 | 6.8 | 65 thousand | $0.0080 |
| B. Layer, read | 26 of 36 | 5.8 | 56 thousand | $0.0069 |
| C. Layer, read and compiled | 26 of 36 | 5.7 | 55 thousand | $0.0066 |
| B on Deep Agents | 26 of 36 | 6.4 | 76 thousand | $0.0091 |

Paired, over the 36 questions: B minus A is +0.36, with an interval from +0.17 to +0.56.
C minus B is 0.00, from -0.17 to +0.17. Deep Agents minus the plain loop is 0.00, from
-0.14 to +0.14.

What the runs show:

- **The layer doubled the right answers and lowered the cost.** This repeats what others have published on this benchmark. It is not new.
- **The compiler was never used.** In 36 runs with `semantic_query` on offer, the agent called it zero times and wrote raw SQL 218 times. 30 of the 33 hard questions are about fees, and the format has no way to state the fee rule as a metric, so the compiler had nothing to offer them. This split cannot test the compiler.
- **What the agent read was the prose.** It asked for the `fees` dataset in 63 of 72 runs. That description carries the matching rule as free text. We do not yet know how much of the gain is the structure and how much is the prose.
- **Deep Agents changed nothing here but the cost.** Same score, a third more input tokens, and none of its planning, file or subagent tools was called. On single questions that fit in the context, the floor is enough. This is one model on one kind of task.
- **Verdicts move.** Between two passes of the same conditions, 6 of 36 verdicts changed in every condition. A difference of a few questions is inside that.

### 20.7 Four faults in our own harness, found by reading traces

| Fault | How it showed in a trace | Effect | Fix |
|---|---|---|---|
| Parallel queries collided on one connection | 100 tool errors reading "connection is busy" in the first pass | Wasted calls in every condition | One query at a time on a connection |
| The semantic model's own note was never delivered | The agent asked for the model by name and was told it does not exist | The fee formula and the calendar note were in no message | The note is in the outline; the model's name can be described |
| A sort was refused | `semantic_query` refused to order by `payments.ip_country` | One wasted call | A dimension can be named as the caller wrote it |
| One reply in five was thrown away | Final replies that were the bare answer, with no `Answer:` line | 5 to 11 right-or-wrong answers a condition were scored as no answer. It made Deep Agents look worse than the plain loop when the two are level | A reply with no `Answer:` line is read by its last line; an empty answer goes to the scorer. The recorded runs were judged again from their traces with `bh rejudge`, and no model was called |

Two things follow. A difference between two settings is not read until the traces of
both have been looked at. And the harness version in a record now carries a mark when the
code differs from the last commit: the two passes were made from the same commit with
different code, and their records could not be told apart.

### 20.8 Harbor, and two judges

- **Harbor ships this benchmark.** Its dataset `dabstep` has 450 tasks. Each builds a container with the benchmark's files and has a hidden test. It also ships adapters for ADE-bench and Spider 2.0-DBT, the two candidates for scale 2, and data-eng-bench is a Harbor benchmark by origin. So one runner serves all three scales.
- **Our agent runs under it.** The loop stays outside the container and acts inside it. The database is built in the container from the task's own files, every query runs there, and the answer is written where Harbor's test reads it. The database built in the container has the same content fingerprint as ours.
- **The two judges agree on 93 of 96 answers.** We replayed the answers our runs gave into Harbor's containers. The 3 disagreements are one question, `dabstep-2762`, in each condition: Harbor's test passes the answer and our judge fails it. The two take their expected answers from different places. A person should look at that question.
- **Harbor's verifier writes the expected answer into its log.** Those logs sit under `runs/harbor/`. Only development questions have been run there. Nothing that builds or changes the layer may read a `verifier/` folder.

### 20.9 A second use at scale 1: building, not answering

Decided 2026-12-08: the layer is not only for answering questions. We also test multi-step
work: building a pipeline, a workflow or a small data product with its help, in a sandbox,
and we measure what the work takes as well as whether it is right.

| Part | What it is |
|---|---|
| Sandbox | Harbor's container on this laptop. The agent's loop stays outside and acts inside through one tool, `bash`. No VM is needed at this scale |
| Tasks | Seven of our own on the DABstep data (`workbench/README.md`). Each asks for one script, `/app/pipeline.py`. Five build tables, one of them in two steps; one builds a table and then a chart from it; one writes a data-quality report |
| Check | Hidden and deterministic. It deletes the outputs, runs the script from a clean state, and compares each file with a table computed from the database by reference SQL. A chart is a Vega-Lite specification: its mark, its fields and the data inside it are all checked |
| Agent | The Engineer agent on the kit floor (`harness/engineer/`): one prompt, `bash`, the meter, limits, a trace |
| Conditions | The same three as for questions. None: `bash` only, and the manual is a file in the sandbox. Read: plus the outline and `semantic_describe`. Compiled: plus `semantic_query`, and `semantic_compile`, which hands back the SQL for named metrics and dimensions so that it can go into a script |
| Measures | Passed or not, and which check failed. Model calls, shell commands, failed commands, runs of the script, whether the manual was read, looks at the layer, SQL taken from the compiler, tokens, seconds, dollars |

What these tasks can and cannot show. They are ours, written by the same hands as the
layer, so they test the machinery and the measures. They are not evidence for the layer.
That needs tasks and checks made by others: ADE-bench or Spider 2.0-DBT at scale 2, which
Harbor already ships, and data-eng-bench at scale 3.

First runs, `gpt-6-luna`, one attempt each (`notebooks/02-dabstep-build-tasks.ipynb`):

| Condition | Built right | Model calls | Shell commands | Read the manual | Looks at the layer | SQL from the compiler | Cost a task |
|---|---|---|---|---|---|---|---|
| None | 7 of 7 | 6.1 | 6.0 | 7 of 7 runs | 0 | 0 | $0.0041 |
| Read | 7 of 7 | 5.4 | 3.9 | 7 of 7 | 1.0 | 0 | $0.0032 |
| Compiled | 7 of 7 | 4.9 | 3.6 | 7 of 7 | 1.0 | 0 | $0.0033 |

- **The tasks are at their ceiling for this model,** so they cannot show the layer changing whether the work is right. They do show that the sandbox, the shell, the hidden check and the measures work.
- **With the layer the work took fewer steps.** Seven tasks and one attempt: a sign, not a measurement.
- **The compiler was never used, again.** With `semantic_query` and `semantic_compile` on offer, the agent called neither and wrote its own SQL. With the 36 question runs of the second pass, that is 43 runs and no call. In the first pass it was called 4 times in 36 runs. Whether the compiler is used cannot be left to the model. *Proposed next:* let the harness decide, first with one line in the prompt, then with a guard, and test it where the compiler applies.

**Harder tasks, with the layer delivered into the sandbox** (2026-12-08). Four tasks need the
fee rule: monthly fees per merchant; a two-step card-scheme steering report; a fee dashboard
drawn as a chart; and a coverage report of the fee rules. The bridge now writes the layer into
the container, the model and the SQL of its query-defined datasets, so a script can use them.

| Condition | Built right, of 4 | Model calls | Shell commands | Cost a task |
|---|---|---|---|---|
| None | 1 | 13.2 | 12.5 | $0.020 |
| Read | 4 | 6.5 | 5.8 | $0.007 |
| Compiled | 4 | 7.8 | 7.2 | $0.009 |

Without the layer, fees were wrong in every row of three tasks. The references use the same fee
definition as the layer, so this shows the agent reaching and using the organization's
definition, not that the definition is right. That rests on the development answers.

*Proposed next kinds of build task:* a small Dash application, checked without a browser
by calling its callbacks with fixed inputs and comparing what they return; and a pipeline
of several scripts with a schedule file, checked step by step.

### 20.10 Open, for scale 1

- **An official score.** We judge by the benchmark's own verdicts where they are known (section 20.12). For the rest, a submission to its leaderboard is the only way, and that is ours to decide.
- **What in the layer did the work.** *Proposed next:* the same layer with its prose notes removed, and with only the notes.
- **Repeats.** Three attempts for each setting, before any small difference is read.
- **More models.** Qwen has run the development questions. Nemotron and Inkling Mini, and all three on the whole benchmark, wait for OpenRouter credit.
- **A built layer.** Condition E: the Discover agent builds the layer from the manual and the data, and it is compared with this hand-written one. One agent first. A multi-agent setup comes in only if a trace shows what it would fix, most likely at the scale of thousands of tables.
- **Prior results on this benchmark.** A vendor reports every question answered with a tuned layer; one paper reports hard-task accuracy from 14 to 37% without a layer and 55 to 77% with one. We repeated the setup to learn it, not to claim it.

### 20.11 The test set: 120 questions that had not been run

Decided 2026-12-08: evaluate beyond development, on the benchmark's own questions. Before
any of them was run, 120 of the 413 held-out questions were drawn with a seed, 20 easy and
100 hard, and written to `tasks/dabstep-splits.json`. The layer, the agent, its prompt and
its tools are the ones from development, unchanged: `changed` lists no difference. 293
questions stay held out. The record is `notebooks/03-dabstep-test-set.ipynb`.

| Condition | Correct | Easy | Hard | Model calls a question | Cost a question | Cost a right answer |
|---|---|---|---|---|---|---|
| No layer | 59 of 120 | 17 of 20 | 42 of 100 | 6.5 | $0.0075 | $0.0153 |
| Layer, read | 95 of 120 | 18 of 20 | 77 of 100 | 5.7 | $0.0062 | $0.0078 |

Paired over the 120 questions: +0.30, with a 95% interval from +0.20 to +0.40. No run
ended in an error, none was stopped by a limit, and every run gave an answer.

- **The effect held on questions the layer was not written against,** and the interval is half as wide as on development.
- **The gain is on the hard questions:** +0.35 there, and +0.05 on the easy ones, where the agent is right most of the time anyway.
- **The layer changed 46 answers:** 41 from wrong to right and 5 from right to wrong. 20 questions are wrong either way.
- **Development understated the agent without a layer.** Its three easy questions were unusual; on the test set the agent gets 17 of 20 easy ones with no layer.
- **By the benchmark's own verdict where it is known, the counts are 54 and 87,** not 59 and 95: section 20.12. The 293 questions that remained were run next.

### 20.12 The whole benchmark, and the benchmark's own verdicts

Decided 2026-12-08: the result must be reproducible, on the benchmark's own task set, and
matched with numbers from outside. So the 293 questions that were left were run too, in the
same two conditions, with the cap for `gpt-6-luna` raised to $9. With development and the
test set that is 445 of the 450 questions.

**Our judge was lenient, and how we found out.** The benchmark publishes every scored
submission. We ran our judge on 3,073 public answers and compared it with the score the
benchmark gave them. It never failed an answer the benchmark passed. It passed some that the
benchmark failed. So we folded 2,331 public submissions, about a million scored answers,
into one table of the benchmark's own verdicts, and each of our answers now takes that
verdict wherever a public submission gave the same answer (`bh official`).

| 445 questions, `gpt-6-luna`, one attempt | No layer | Layer, read |
|---|---|---|
| The benchmark scored the same answer right | 187 | 261 |
| The benchmark scored the same answer wrong | 236 | 120 |
| No public submission gave that answer | 22 | 64 |
| Of those, passed by our judge | 5 | 46 |
| Right, at least | 42.0% | 58.7% |
| Right, at most | 43.1% | 69.0% |
| Hard questions, of 374 | 128 to 133 | 200 to 246 |
| Easy questions, of 71 | 59 | 61 |
| Model calls a question | 6.8 | 5.6 |
| Raw SQL queries a question | 9.0 | 5.6 |
| Cost a question | $0.0081 | $0.0062 |

The paired difference is +0.17 at least (interval +0.12 to +0.21) and +0.26 at most
(+0.21 to +0.31). No run failed and every run gave an answer.

- **The layer helps on the whole benchmark, by 17 to 26 points, and only on hard questions.**
- **With the layer the agent gives answers nobody has given before:** 64, against 22 without it. Their verdict is the open part of the result. A submission to the benchmark's leaderboard would settle it; it publishes the answers under our account, so it waits for our decision.
- **Without the layer our agent is where outside agents are** on the same questions: the benchmark's GPT-5.4 baseline has 32%, a public Luna agent 54%, a public agent on Haiku 4.5 75%.
- **The layer was read first in 410 of 445 runs,** and the `fees` dataset was the part asked for most.
- **A second model, on development only.** `qwen/qwen4-35b-a3b` got 15 of 36 without the layer and 23 with it by our judge, using about twice the tokens.

Three more faults in our own harness came out of these runs, each fixed with a test:
OpenRouter's client counts its timeout in milliseconds, so every call timed out in silence;
a dropped connection ended a run, and is now tried again; and the money cap was checked by
each process alone, so two processes running together passed it.

### 20.13 Improving the layer from traces: versions 1 to 3

Our question: a public agent on Haiku 4.5 has 75% on the same questions, and ours with the
layer had 59% to 69%. What in our setup holds the agent back?

**Where it lost.** By question family, as totals: the families that compute fees over
payments (totals for a day, a month or a year; steering traffic to a card scheme; moving
fraudulent payments to another ACI). Version 0 held the fee rule only as prose, and the
agent matched 1,000 rules by hand each time.

| Version | What changed | Found from |
|---|---|---|
| 1 | The fee note tells a fee "in general" (rules averaged) from the fee of payments that happened | A development trace: with version 0 the agent matched payments where it should have averaged rules, and lost questions it got right with no layer |
| 2 | The fee rule as three datasets in the layer: `payment_context`, `fee_candidates`, `payment_fees`, with a metric `total_fees` | Readings tried against development answers: a payment's fee is the sum over every rule that applies. The datasets reproduce the development answer for 10 of 12 fee questions, with exact amounts |
| 3 | The same, written as the Ossie specification asks: each dataset's SQL in its `source`, as a self-contained query, and no non-portable extension | Ossie's own validator and specification |

| 445 questions, `gpt-6-luna`, one attempt | No layer | Version 0 | Version 2 |
|---|---|---|---|
| Right, known verdicts only | 42.0% | 58.7% | 63.8% |
| Right, with our judge for unknown verdicts | 43.1% | 69.0% | 80.4% |
| The 293 never used in tuning | 42.0% to 43.3% | 58.0% to 68.9% | 64.2% to 81.6% |
| Model calls a question | 6.8 | 5.6 | 4.4 |
| Cost a question | $0.0081 | $0.0062 | $0.0042 |

Version 2 minus version 0, paired: +0.05 (interval +0.03 to +0.08) on known verdicts, +0.12
(+0.08 to +0.15) with the rest. Development alone moved from 21 to 28 of 36, partly in-sample.

**Use of the layer, version 2 on development:** the layer was read first in 35 of 36 runs;
50 raw queries ran on the layer's own fee datasets; offered the compiler, the agent used it
8 times. With version 0 it never queried a dataset the layer defined, because there was none.

**Still open.** For moving fraudulent payments to another ACI, our reading gives the right
ACI on all three development questions and the wrong amount on the official one. 83 of
version 2's answers have no known verdict. Each question was tried once. The bridge names
each layer-defined dataset as a temporary view for raw SQL; Harbor's runner does not do so
yet.

## 21. The larger estate: building and upgrading the layer in a closed loop (*proposed*)

Decided 2026-12-08: after scale 1 we take a bigger environment, with many more tables, and
there the layer is built and upgraded by a closed loop of agents. It follows the Apache
Ossie standard. It uses skills, it critiques and improves its own work, and it works in a
structured, algorithmic way and not by brute force. The design below is *proposed*, and is
alpha A16 in `ALPHA.md`. None of it is built.

### 21.1 The estate, measured

data-eng-bench's database, downloaded on 2026-12-08 as one file. We fetched only the
database: no task, solution or test.

| What | Count |
|---|---|
| Schemas | 20 |
| Source tables, in 19 schemas | 579, with 8,347 columns |
| Models in `main`, made by the benchmark's dbt project | 2,914: 2,690 views and 224 tables |
| Columns in all | 40,539 |
| Rows in all | 883,537 |
| Declared primary keys | 164, on 157 of the source tables |

### 21.2 Why brute force fails here

A first measurement on the 579 source tables, with a scratch script and no model:

| | Plain profiling | With structure |
|---|---|---|
| Keys proposed | 3,141 columns are unique and never missing. Most tables have three or more | One key for each of 316 tables: the declared one, or one identifier-like column |
| Pairs tested for a join | 516,111: every column that shares a name with a unique column | 264: only where exactly one table owns the key's name |
| Joins that hold | Not run | 83 hold for every value; 104 hold for some values |
| Time | 6 seconds for the keys; the joins were not run | 0.2 seconds for the joins |

Three things follow.

- **A passing check is not a key.** The tables are small, so thousands of columns are unique by accident. This is the fault our mechanical baseline already showed on four tables, at scale.
- **Structure removes most of the work.** Fourteen bookkeeping column names (`_loaded_at`, `_row_hash` and the like) and one rule about who owns a name take 516,111 tests down to 264.
- **What is left is where judgement is needed:** 263 tables with no key chosen, 66 key names owned by more than one table, and 104 joins that hold only in part. That is the work for agents.

### 21.3 The loop

| Stage | Who | What it does | What it writes |
|---|---|---|---|
| 1. Inventory | Code | Schemas, tables, columns, types, row counts, declared constraints | A profile |
| 2. Lineage | Code | Reads each view's definition for the tables it reads and the joins it uses | Edges between models and sources; joins seen in code |
| 3. Candidates | Code | Keys and joins, by the rules of section 21.2, each with its evidence | A ranked list, with the ambiguous ones marked |
| 4. Propose | An agent for each domain, such as orders or finance | Reads its slice of the candidates and the data. Chooses among ambiguous ones. Writes names, descriptions and metrics | Proposed parts of an Ossie model |
| 5. Check | Code | Every proposed part is tested against the data, as `check_model` does today | Passed, failed, or not testable |
| 6. Critique | A second agent that did not write the proposal | Looks for what a check cannot see: a wrong meaning, a key that is unique by accident, a metric that double counts | Objections, each with a query that shows the problem |
| 7. Assemble | Code | Merges the admitted parts into one Ossie model and validates it against the standard | The semantic model, with a version |
| 8. Upgrade | The loop again, from development traces | Reads failed development tasks, decides what was missing or wrong, proposes one edit, and the edit passes stages 5 and 6 | A new version, and what changed |

- **Skills.** Each stage's method is one skill file: how to choose a key, how to read a view, how to critique a metric. An agent loads the skill for its stage, so that the method can be read, compared and changed in one place.
- **Roles are stages, not a crowd.** An agent exists only where code cannot decide. A stage that a trace shows to add nothing is removed.
- **The standard is the contract.** Every stage reads and writes parts of an Ossie model, so that any stage can be replaced, and the result can be used by any tool that reads the format.

### 21.4 How it is judged

| Measure | How |
|---|---|
| Keys recovered | The 164 declared keys are hidden from the builder. Recall and precision against them |
| Joins confirmed | Against the joins that the benchmark's own models use, read from the view definitions of a part held back |
| Quality of the layer | The share of its parts that pass a check, and the objections the critic raised that held |
| Effect on work | The benchmark's build tasks, with and without the layer, judged by its hidden tests |
| Cost | Model calls, tokens and dollars for each stage, and for each admitted part |

Three settings at the same model cost: code only; one agent after the code; the loop with
roles. The loop has to beat one agent, or it is not kept.

### 21.5 Order of work (*proposed*)

1. The same loop at scale 1 first, where a run costs cents: upgrade the DABstep layer from development traces, towards what MotherDuck reports on the held-out questions.
2. Stages 1 to 3 as tested code on the large estate. No model is needed.
3. One domain of the estate through stages 4 to 7, with `gpt-6-luna`.
4. The three settings of section 21.4.


## 22. Two layers, two workflows, three scales: the experiment reframed (*proposed*, 2026-12-09)

### 22.1 The question

Not how to win a benchmark. A data team does two kinds of work: **answering** (analytics: what is the number, why did it move) and **building** (data modeling and engineering: write, fix and change the models that produce the numbers). Our question: which kind of organisational knowledge does an agent need for each, in what form, and does that knowledge, built by agents and checked, raise what the agent gets right? And does its value grow with the size of the estate?

The field states this as open in its own words:
- dbt's ADE-bench write-up: the biggest gains come "from more context". What people wanted to know was "which architectural configurations are best. So how do you build a benchmark to answer that?" (read in part).
- dbt's Roundup: organisational context improves output, "but we don't have any great mechanisms for tracking them" (read in part).

What is known, what is open, and what is only ours:

| | Statement | Source |
|---|---|---|
| Known | A semantic layer raises accuracy on governed analytics questions | dbt 2026 benchmark, Fivetran 2026 (both read in part); our DABstep runs |
| Known | Optional documentation is rarely read: 0.09 times a run in Fivetran's test, about once a trial in ours | Fivetran 2026; `ade_commitment.py` |
| Known | dbt scopes its semantic layer to answering, "NOT for … building dbt models" | dbt-agent-skills (read) |
| Open, the field's | What helps an agent that *builds*; which configuration of layers; how to measure context in a sandbox | dbt write-up and Roundup |
| Ours | Layers built by agents and checked, not written by people; whether their value grows with the estate | ALPHA A16, A17, A18 |

### 22.2 Two layers that complement each other

| | Semantic layer | Context layer |
|---|---|---|
| Holds | Executable definitions: entities and keys, grain, dimensions, measures with their aggregation (including what must not be summed), metrics, joins with cardinality | Knowledge with evidence that is not executable: conventions (how this project does a thing, mined from its own SQL), prose definitions (yml docs, README), rationale and history (deprecations, package variables), pitfalls (nulls, duplicates, cents, time zones), example models to follow. Every item cites its source |
| Answers | What is the number; how do these tables join; is this result consistent | What does it mean here; how do we do it here; what goes wrong here |
| Delivered as | Ossie file, emitted as dbt semantic YAML; `describe`, `metricflow_query`, `check` | Items with citations; `retrieve` (lexical plus semantic search) |
| Does not | Say what a ticket intends, or how this team writes SQL | Compute a number |

How they work together in each workflow:

| Workflow | Context layer | Semantic layer |
|---|---|---|
| Answering | Settles what the question means ("active" here means 28 days) | Computes the number the same way every time |
| Building | Shapes the model: which convention, which pattern, which existing model to follow | Checks the model before "done": keys unique, grain as declared, no fan-out, metrics that reconcile with the models below. This is the check our silent failures lack |
| Discovery | One discovery system writes both | Structure and checked definitions become the semantic layer; conventions and evidence become the context layer |

### 22.3 Hypotheses, each with a way to fail

| | Hypothesis | Fails if |
|---|---|---|
| H1, answering | The semantic layer beats none; context adds on top only where the question is ambiguous | S+C minus S has an interval that includes zero on the ambiguous stratum |
| H2, building | Context beats none on tickets that leave the convention open; the semantic layer alone does not; together they beat context alone, through the check before "done" | Any of the three intervals includes zero on its stratum |
| H3, scale | The gain of S+C over none grows from scale 1 to 2 to 3 | The gains do not increase, given their intervals |

### 22.4 The design, the same at every scale

- **Arms, a 2×2:** none, semantic (S), context (C), both (S+C). The same agent kit, model, prompt and caps in each arm. The only change is what the agent can call.
- **Protocol:** the clean one from `runs/ade-v2`. One frozen copy; the arms of each attempt run at the same time; four attempts; paired by task; 95% intervals. A run error is rerun, never scored.
- **Strata, fixed before any result:** each task is classified once from its ticket and its project only, never from a test or solution, by a fixed rubric.
  - For building: fix an error; change configuration or a dependency; build a model that computes a metric; build a model where the ticket leaves the convention open; snapshots, incremental logic, data quality.
  - For answering: a question that names a metric directly; a question that needs a definition settled.
- **Builders:** each project's two layers are built once, from the fully built estate, never from a task, and filtered to each task's container. The semantic builder exists: structure, declared meaning, proposers with skills, a critic, checks; built by Sol. The context builder is new: a conventions miner over the project's SQL, a docs extractor, data facts from profiling. Every item cites its source and is checked where it can be.
- **Isolation:** no builder or prompt reads a task's tests, solution or verifier folder, or a planning document about the tasks. Mechanisms come from development tasks only.

### 22.5 The three scales

| Scale | Benchmark | Estate | Workflow | Context source | Tasks | Status |
|---|---|---|---|---|---|---|
| 1 | DABstep | 5 tables and a manual | Answering | The manual: an unstructured context layer already there | 450 questions | S measured (43% → 64–80%); C and S+C to run |
| 2 | ADE-bench, all ready tasks | 7 dbt projects, including helixops_saas, a SaaS business never seen | Building | The projects' SQL, docs and data | 60 base tasks (75 with prompt variants) | 21 new tasks generated, being checked by Harbor's oracle; S arms running on the first 39 (48 entries with variants) |
| 3 | data-eng-bench | 579 tables in 19 schemas | Building at scale | Its project and data | 103 tasks | Not set up |

### 22.6 Cost and order

- Scale 1 first. It costs cents a question, and the manual makes it the cleanest test of S against C against S+C.
- Then scale 2: 60 tasks × 4 attempts × 4 arms is about 960 trials, about $19 for gpt-6-luna at $0.02 a trial, plus one context build per project. This needs a cap decision.
- Scale 3 after both, on a VM.
- The clean run going now (none, documented, Sol's layer on 48 tasks) is the first column of scale 2's S arm. It stays as it is.

## 23. MADS: the multi-agent discovery system, orchestrated (*proposed*, 2026-12-09)

Discovery is a **one-time job per estate**: context, information, search, testing and exploration are spent once to build a layer we can trust. Solving a task is the cheap, repeated part: the agent reads, names and computes. MADS orders the one-time job so each stage only adds what the stage before could not decide, and so the context layer (OKF) is the scratchpad from which the semantic layer (Ossie) graduates.

### 23.1 The stages

| # | Stage | Who | Writes | A part leaves the stage only if |
|---|---|---|---|---|
| 0 | Inventory and provenance: tables or files, schema, row counts, lineage | Code (`estate.py`, `lake.py`) | OKF concepts, one per table or file: `generated: code`, `status: draft`, `resource` and `sources` pointing at the asset | It was read from the asset itself |
| 1 | Exploration: grain candidates, null rates, value domains, time coverage, units, candidate joins | Code first, then agents with the Python sandbox | Profile sections in those concepts; every number cites the query that produced it | Its query runs again and gives the same answer |
| 2 | Context and search: docs, manuals, READMEs, yml, model SQL, comments, past queries | Agents with skills | OKF concepts for conventions, definitions, described metrics, pitfalls. Where two sources disagree, both are kept, with the conflict stated | Each claim cites a passage or a query |
| 3 | Test: every claim gets a check; a different agent tries to refute it | Critic agent plus code | `verified: process:critic` (machine-confirmed), or `status: draft` / `deprecated` with the reason | The check ran and the critic failed to refute it |
| 4 | Promotion: what is precise enough to compute becomes Ossie: keys, joins with cardinality, measures with aggregation, metrics | Code assembles (`LayerEditor`) | The Ossie layer. Each OKF concept links to it at a pinned version (`semantic_model_version`, `#metric:`, `#field:`) | Ossie's own checks pass on the data |
| 5 | Conformance gate (rule 23), plus OKF's validator for the bundle | Code (`bh layer-check`) | A pass or fail per step | All three steps pass; otherwise everything stays a draft |
| 6 | Surfaces, only for the metrics an estate leans on | Agent proposes, a person approves | OKF stage-two concepts: the dimensions each metric accepts | A person signed it (`verified: human:`) |
| 7 | Freshness: `stale_after` passes, or the Ossie version hash no longer matches | Code | Re-runs only the stages the change touches | — |

Per task, and cheap:
- the agent reads OKF's index, opens the few concepts the question touches, and asks Ossie for a metric and dimensions;
- the compiler or MetricFlow runs it; the agent answers and cites the concept.

On building work, the agent adds its model to Ossie and passes stage 5 before it says it is done.

### 23.2 What each layer is for, from small to large estates (hypotheses to test)

| Estate | Example | The agent could read everything? | Where a layer should help | Expected source of gain |
|---|---|---|---|---|
| Small, up to about 10 tables | DABstep (5 tables and a manual) | Yes | Rules the tables do not show | Context turned into computation (measured: 43% → 64–80%) |
| Medium, 10 to 100 | ADE-bench projects | Mostly | Conventions, and checks before "done" | Context for building; semantic checks for silent failures (not yet shown) |
| Large, 100 to thousands | KramaBench legal (131), Seattle (163), data-eng-bench (579), NYC (2,516) | No | Navigation, pruning, picking the canonical source among conflicts | Index plus describe on demand; trust tiers; surfaces (being tested) |

H3 (section 22.3) says the gain grows down this table. MADS is how the large rows get a layer at all: code does stages 0 and 1 for every table, and agents spend judgement only where code flags doubt.

### 23.3 Where the pieces are

| Stage | Built | To build |
|---|---|---|
| 0–1 | `discover/estate.py`, `discover/lake.py`, the sandbox | OKF writer for stage 0 and 1 output |
| 2–3 | `discover/builder.py` (proposers with skills, critic) | A context skill that reads documents and records conflicts; OKF output with trust fields |
| 4 | `LayerEditor`, `assemble` | A metric-from-data skill for lakes, which have no model SQL |
| 5 | Apache's validator, `bh dbt-emit` | `bh layer-check` (being built); OKF validator |
| 6–7 | — | Surfaces; freshness re-runs |
| Use | `bridge/` (describe, compile on DABstep), `filter_to`, `layer=lake` | The in-container toolkit: compile and query an Ossie metric on DuckDB anywhere |

## 24. A starter stack for agentic self-serve analytics (*proposed*, 2026-12-09)

What an analytics team needs to start answering with agents, from what we built and measured. The framing of how the pieces nest is being checked against Palantir, Hex, Databricks, Microsoft and Snowflake; see DECISIONS when it lands.

### 24.1 How the pieces nest (checked against vendors, 2026-12-09)

- **The context layer holds everything an agent may need:** tables, metrics, definitions, conventions, pitfalls, playbooks and decisions, each with provenance, trust and freshness.
- **Inside it, the semantic layer:** the computable definitions (entities with keys, dimensions, measures, metrics) that people own. Databricks calls UC semantics "the modeled knowledge in Genie Ontology"; Snowflake's semantic views sit inside Horizon Context.
- **Where an ontology exists, it is the shared vocabulary:** it links context items and points to the semantic layer's computations without owning them. In Fabric IQ, the semantic model stays "the owner of the DAX expression". Palantir's Ontology also carries actions.
- An earlier draft said "the ontology is the structure of the context layer". The sources do not support that as stated (DECISIONS 2026-12-09).

### 24.2 The stack, smallest first

| Part | Minimal start | Our module | Standard |
|---|---|---|---|
| Data | One domain's tables, or a folder of files | DuckDB, `discover/lake.py` | — |
| Semantic layer | 10–20 metrics a team argues about, with keys and grain | Ossie file, `bh dbt-emit` | Apache Ossie; dbt MetricFlow, Snowflake semantic views or Databricks metric views where a platform is used |
| Context | Concepts for the tables and metrics, conventions, known pitfalls, with sources | OKF bundle (to build: the writer) | OKF v0.3 |
| Discovery | Code first, then agents propose, a critic refutes, checks admit | MADS (`bh ade-build`, `bh lake-build`) | — |
| Gate | Loads, validates, converts; anything else is a draft | `bh layer-check` (rule 23) | Apache's validator, MetricFlow |
| Agent | The layer as the default path; describe, compute, retrieve; names what it used | Harbor agents, `layer_first`, `prompt` | — |
| Evaluation | 30 verified questions; arms side by side from one frozen copy | `experiments/`, the analysis scripts | — |
| People | Domain owners review what agents proposed and the critic did not refute; they own each metric's definition | to build: review queue over OKF's `verified: human:` tier | OKF trust tiers |
| Freshness | Rerun discovery when the data or a definition changes; flag drift by version hash | to build | OKF `stale_after`, pinned `semantic_model_version` |

### 24.3 Why people stay in the loop

Agents propose and a critic refutes, but only a person can say what the business means by a term. Others' practice agrees:
- Anthropic has "a human own the definition" (read in part);
- vendors keep verified or trusted queries signed by people (Snowflake, Databricks, read in part);
- OKF separates machine-confirmed from human-reviewed (read in part).

In our loop, the critic and code make a part machine-confirmed. A domain owner's review makes it human-reviewed, and only human-reviewed metrics get stage-two surfaces.
