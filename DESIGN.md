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

*Proposed:* adopt Harbor's formats in any case. Whether we also call its runner is open. It
is the fastest way to a first verdict and to parity with published numbers, and it is one
more outside tool.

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
- **Open:** whether we call Harbor's runner or adopt only its formats and drive Docker ourselves. See section 5.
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
6. Harbor's runner, or only its formats with our own Docker driver.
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
