# Environment bank and task bank

Last updated: 2026-12-06. This is the first step: a tabulation of the environments and tasks
we can pick up to test an idea, what success looks like in each, what each makes available,
and which connectors it needs.

Nothing here has been run. Sources and how far we read them are in
[REFERENCES.md](REFERENCES.md).

## 1. How an environment earns trust

We use an environment for a result only once it has climbed this ladder.

| Level | Meaning | How it is reached |
|---|---|---|
| T0 Listed | We have read about it | An abstract or a listing |
| T1 Inspected | We have read its files | README, task format, a few task statements |
| T2 Runs here | One task runs end to end in our harness | Proof P0 |
| T3 Parity | Our run of a known agent matches a published number | Within run-to-run spread |
| T4 Used | A result of ours rests on it | Logged in EVAL.md |

Every environment below is at T0 or T1, except DABstep, which reached T2 on 2026-12-08: its questions run end to end in our harness and under Harbor. data-eng-bench's database file is downloaded and counted; none of its tasks has run.

## 2. Environment bank: what each one is

| Environment | What it is | Data | Code | Documents | Events or logs | Tasks | License | Harbor format |
|---|---|---|---|---|---|---|---|---|
| **data-eng-bench** | dbt tickets on one retail warehouse | One DuckDB file: 579 source tables, 19 schemas | A dbt project: 1,526 staging, 41 intermediate, 786 mart SQL files | None | None | 103 | Apache-2.0 | Native |
| **ADE-bench** | dbt tickets on ten small projects | DuckDB databases | Ten dbt projects of 2–57 models | None | None | 65 | Apache-2.0 | Adapter `adebench` |
| Spider 2.0, dbt set | Complete a missing data flow in a dbt project | DuckDB | dbt projects | Project notes | None | 68 | MIT | Adapter `spider2-dbt` |
| DABstep | Multi-step analysis of payments data | Files | None | Domain documentation | None | 450 | Not checked | Adapter `dabstep` |
| KramaBench | Data-to-insight pipelines over a pile of files | 1,700 files, 24 sources | None | Some | None | 104 | None listed | Adapter `kramabench` |
| DA-Code | Data-science coding tasks | Files | None | Not checked | None | Not checked | Not checked | Adapter `dacode` |
| BIRD | Text-to-SQL with outside knowledge | SQLite databases | None | Hints per question | None | Not checked | Not checked | Adapter `bird_bench` |
| DAB | One question across several database systems | PostgreSQL, MongoDB, SQLite, DuckDB | None | Descriptions, optional hints | None | 54 or 104 | None listed | Not found |
| DiscoveryBench | Find and check a hypothesis in datasets | Datasets | None | Metadata | None | Not checked | Not checked | Not found |
| InsightBench | Open-ended business analytics | Tables | None | A goal per dataset | None | Not checked | Not checked | Not found |
| AssetOpsBench | Agents for plant asset maintenance | Sensor data, failure modes, work orders | None | Not checked | Sensor time series | 141 | Apache-2.0 | Not found |
| SynthCorp | Generated enterprise data estates | Relational databases, up to 1K tables | None | Document store and a catalog | Simulation log | 256 | **Not released** | No |

One more environment is our own. **mini-shop** is a synthetic database of four tables built
by our workbench. Its true keys, joins and rules are known because we wrote them, and it can
be changed on purpose. It costs nothing to run and is used to develop and test, never as
evidence for a claim. It has an adapter and one task, `mini-shop.recover`; a mechanical
baseline with no model recovers 6 of its 10 known truths. See
[workbench/README.md](workbench/README.md).

Harbor is the runner that data-eng-bench ships with. Its repository holds 85 adapters that
put other benchmarks into the same task format (our count from the file listing).

## 3. Environment bank: what each one tests

| Environment | Operation | Task kinds | What success looks like | Brain levels | Connectors needed | Trust |
|---|---|---|---|---|---|---|
| **data-eng-bench** | Engineer; Discover through derived tasks | Build a reporting table, fix a model, dimensional models, snapshots, incremental pipelines | A hidden test suite builds the agent's models and compares the tables with a reference. Every assertion must pass | 1–3 | SQL, dbt project reader, sandbox shell, task format | T1 |
| **ADE-bench** | Engineer | Fix a bug, update a model, refactor, analysis. Some tasks have a vaguer prompt | dbt tests: the table exists and equals the solution table | 1–3 | The same | T1 |
| Spider 2.0, dbt set | Engineer | Write the missing models of a data flow | Execution-based comparison | 1–3 | The same | T0 |
| DABstep | Inquire, on defined questions | Multi-step analysis using rules from documentation | Exact answer match | 1–3, with rules from documents | File reader, document reader, Python | T0 |
| KramaBench | Discover (find the files), Engineer (build the pipeline) | Data-to-insight pipelines | The end result and the pipeline steps are scored | 1–2 | File reader, Python | T0 |
| DAB | Inquire | Questions needing several engines and mismatched keys | Answer match | 1–2, identity across systems | SQL for four engines | T1 |
| DiscoveryBench | Inquire | Search for and verify a hypothesis | Match with the target hypothesis | Uses 1–3 | File reader, Python, statistics | T0 |
| InsightBench | Inquire | Ask questions, interpret, summarize insights | Judged closeness to reference insights | Uses 1–3 | File reader, Python | T0 |
| AssetOpsBench | Engineer and Inquire, in a plant | Maintenance scenarios over sensors and work orders | Rubric metrics | 1–3, part of 4 | Sensor data, work orders | T0 |
| SynthCorp | Inquire | Analytics where the rule is in a document | Execution accuracy | 1–3, with documents | SQL, document store, catalog | Not released |

**Gaps in the bank.**
- **Nothing tests levels 4 and 5** (dynamics, what-if) on enterprise data.
- **Nothing covers a factory** with orders, work orders, lots and sensors together.
- **Only DABstep and SynthCorp put rules in documents,** and SynthCorp is not released.
- **Nothing in the bank changes over time.** Testing whether a brain keeps itself right needs an environment we change ourselves. SynthCorp simulates events over time, and is not released.

## 4. Connectors

A connector is how the harness reaches one kind of thing in an environment.

| Connector | What it does | Needed by |
|---|---|---|
| SQL engine | Runs queries and reads metadata. DuckDB first; SQLite, PostgreSQL, MongoDB and Snowflake later | data-eng-bench, ADE-bench, Spider 2.0, BIRD, DAB |
| Transformation code reader | Reads dbt models, their references, schema files and lineage | data-eng-bench, ADE-bench, Spider 2.0 |
| File reader | Lists and profiles CSV, JSON and Parquet files | DABstep, KramaBench, DA-Code, DiscoveryBench |
| Document reader | Reads markdown and PDF text | DABstep, SynthCorp, KramaBench |
| Sandbox shell | Runs a command and edits files inside the task container | Every Engineer task |
| Task format | Reads a task's statement, sandbox and hidden check, and reads the verdict | data-eng-bench natively; the others through adapters |
| Event reader | Reads event tables or logs | AssetOpsBench; any level 4 work |

Three connectors cover the first two environments: SQL, transformation code reader, and
sandbox shell with the task format.

## 5. Task bank

### 5.1 Task kinds by operation

| Operation | Task kind | Given | Produces | Success | Where the reference comes from |
|---|---|---|---|---|---|
| Engineer | Build a reporting table | A ticket, the project | New models | Hidden check passes | The benchmark |
| Engineer | Fix a broken model | A ticket, a broken project | A repaired model | Hidden check passes | The benchmark |
| Engineer | Dimensional model, snapshot, incremental pipeline | A ticket | Models and snapshots | Hidden check passes | The benchmark |
| Discover | Recover joins and keys | The warehouse and code, with some joins hidden | Statements | Share recovered; share wrong | The shipped code itself |
| Discover | Define a metric or a rule | The warehouse and code | A statement with a test | The test passes and matches the project's own definition | The shipped code itself |
| Discover | Pick the sources for a need | A question, the catalog | A set of tables | Overlap with the tables the reference used | The benchmark, for scoring only |
| Inquire | Answer a defined question | A question, data | A number or table | Match with the reference | The benchmark |
| Inquire | Explain a change | A dataset and a goal | A hypothesis | Match with the target hypothesis | The benchmark |
| Inquire | Open insights | A dataset and a goal | A list of insights | Judged against reference insights | The benchmark, then judges |

### 5.2 Task sets we can name today

| Task set | Environment | Operation | Tasks | Split | State |
|---|---|---|---|---|---|
| `mini-shop.recover` | mini-shop (synthetic, ours) | Discover | 1 | Not split | Runs: `uv run bh recover` |
| `deb-dev` | data-eng-bench | Engineer | 30 | Development | Listed in `tasks/data-eng-bench.csv` |
| `deb-test`, `deb-heldout` | data-eng-bench | Engineer | 36 and 37 | Test, held-out | Not drawn yet |
| `deb-joins` | data-eng-bench | Discover | To be derived | Not split | Proposed |
| `deb-drift` | data-eng-bench, changed in known ways | Refresh loop | To be derived | Not split | Proposed |
| `ade-all` | ADE-bench | Engineer | 65 | Not split | Not listed yet |
| `ade-vague` | ADE-bench | Engineer | The tasks with a vaguer prompt | Not split | Count not checked |
| `dabstep-dev` | DABstep | Inquire | 36: the benchmark's 10 with answers, and 26 template questions | Development | Runs: `uv run bh inquire` |
| `dabstep-test` | DABstep | Inquire | 120, a seeded draw | Test, frozen in `tasks/dabstep-splits.json` | Run once, 2026-12-08 |
| `dabstep-heldout` | DABstep | Inquire | 293 | Held-out | Run once, 2026-12-08, as totals |
| `dabstep-build` | DABstep data, tasks ours | Engineer | 7: one script that builds a small data product, a chart or a data-quality report | Development, workbench | Runs under Harbor: `workbench/README.md` |

### 5.3 The 103 data-eng-bench tasks

From each task's settings file. Ticket text, solutions and tests were not opened. The full
list is in [tasks/data-eng-bench.csv](tasks/data-eng-bench.csv).

| Category | Easy | Medium | Hard | Very hard | Total | In development set |
|---|---|---|---|---|---|---|
| analytics | 3 | 24 | 30 | 7 | 64 | 13 |
| development | 0 | 11 | 2 | 0 | 13 | 4 |
| dbt-models | 0 | 7 | 1 | 0 | 8 | 1 |
| database | 0 | 0 | 7 | 0 | 7 | 4 |
| data-engineering | 0 | 3 | 3 | 0 | 6 | 4 |
| debugging | 0 | 2 | 0 | 0 | 2 | 1 |
| dbt | 0 | 0 | 0 | 1 | 1 | 1 |
| dbt-snapshots | 0 | 0 | 1 | 0 | 1 | 1 |
| finance | 0 | 0 | 1 | 0 | 1 | 1 |
| **Total** | **3** | **47** | **45** | **8** | **103** | **30** |

The benchmark's README groups the same tasks differently (65, 16, 9 and 13). Every task asks
for 8 GB of memory.

## 6. Aspects to study, and where each can be tested

| Aspect | What it means here | Tested by | Environment | When |
|---|---|---|---|---|
| Ontology | Levels 1 to 3 as typed statements | Joins and keys recovered; statements that pass their test | data-eng-bench | Proof 2 |
| Semantic discovery | Discover fills the brain | A discovered brain against a hand-written one | data-eng-bench | Proof 2 |
| Reasoning and knowledge | Engineer does a ticket with the brain | Tasks resolved, with and without a brain | data-eng-bench, ADE-bench | Proof 1 |
| Long context | Structure against a large block of prose | The same content as statements and as plain notes | data-eng-bench | Proof 1 |
| Retrieval | Picking the few statements a ticket needs | Brief against whole index; word search against search by meaning | data-eng-bench, KramaBench | After proof 1 |
| Adaptation | The probe fits the harness to a new environment | Manual steps needed; same builder on a second environment | ADE-bench | After proof 2 |
| Connectors | One harness, many environments | Environments run with no code change | Each new environment | Ongoing |
| Uncertainty | Knowing how sure a statement or finding is | Are "tested" statements right as often as claimed? Does an agent abstain when it should? | data-eng-bench, DABstep | Later |
| Safety and trust | Wrong or hostile content must not reach an agent | Planted wrong statements; instructions hidden in documents | data-eng-bench; an environment with documents | Proof 2, then later |
| Self-updating | The brain notices a change and repairs itself | Drift sets | data-eng-bench, changed in known ways | Proof 4 |
| Self-improving | The brain learns from failed tasks | A learning curve on the test set | data-eng-bench | Proof 4 |
| Decision making | Choosing an action from findings | Not designed | Not chosen | Later |
| World models and simulation | Levels 4 and 5 | Needs event data | None in the bank | Open |

## 7. Where each environment lives, and how it is rebuilt

Benchmark material is other people's, with hidden tests and solutions, so it is never
committed. It sits in folders that git ignores, and this table says how to get it back.
Our task lists, which hold no test or solution, are in `tasks/`.

| Environment | Where | How it is fetched or built | Pinned at | Task list | Checked here |
|---|---|---|---|---|---|
| DABstep | `data/dabstep/` (data, questions, public scores) | Downloaded from Hugging Face; `bh dabstep` builds the database | dataset revision of 2026-12-08 | `tasks/dabstep-splits.json` | the whole benchmark, run |
| DABstep under Harbor | `external/harbor/dabstep/` | `harbor datasets download dabstep` | Harbor 0.28.0 | 450 tasks | oracle, and our agent |
| Our build tasks | `workbench/out/dabstep-build/` | `bh build-tasks` | our code | `workbench/README.md` | oracle 11 of 11 |
| ADE-bench (dbt Labs) | `external/harbor/ade-bench/` | `harbor datasets download ade-bench`; each task's image downloads its DuckDB file from Google Drive at build | Harbor 0.28.0 | `tasks/ade-bench.csv`: 48 (Harbor's snapshot: 39 base tasks and 9 prompt variants; ADE-bench itself has 65, 60 ready, all on DuckDB. Missing: airbnb010–013 and the 17 helixops_saas tasks, see DECISIONS 2026-12-09) tasks, 6 projects, 9 easy, 27 medium, 12 hard | oracle 1 of 1 |
| data-eng-bench (Snowflake Labs) | `external/data-eng-bench/` | `git clone` without Git LFS; put `data/data-eng-bench/retail.duckdb` in `base-image/database/` (its hash matches the pin); `docker build base-image/ -t ghcr.io/snowflake-labs/data-eng-bench-base:1.0.0` | commit 74d4bcd | `tasks/data-eng-bench.csv`: 103 tasks | oracle 2 of 2 on the fast subset |

**Running data-eng-bench with Harbor 0.28.** Its tasks' compose files expect variables an
older Harbor set. Before `harbor run`, set `DB_TYPE=duckdb` (the compose default is
Snowflake), `TEST_DIR=/tests`, and `HOST_VERIFIER_LOGS_PATH`, `ENV_VERIFIER_LOGS_PATH`,
`HOST_AGENT_LOGS_PATH`, `ENV_AGENT_LOGS_PATH` to a scratch folder and two unused container
paths. Each task asks for 2 CPUs and 8 GB, so on this laptop they run one at a time.

**dbt** is installed inside each benchmark's image, not on this machine: data-eng-bench's
image has dbt-core 1.10 with DuckDB 1.2.2 and the 504 MB warehouse at
`/app/database/retail.duckdb`; ADE-bench's has dbt-core 1.10.11 with DuckDB 1.3.0. Harbor
starts a container for each task and removes it when the task ends.
