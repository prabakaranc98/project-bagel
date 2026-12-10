# Decisions log — NYC Open Data × Semantics × Agents

Newest first.

## 2026-12-10 — Field study done; five candidate contributions proposed
- Decided (by us): the new direction starts from the field, not from our project's structure. Design and contributions come after the field is understood.
- Done: five scouts mapped the field. Their notes are in `field-study/`: neuro-symbolic AI (65 sources, with the EMNLP 2025 tutorial's slide text), ontologies and knowledge graphs (45), autoformalization and verification (45), reasoning, evals and trust (40), and applications in eleven domains (100). Most sources are abstract only. The key ones are in REFERENCES.md.
- Synthesis (`field-study/MAP.md`): seven threads cut across the areas:
  - translating into formal form is the bottleneck;
  - a check is only as good as its specification and its harness;
  - soundness costs coverage;
  - where knowledge and logic should live;
  - agreement is the expensive part of meaning;
  - whether evals measure what they claim is unsolved;
  - domains differ in how cheaply truth can be checked.
- Proposed, for debate: five candidate contributions, each with its closest work and a test that can fail:
  - C1, the faithfulness of formalized business meaning, judged by comparing how definitions behave on the data;
  - C2, measuring the checker by planting faults;
  - C3, the verifier tax as a curve, with abstention scored honestly;
  - C4, designing for agreement rather than automation;
  - C5, structure against scale, where truth can be executed.
- Next: the citation verifier checks the key sources; we read twelve of them in full; we confirm three gaps the scouts reported as absent (LLMs with Datalog; faithfulness metrics beyond mathematics and law; structure against scale in data domains). Then we choose.

## 2026-12-10 — Further work, proposed: an opinionated ontology and a neuro-symbolic brain
- Proposed, not decided: our next research direction. An ontology as a typed spine of the brain, holding only what must be exact and nothing else holds: identity across sources, rules that compile to SQL, and permissions for actions. Metrics stay in Ossie and prose stays in OKF. The model proposes and chooses; the ontology, a compiler and checks decide.
- Open for debate, six decisions:
  1. a thin spine or a full one;
  2. the formalism (a SQL-compilable subset of Datalog that round-trips to Ossie, against OWL/RDF);
  3. bounded planning, or a free agent with a verifier;
  4. who builds it: machines propose, code checks, people sign decisions;
  5. self-reference as a read-only view over provenance, trust and versions, never self-grading;
  6. truth under change, tracked through the usage meter's dependencies.
- Proposed research question: does the value of explicit semantics shrink as models get stronger, and does it level off where definitions are decisions? On DABstep the layer added 31–33 points for small models and 21.5 for gpt-6-luna, on different question sets and judges, so this is only a hint.
- Kept as references (REFERENCES.md, neuro-symbolic systems): AWS's ARc (arXiv 2511.09008, read in part), the Neuro-Symbolic AI Group's EMNLP 2025 tutorial (landing page only; slides not read) and its talks index.
- Next, when we take it up: read the tutorial's slides and the neuro-symbolic position papers, then write A21 in ALPHA.md with the closest work and a test that can fail.

## 2026-12-10 — Slide 17 shows the bridge
- Done: slide 17 now shows how an agent uses the layer. It has three blocks:
  - the brain: the Ossie file, the check against the data, and the compiler;
  - the semantic bridge: the outline, `semantic_describe`, `semantic_query`, `semantic_compile`, views, the usage meter, the MetricFlow emitter and the gate;
  - the agent and the data.
- The proposed modules from DESIGN.md sections 22–23 (OKF notes, signed surfaces, freshness) are drawn dashed.
- "At hundreds of tables" moved to `presentation/appendix.md`. Its point, that the agent holds an outline and never all 8,347 columns, is now on the bridge slide. The deck stays at 25.

## 2026-12-10 — Rule 23 on the DABstep layers; the deck names each layer by its version
- Measured, `bh layer-check` with no model. The five DuckDB tables were exported to Parquet as a lake, so a dbt project could be generated over them:
  - version 3 (`brains/dabstep/semantic_model.yaml`): loads, passes Apache's validator, and converts; MetricFlow accepts 5 semantic models and 7 metrics with 0 errors. A semantic layer by rule 23.
  - versions 0 and 2, and the learning loop's rounds (round 2 checked): drafts. They load and validate (version 2 with 3 non-portable extensions), but MetricFlow gets no metrics, because their measures have no time dimension.
- Which layer each result used:
  - DABstep 43% → 64–80%: version 2.
  - Small models: version 3.
  - Learning loop: version 0 and the rounds built on it; the hand-made row is version 3.
  - Our build tasks (v2 runs): version 3.
- Decided (by us, applying rule 23): the deck names a draft by its version ("our layer, v2"), never "the semantic layer". Slide 18 says which versions pass the gate. Version 3 is version 2's definitions moved into portable Ossie, recorded as giving the same results, but the 445-question run was not repeated with it.
- Done, from an independent review of the 25 slides:
  - a clipped label on slide 4;
  - the counts on slide 16 (80 proposed, 6 refuted, 74 kept), and 48 tasks and 131 files on slide 23;
  - "Three rounds" and "+5 to +8 points" for the learning loop, not the best round alone;
  - what the 64–80% range means, and where the public agents' scores come from;
  - DABstep described on slide 18;
  - MADS, OKF, S and C spelled out; "rule 23" put in plain words;
  - repository paths taken out of the source lines;
  - contact details on the closing slide;
  - reference names matched to the source lines;
  - six missing read statuses added to `presentation/REFERENCES.md`.
- Left as they are, for us to decide: moving slide 13 (after AGI) and slide 17 (hundreds of tables); headers on slides 8, 9 and 11 that name a topic rather than state a claim; fern on label text; the off-palette greys.

## 2026-12-10 — The shared deck is 25 slides, and its references are plain links
- Decided (by us): the deck we share is exactly 25 slides, 24 plus references. "Five things we learned" left it, since the closing slide's three ideas say the same. The appendix (64 slides) moved to `presentation/appendix.md`, so nothing is lost.
- Decided: the references slide lists author, year, title and link only, and the source lines on slides drop "read in part" and similar notes. Read status stays where rule 4 needs it, in `REFERENCES.md` and `presentation/REFERENCES.md`. The list now matches what the 24 slides cite, and it adds our code and our traces.

## 2026-12-09 — The talk's title says analytics, not stack
- Decided (by us): the title is now "Semantic Layers and Agentic Data Analytics", replacing "Semantic Layers and the Agentic Data Stack". The subtitle is unchanged. Changed on the title slide, the footer, the closing slide, the storyboard and both worldview posters.

## 2026-12-09 — Our traces go public on Hugging Face
- Decided (by us): every run's records and traces are published as a public Hugging Face dataset, `prabakaranchandran/brain-harness-traces`, under CC BY 4.0. This is the hosted service rule 11 asks us to log. Uploaded 2026-12-09 after a last look: https://huggingface.co/datasets/prabakaranchandran/brain-harness-traces (commit 2b2db11, 47 files; every file's size and hash checked against the local export).
- Left out, by `experiments/export_traces.py`:
  - Harbor's `verifier/` folders (grader output);
  - every per-question trace and answer of DABstep's 413 test and held-out questions, kept as pass, score and cost only. DABstep does not publish these answers, and rule 22 reads them as totals. A question counts as closed wherever it ran, so the learning loop's three batches (drawn from the 413) and the improver's reading trace are left out too. Its layer versions, its edits and its plan stay;
  - folders of answers kept for checking our judge, and Harbor's job-level logs for closed questions;
  - local paths, replaced by `<repo>`, `<home>` and `<user>`. Archive headers carry no owner.
- Checked: `--check` reads the export back and fails on any of the above. It passed on 44 runs, 22,917 files and 8,693 records (31 MB). A search for our name, email and user name found only a public package's author line, inside the ADE containers.
- Found: our catalog's "KramaBench (MIT)" named the institute, not a licence; the repository lists none. Corrected in the catalog. ADE-bench's project databases also state no licence; the card says both.
- The card (`experiments/traces-card.md`) asks that the traces not be used to train models evaluated on these benchmarks.

## 2026-12-09 — ADE clean protocol: four attempts complete
- Measured, `runs/ade-v2`, frozen copy 9, 48 entries, 192 trials an arm; attempt 4 had no failed starts:
  - no layer 60.9%, documented 64.1%, Sol's one-time layer 63.5%;
  - documented minus none +3.1 points (interval −4.7 to +11.5);
  - Sol minus none +2.6 (−7.3 to +12.0);
  - Sol minus documented −0.5 (−9.4 to +7.8);
  - pass@1 against pass@4, on 33 tasks: 63% against 76% with no layer, 69% against 79% documented, 69% against 82% with Sol.
- Read: the fourth attempt pulled both gains from +4.9 toward zero. Still a small gain inside the noise, and not a result we claim. The smallest gain 33 tasks can detect at this noise is about 14 points; 48 entries with four attempts would detect about 8.
- With a layer, the agent ran fewer commands (11 against 14) and edited sooner (after 4 commands, not 6), at about 1.4 times the tokens.
- The deck, README, PLAN and the experiments index now report four attempts.

## 2026-12-09 — Correction: ADE ran three attempts, not four; KramaBench complete
- Found, our own error: ADE attempt 4 never ran. At 16:14, during a network outage, Harbor could not be installed and every arm failed within seconds, but the launcher only waited on its arms and logged "attempt 4 done". The ADE results reported above as "four attempts" rest on three.
  - Fixed: `experiments/freeze.sh` now has a `check` that reports any job with fewer trials than expected, and both launchers call it after every attempt.
  - Attempt 4 is running again from the same frozen copy.
- Measured, ADE clean protocol, three attempts complete (36 trials that failed to start were rerun; 144 trials an arm):
  - no layer 59.7%, documented 64.6%, Sol 64.6%;
  - documented minus none +4.9 points (interval −3.5 to +14.6);
  - Sol minus none +4.9 (−5.6 to +14.6);
  - pass@1 against pass@3: 62% against 73% with no layer, 69% against 79% documented, 71% against 82% with Sol.
- Measured, KramaBench legal fair run, complete (two attempts, 43 failed starts rerun, 60 trials an arm):
  - no layer 82% (exact-answer tasks 76%), code layer 82% (78%), MADS layer 80% (74%);
  - paired differences 0 to +1.7, inside the noise;
  - median files opened 5, 2 and 2; median tokens 39k, 87k and 103k.
- Read: unchanged. On ADE, a small gain inside the noise; on KramaBench, the same accuracy with fewer files opened.

## 2026-12-09 — The talk presents DABstep as results, and larger estates as work in progress
- Decided (by us): the talk's results are the DABstep experiments, which are complete.
  - ADE-bench, KramaBench, TACO and the candidates (BEAVER, LiveSQLBench, data-eng-bench) are shown as "scaling up, work in progress": what each tests, what we built for it, and its first signal, with no claim.
  - The ADE chart moved to the appendix, intact.
- Decided: ADE-bench and KramaBench stay in the programme as future experiments to probe further (PLAN E5, E9), with more rounds for the auto-generated layers.

## 2026-12-09 — Results for the session: ADE clean protocol final; KramaBench fair run preliminary
- Measured, ADE-bench clean protocol, four attempts (`runs/ade-v2`, frozen copy 9, 48 entries, 396 trials scored; 34 failed to start on Docker and are being rerun):
  - no layer 59.7%, documented 63.9%, Sol's one-time layer 66.4%;
  - documented minus none +3.8 points (interval −5.2 to +13.9);
  - Sol minus none +4.9 (−5.6 to +14.6);
  - Sol minus documented +1.0 (−11.1 to +11.8).
- Read: a small, steady gain inside the noise, as dbt's own skills found on ADE-bench (56% to 58.5%, read in part). Not a result we claim; the smallest gain 33 tasks can detect here is about 17 points.
- Measured, KramaBench legal, our no-shortlist variant, realistic harness (`runs/krama-v4`, frozen copy 12). Preliminary: about 30 scored trials an arm, mostly attempt 1. A network outage between about 16:10 and 16:55 failed some trials of attempt 2, which are being rerun.
  - no layer 80% (exact-answer tasks 73%);
  - code layer 82% (80%);
  - MADS-built layer 79% (76%);
  - paired differences 0 to +5, inside the noise;
  - median files opened 5, 2 and 2; median tokens 47k, 87k and 102k.
- Read: with a fair harness, the layer did not change accuracy on 131 files, but it changed how the agent got there: two files opened instead of five, at about twice the tokens. Both lake layers are drafts by rule 23.

## 2026-12-09 — How context, ontology and semantic layer nest, checked against vendors; closest work to MADS
- Checked a proposed framing: "the ontology is the structure of a unified context layer; the semantic layer is a computable subset inside it". All pages read in part through a fetch tool; arXiv abstracts only. Full tables in `presentation/scout/unified-context-research-2026-12-09.md`.
  - Supported: a semantic layer of computable definitions sits inside a wider context layer (Databricks: UC semantics are "the modeled knowledge in Genie Ontology"; Snowflake Horizon Context; Hex; Anthropic; Fivetran Agents Schema).
  - Not supported as stated: the ontology as the structure of that layer.
    - Databricks names the whole context layer "Genie Ontology".
    - Microsoft Fabric IQ keeps "the source semantic model" as "the owner of the DAX expression"; its ontology aligns terms.
    - Palantir's Ontology also acts, through action types and functions.
- Proposed, the framing we use: the context layer holds a semantic layer of computable definitions that people own. Where an ontology exists, it is the shared vocabulary that links context items and points to the semantic layer's computations, without owning them. `DESIGN.md` 24.1 is changed to match.
- Found, closest work to MADS (abstracts only, to read before any claim of novelty):
  - GATE, arXiv 2606.05634, "Bootstrapping Semantic Layer from Execution for Text-to-SQL": groundings kept only when execution supports them;
  - OGDA, arXiv 2611.12114: a proposer agent induces the ontology and a verifier checks it against the data;
  - Snowflake's Autopilot generates semantic views from query history, with each change an "inline diff that you can accept or reject".
- Found, evidence against layers built without people:
  - Anthropic: definitions generated from raw tables and query logs were "net-negative on our evals versus a smaller, human-curated layer";
  - MotherDuck: a model-built layer scored 95% against 100% for Markdown plus SQL;
  - dbt's own skills on ADE-bench: 56% to 58.5%.
  - Every vendor puts a person's accept or reject on generated drafts.
- Found: OKF has no published use at scale. Google's Knowledge Catalog ingests it, shown on a synthetic bundle of 17 entries.
- Read: our results sit with these. A checked layer helps where it computes what the agent cannot (DABstep). Generated layers have not yet shown a gain on build tasks (ADE). A person's review is the step every shipping product keeps.

## 2026-12-09 — The KramaBench legal lake, rebuilt with the fixed reader (MADS stages 0 to 5)
- Measured (`brains/kramabench/legal/build-built.json`, gpt-6-luna, $0.081):
  - stage 0: 131 files;
  - stage 1: the header row found and thousands separators parsed, so 138 integer fields instead of 0;
  - stages 2–3: agents proposed 80 parts, the critic refuted 6, and 74 were kept (descriptions, plus 6 field notes with aggregation and synonyms);
  - stage 4: one Ossie file;
  - stage 5: a draft by rule 23, with no time column for MetricFlow.
- Examples of what code could not find: two files both named Massachusetts.csv are the fraud and the identity-theft extracts; "source-note rows are not observations".
- Code discovery took from under a second to about 16 seconds, depending on the machine's load. We say "seconds".

## 2026-12-09 — Runs interrupted by restarts; Docker's networks ran out; the code put in place
- Found: three restarts of our working session stopped the runs it had launched, twice. The partial attempts were set aside (`runs/ade-v2/partial*`, `runs/krama-v4/partial*`) so the arms stay balanced, and the runs were started again detached from the session. Their cost stays in the ledger.
- Found: Docker ran out of network address space ("all predefined address pools have been fully subnetted"). 12 networks left by the stopped runs held it. Trials failed at container start, before any model call.
  - Decided (by us): remove exactly those 12 networks, named after our trials, with no container attached. Nothing in use and nothing of other projects was touched.
  - Every trial since has started cleanly.
  - The trials that failed are rerun at the end, so every arm covers the same tasks.
- Found, our own mistake: the script that writes the KramaBench no-shortlist variant was run once against the live variant folder during a run. It rewrote identical files: a fresh copy matches the live one byte for byte. It now refuses to overwrite an existing task folder without `--force`.
- Done, the code put in place:
  - `bh lake-build` (a lake's code layer, then MADS agents with `--agents`), with a test;
  - `experiments/`, the launchers of E5 and E9 made independent of where the repository lives, a shared `freeze.sh`, the variant script, and an index;
  - `tasks/ade-48.txt`;
  - three unused imports removed. 166 tests pass.

## 2026-12-09 — ADE-bench, clean protocol, interim after 2 of 4 attempts
- Measured (`runs/ade-v2`, frozen copy 9, 48 entries, arms side by side; `ade_attempts.py --runs ade-v2`, `ade_variance.py --runs ade-v2`):
  - no layer: 59.4% (96 trials);
  - documented: 66.3% (95);
  - Sol's one-time layer: 65.6% (96);
  - documented minus none: +6.2 points (interval −4.2 to +17.7);
  - Sol minus none: +6.2 (−4.2 to +16.7);
  - Sol minus documented: +0.0 (−11.5 to +11.5).
- The same agent against itself, attempt 2 minus attempt 1, on the 33 evaluation tasks: −3.0 points (−12.1 to +6.1) with no layer, against +12.1 under the first protocol. Most of the earlier spread came from running conditions at different times.
- Room for choosing among attempts, on the 33 evaluation tasks: pass@1 against pass@2 is 62% against 67% with no layer, 72% against 78% documented, 71% against 79% with Sol. The gate for alpha A19 is open so far.
- Read: a steady +6 for both layers, not yet beyond the interval. Attempts 3 and 4 are running.

## 2026-12-09 — Harness check: our agents were never told the layer is the default path
- Checked what each agent sees:
  - DABstep (Inquire): framed for answering.
  - ADE (Engineer): framed for building.
  - KramaBench (Engineer): framed for building, though its tasks are answering from files, and the first message called a lake of files "this database".
  - In all three the layer was one optional line ("use `semantic_describe` for any part of it"). Nothing said what it is for, that it is the default path, or that the agent should cite what it used.
- Compared with others' published setups (all read in part):
  - Anthropic makes the semantic layer "the mandatory default path for every data question", with a router, a SQL reviewer and a provenance footer.
  - Hex "heavily prioritizes semantic models".
  - Fivetran found optional docs read 0.09 times a run, and zero wrong answers once they were required.
  - Our own ADE trials read the layer about once a trial.
- Found, a discovery bug: the FTC CSVs open with a title line and a blank line before the header, and write numbers as "1,299". Our lake reader took the title as the header, so most files became two meaningless text columns. The layer the agent saw was wrong.
  - Fixed in `discover/lake.py`: code finds the header row, parses thousands separators, and writes the pandas reading recipe into each dataset's description. `layer-check` uses the same reader. Two new tests; 165 pass.
  - The legal code layer now types 138 fields as integers.
  - It is still a draft by rule 23: there is no time column, and names such as `# of Reports` break MetricFlow's naming.
- Done, two harness options, general and the same text on every benchmark:
  - `prompt=analyst`: answering from files in a sandbox;
  - `layer_first=true`: one paragraph, in every layered arm. The layer is the default path; use its definitions over guesses; compute through a metric when one fits; say when it does not cover something; check against keys and grain before finishing; name the parts relied on.
  - Arm names now carry the layer and these options, for example `lake-code-first-analyst`.
- Stopped: the KramaBench runs on frozen copies 10 and 11 (wrong map, building prompt). The pilot's numbers are kept as a record and not interpreted.
- Running: the realistic run, `runs/krama-v4`. No shortlist; analyst prompt in all arms; layer-first in both layered arms; the agent-built layer rebuilt with the fixed reader; three arms side by side; two attempts.
- Measured on ADE, the first protocol, now complete: per-task layers on all 33 evaluation tasks, 57.6% against 58.2%, −2.8 points (interval −15.9 to +9.1). Inconclusive.

## 2026-12-09 — KramaBench legal: the pilot, and why its tasks hide the navigation problem
- Measured, pilot (frozen copy 10, one attempt, side by side, 30 health-checked tasks):
  - no layer: 76.7% (23 of 30);
  - the code-layer draft: 73.3% (22 of 30);
  - difference −3.3 points (interval −20.0 to +13.3), no difference shown;
  - the draft doubled the tokens (median 20k → 46k a trial), at $0.004 to $0.006 a trial;
  - no run errors.
- Found: every legal instruction names the 10 or 11 files to use, out of 131. The benchmark does the navigation, so a map of the lake has little to add and mostly costs tokens. The pilot does not test what a layer is for at scale.
- Decided (by us, to test the large-estate claim): a derived variant, `external/harbor/kramabench-nohint/`. Same 30 questions, data and grader; only the shortlist is replaced by "there is a data lake of 131 files from the same source. Find the files you need."
  - It is labelled as our variant and never reported as KramaBench's score.
  - Harbor's oracle checks it before any agent runs.
  - Arms: none, code-layer draft, MADS-built draft; two attempts; frozen copy 11; `runs/krama-v3`.
- Running as well: the same three arms with the shortlist, as the benchmark ships (`runs/krama-v2`).

## 2026-12-09 — `bh layer-check` built: one of four layers is a semantic layer
- Done: `src/brainharness/harness/layer_check.py` and `bh layer-check LAYER [--project P | --lake DIR]`, with 19 tests (163 pass). It runs rule 23's three steps. Step 3 is reported NOT RUN, never passed, when no target is given or a tool cannot start. MetricFlow runs with `--skip-dw`, so the manifest is checked but not the data.
- Measured:

| Layer | Loads | Apache validator | Converts; MetricFlow accepts | Verdict |
|---|---|---|---|---|
| ADE airbnb, Sol one-time | yes | passed | passed: 12 semantic models, 3 metrics from the layer plus 11 row counts; 0 errors | semantic layer |
| DABstep v3 | yes | passed | not run: no dbt project to target | draft |
| KramaBench legal, code | yes | passed | failed: no metrics; a time-spine check fails | draft |
| KramaBench legal, MADS-built | yes | passed | failed, the same way | draft |

- Found: all 323 fields of the legal lake are typed as text. The FTC CSVs write numbers with thousands separators, and both code discovery and our agents left them as strings. With no numeric or time column, MetricFlow can define no measure. This is a miss of MADS stage 1 (exploration: types and units), not of the emitter.
- Proposed, ours to decide:
  1. Rule 23's step 3 counts only metrics the layer itself defines. Row counts the emitter adds do not make a layer pass, or a layer could pass on scaffolding alone.
  2. A lake layer may declare a time field from the data (such as the data book's year), as dbt's own skill advises when a model has no time column. The builder decides this from evidence, never the emitter.
  3. MADS stage 1 gets a typing step: numbers stored as text (separators, percent signs, currency) are detected by code, and the cast is a checked part.
- Consequence: the KramaBench arms now running compare an agent with no layer against agents given layer drafts (maps with meaning), not semantic layers. We report them that way.

## 2026-12-09 — The context layer in OKF, linked to the Ossie layer; bridges for execution (proposed)
- Read: OKF, the Open Knowledge Format (Google Cloud, June 2026).
  - Spec v0.2 read in part from the original repository, which now points to `open-knowledge-format/open-knowledge-format` (spec v0.3, Apache-2.0).
  - Its use case `usecases/ossie/` was read in part.
  - OKF is a directory of markdown concepts with YAML frontmatter. Only `type` is required. It has provenance (`sources`), trust (`generated`, `verified`, giving tiers: unverified, machine-confirmed, human-reviewed), lifecycle (`status: draft | stable | deprecated`, `stale_after`), an index file per folder, and "Attested Computation" concepts.
  - The Ossie use case links a concept to an Ossie model at a pinned version (`semantic_model`, `semantic_model_version: sha256:…`), with prose links to `#metric:` and `#field:` inside it. A stage-two "surface" lists the dimensions a metric accepts, so other requests are rejected.
  - Its "spectrum" names our failure: agents fail most on described metrics, where they "invent the missing thresholds and joins".
- Proposed, the division:
  - The semantic layer stays Ossie, under rule 23.
  - The context layer becomes an OKF bundle per estate, generated by our discovery:
    - each agent-written note becomes a concept with `generated.by` set to the agent and model;
    - `verified` by `process:brainharness-critic` when its query ran and the critic did not refute it, which makes it machine-confirmed;
    - `status: draft` when unverified, and `sources` citing the files, columns and queries.
  - The two are linked by OKF's stage one. Stage-two surfaces for the few metrics a benchmark leans on.
- Proposed, bridges for execution, so the agent works on Ossie itself:
  - in each container, a small toolkit: describe, compile and query through our compiler on DuckDB, over views for a lake. The agent asks for a metric and dimensions, not a query, as OKF's use case puts it;
  - for building work, an "update the layer and validate" tool, so a model the agent adds enters the Ossie file and passes rule 23 before the agent is done;
  - MetricFlow stays the dbt-native bridge.
- Proposed, where to test: large estates only, where an agent cannot hold the schema. KramaBench legal (131 tables) first, then a larger healthy benchmark. Arms: none; Ossie; Ossie plus OKF. Measures:
  - exact-answer accuracy;
  - conflicts resolved: when two files or definitions disagree, did the answer follow the canonical one;
  - requests rejected by a surface instead of answered wrongly.
- Not added yet: OKF's validator or skills as dependencies. That needs a decision once a first bundle exists.

## 2026-12-09 — A semantic layer must be Ossie and must convert (rule 23)
- Decided (by us): whenever we say "semantic layer", it is an Apache Ossie file that loads, passes Apache's validator, and converts to at least one other format whose own tool accepts it. Otherwise we are describing a hard-coded structure of our own and fooling ourselves. Recorded as rule 23 in `AGENTS.md`.
- Checked the same day:

| Layer | Ossie library loads | Apache validator | Converts and its tool accepts it |
|---|---|---|---|
| DABstep, hand-made v3 | yes | passed | not yet run |
| ADE, Sol's six one-time layers | yes | 6 of 6 passed | `bh dbt-emit` → `dbt parse` 6 of 6; MetricFlow 4 of 6 as emitted, 6 of 6 with a row-count metric per model |
| ADE, other agent-built and per-task layers | yes | all passed | not yet run |
| KramaBench legal, code layer | yes | passed (323 portable fields, no extensions) | Apache's `ossie-to-msi` converts it (131 semantic models), but MetricFlow rejects it with 262 errors: 131 with no primary entity, 130 names with a double underscore, no metrics |

- Read: the code layer of a lake is valid Ossie but only a draft by rule 23. Code cannot decide metrics, and a lake has no dbt models for our emitter to point at.
- Next, proposed:
  1. a conformance command that runs all three steps on any layer;
  2. for a lake, a generated dbt wrapper (one model per file) so the emitter and MetricFlow can check it;
  3. the agent-built lake layer to add metrics and primary entities, then pass the same gate before it is scored as a semantic layer.

## 2026-12-09 — A larger estate for answering: TACO checked and set aside; data-eng-bench to the backlog
- Decided (by us): data-eng-bench goes to the backlog. The larger scale should test answering and analytics pipelines on about 100 or more tables, run locally.
- Measured, the local setup on TACO's US open-data databases (registered in the catalog as `taco-us`, unverified):
  - DuckDB opens the SQLite file in place. No server, Docker or GPU is needed.
  - City of Seattle: 163 tables and 4,368 columns; opened in 0.1 s; code discovery with no model took 14.7 s and gave 163 datasets and 5 joins.
  - Vermont: 15 tables in 0.4 s.
  - Disk is the limit: 18 GB free. The whole set is about 15 GB; New York City alone is 2.6 GB.
- Found, against TACO: in 40 sampled Seattle questions, 8 name Chinese places ("Chaoyang District"), and some do not match their gold SQL. One question about illegal dumping is graded against a query on rental licenses. Every column is typed TEXT, and tables carry no descriptions. A layer cannot help an agent reach a gold answer that does not fit its question, so we do not score on TACO. Its Seattle database is used only to measure discovery at scale.
- Found: Harbor's reference solution passes 3 of the 27 new ADE-bench variants. ADE-bench moved to patch-based solutions in April 2026 (its #142), after Harbor's adapter was written. Fixing it means reading how solutions are applied, so it goes to a separate agent that reports only the fix. Not done yet.
- Proposed, for answering at about 100 tables:
  - BEAVER (real enterprise warehouses of 97, 349 and 366 tables; gated on Hugging Face behind contact details, which is our decision; MySQL dumps to convert);
  - or LiveSQLBench Large (about 54 tables and 1,000 columns each, PostgreSQL, checked test cases).
  - Neither can be ready the same day.
- Not used: Hugging Face Jobs for now. It is a hosted service (rule 11) and would need our Hugging Face token plus the OpenAI key as a job secret. It is worth a decision when the estate outgrows the disk.

## 2026-12-09 — The full ADE-bench set, the dbt emitter as a module, and the experiment reframed
- Decided (by us, after the coverage check): bring in the 21 ready ADE-bench tasks Harbor's snapshot left out.
  - Generated with Harbor's own ADE-bench adapter from the current repository: 27 variants (21 base tasks, 6 prompt variants) in `external/harbor/ade-bench-extra/`.
  - A local patch to the adapter in `external/harbor-src`: when no Google Drive ID is known, the image downloads the database from ADE-bench's GitHub release. Only helixops_saas needed it.
  - Our six local databases match the release files in size.
  - Harbor's oracle (the reference solution) is checking that every new task builds and passes. No model is called.
- Done: `src/brainharness/harness/bridge/dbt_yaml.py` and `bh dbt-emit`, with 35 new tests (142 pass).
  - All six Sol layers pass `dbt parse`.
  - MetricFlow validates 4 of 6 as emitted, and 6 of 6 with a row-count metric per model.
  - It follows dbt's own `building-dbt-semantic-layer` skill (legacy spec, for dbt-core 1.10): entities named for the concept, counts written as sums.
  - Not handled yet: `FILTER` metrics (9) and measures on models with no time column.
- Proposed: the experiment reframed in `DESIGN.md` section 22.
  - Two layers: semantic (executable definitions) and context (conventions and evidence, with citations).
  - Two workflows: answering and building. Three scales: DABstep, ADE-bench, data-eng-bench.
  - Arms: a 2×2 of none, semantic, context and both, with strata fixed before any result.
  - Scale 1 first, with DABstep's manual as the context. Scale 2 needs a gpt-6-luna cap decision, about $19.
- Not done, on purpose: no rule in the prompt that pushes the agent toward either layer. The design measures what the agent does with each when it can call it.

## 2026-12-09 — What ADE-bench covers, what we ran, and what dbt itself says about a layer for it
- Checked, ADE-bench's live repository (each task's `task.yaml`, read only for its databases and status; no prompt, solution, test or planning document opened):
  - 65 tasks: 60 ready, 4 in development, 1 open.
  - Every task runs on DuckDB; 58 also run on Snowflake. No task needs Snowflake.
- Found: we ran Harbor's packaged snapshot, 48 entries: 39 base tasks plus 9 prompt variants. 21 ready tasks are not in it:
  - airbnb010 to 013, added in March 2026;
  - a whole project, `helixops_saas`, 17 tasks added on 2026-03-30. It is a SaaS business: billing snapshots, monthly revenue, usage, engagement, support SLAs. It is the most metric-heavy project in the benchmark, and we have never run it.
- Not read, on purpose: `docs/superpowers/plans/2026-03-18-helixops-saas-tasks.md` in their repository. A plan for writing the tasks likely describes their bugs, and reading it would break our evaluation isolation.
- Read, dbt's own agent skills (`dbt-labs/dbt-agent-skills`, Apache-2.0), which ADE-bench installs with `--plugin-set all-dbt-skills`:
  - they include `building-dbt-semantic-layer`, so dbt does equip agents to build a semantic layer;
  - their skill for answering questions says "semantic layer first", but "NOT for validating, testing, or building dbt models during development";
  - ADE-bench's `dbt-mcp` plugin set runs the dbt MCP server with `DISABLE_SEMANTIC_LAYER: "true"`.
- Read: dbt places the semantic layer in answering questions, not in building models. That matches our results: it helped on DABstep (questions) and has not on ADE-bench (building). No source we found tests a layer on ADE-bench itself, so this is the field's open question, not only ours.
- Proposed, ours to decide:
  1. generate the 21 missing tasks into Harbor's format from the current repository with Harbor's ADE-bench adapter;
  2. build helixops_saas's one-time layer. Sol has $1.39 of its $8 left, and the other projects cost $0.87 to $1.92, so this needs a small raise or gpt-6-luna as the builder;
  3. run the clean protocol on them as a project no part of our system has seen.

## 2026-12-09 — A dbt-native bridge: MetricFlow works in ADE's image; the reference converter does not fit our layers
- Prototype, by a subagent, in throwaway containers from a local ADE image; nothing written back. Code and results kept in `runs/dbt-bridge-prototype/`.
- Measured:
  - `dbt-metricflow` 0.10.1 installs into ADE's image in 3 seconds and changes no pinned package (dbt-core 1.10.11, dbt-duckdb 1.9.3).
  - Our own emitter writes an Ossie layer as dbt semantic YAML. `dbt parse` accepted all 35 layers tried. MetricFlow validated 30 of 35 once each model had a row-count metric; the other 5 describe source tables only.
  - Two queries were checked against plain SQL:
    - a join through an entity matched exactly;
    - a 30-day rolling total gave 834, 2,745 and 4,370 as a non-additive measure. A plain SUM gives 886,234, 4,380,580 and 6,915,656, which is the mistake an agent makes when it sums a rolling total.
  - The reference converter (`ossie-dbt ossie-to-msi`) validated 0 of 30 of our layers:
    - composite keys abort it (47 of 131 keys);
    - it drops metrics defined on a dataset, aggregation hints and notes;
    - it names entities after foreign-key columns, so most joins do not connect;
    - it writes a MetricFlow format that dbt-core 1.10 loads without the aggregation.
  - Semantic models must point at dbt models through `ref()`. Four of the six project layers describe source tables only; the Sol and per-task layers do cover models.
- Read: a dbt-native layer can carry computation the agent would otherwise get wrong, such as non-additive measures. That is the kind of information that helped on DABstep. It has not been measured on ADE-bench, so it is a claim to validate.
- Proposed:
  - the Ossie layer stays the source;
  - our emitter writes the dbt form beside it, outside the project's model paths;
  - the agent gets `metricflow_query`, a `semantic_describe` that lists valid group-by names, and a check after it edits models.
  - The builder would need to write one entity name per concept, single-column keys or a primary entity, a time dimension per dataset, and `non_additive_dimension` as a dbt extension.
  - Estimated 3 to 5 days with tests. Not started; it waits for the clean ADE result.

## 2026-12-09 — What a layer changes on dbt tasks, and what it does not
- Read in two development traces (quickbooks002, f1010-medium; learning tasks only): with a layer, the agent described the models and edited sooner. In one it removed more than the ticket asked; in the other it settled an ambiguous ticket without profiling the data. Without the layer, the same agent passed both.
- Measured on every trial (`notebooks/trace-patterns/ade_commitment.py`, traces and saved diffs only), evaluation tasks:
  - With a layer, the agent edits sooner: 3 to 4 commands before its first edit, against 6.
  - It changes less: 1 file against 2; 6 to 11 lines against 12.
  - But within a task, passing and failing trials do not differ in commands before the first edit (+0.2, interval −0.5 to +1.0), in commands overall, or in files changed.
- Read: the layer changes how the agent works, not whether it is right. What decides a pass on these tasks is how the agent reads an ambiguous ticket, which flips from run to run.
  - The documented layer restates the project's own files, which the agent reads anyway, so it adds no information to decide that reading.
  - On DABstep the layer held what the agent could not get otherwise: the fee computation.
  - The two-trace story ("commits too soon") did not hold in aggregate. We do not act on it.
- Not done, on purpose: no prompt rules such as "explore before editing", and no hints for particular tasks. Either would tighten the harness around this benchmark.
- Proposed, both general:
  - alpha A19, several attempts with one chosen by agreement and the layer's checks. Its first gate is pass@4 against pass@1 in the clean run.
  - conventions mined from the project's own models (how existing SQL treats pit stops, nulls, "active") as context-layer content. This is the dbt side of A18.

## 2026-12-09 — Why the ADE-bench intervals are wide: the agent against itself, and a clean protocol
- Measured (`notebooks/trace-patterns/ade_variance.py`, records only, no tests or verifier folders read):
  - Every ADE condition so far is indistinguishable from running the same agent again.
    - The difference between two single-attempt conditions should vary by 0.139 from flipping alone; we observe 0.116. No real task-by-condition difference is left.
    - The no-layer condition run twice an hour apart, with no change to any code it uses, gave 57% and 70%.
    - Run side by side, no layer and discover both gave 23 of 33.
  - Only 16 of the 33 evaluation tasks can move a difference.
    - 11 always pass and 6 always fail, in every condition.
    - 6 of the 16 flip within the no-layer condition itself.
  - Every failed trial ended with the agent finishing and saying it was done. None hit a cap; none ended on an API error. The failures are silent: the agent cannot tell its result is wrong.
  - At this noise, 33 tasks with one attempt detect only differences of 18 points or more, 80% of the time. With four attempts: 9 points; with 48 tasks and four attempts: 7.5.
- Found, a fault in our protocol: each condition was run at its own time, from its own frozen copy. Our check `changed(a, b)` compares settings only, not the harness version or the time of run, so it did not catch this. Since outcomes swing this much between runs, comparing across times added noise. All ADE differences reported before today are read as no measurable gain.
- Decided: the clean protocol, `runs/ade-v2`.
  - Every arm comes from one frozen copy (copy 9).
  - Within each attempt, the arms run at the same time.
  - The arms are no layer, documented (code plus project files) and org (Sol's one-time layer filtered to each container).
  - Two attempts on the 33 evaluation tasks now, within the gpt-6-luna cap.
- Decided (later the same day): the gpt-6-luna cap goes from $45 to $55 for four attempts on all 48 tasks, which brings the smallest detectable gain to about 7.5 points. The 15 learning tasks are clean for these three arms, since none of the three layers was built from them. No more money for OpenRouter: the $12 cap stays, so small models do not run on ADE-bench for now.
- Proposed: since failures are silent, the layer may matter more as a check than as a description. For example, the agent tests its new model against the layer's keys, grain and metrics before it says it is done. It would go into `ALPHA.md` before any code.

## 2026-12-09 — Sol through OpenAI, the per-task layer measured, the platforms checked, a hybrid layer proposed
- Decided: GPT-6.2 Sol is called through OpenAI directly. OpenRouter refused it for lack of credits after three projects.
  - The builder's model is a role, `MODEL_BUILD`, not a constant in code.
  - The org condition takes its layer name as an argument, `org_layer`.
  - One cap of $8 is counted across Sol's two names. Spent so far: $3.47 ($2.60 through OpenRouter, $0.87 through OpenAI).
- Measured, Sol's first three layers (airbnb, analytics_engineering, asana):
  - all pass Ossie's validator;
  - they score 0.68 on our checklist, against 0.63 for gpt-6-luna with the same tools;
  - notes for agents on the model: 67%; metrics: 2.7 a layer; joins: 14 a layer;
  - fields described: still only 15%.
- Measured later the same day, all six Sol layers ($6.61 in all; f1, intercom and quickbooks through OpenAI):
  - all six pass Ossie's validator;
  - they score 0.70 on our checklist, against 0.63 and 0.57 for the two best gpt-6-luna builds;
  - they cover the built estate: 61 datasets a layer, 4.2 metrics and 21 joins, notes for agents on 83% of models;
  - fields are still thin: 13% described, 7% of measures with an aggregation hint.
  - Of 263 parts the critic tried to refute in the last three projects, it refuted 1.
- Measured, the per-task layer (built in each task's container after setup) on 22 of the 33 evaluation tasks, two attempts: 65.9%, +1.9 points over no layer (interval −12.5 to +16.3). No clear gain. The other 11 tasks are being built again with a longer limit.
- Checked: the platforms slide against each vendor's own pages (`presentation/REFERENCES.md` rows 26–43).
  - 17 of 18 names confirmed.
  - dbt's agent is dbt Wizard, which calls the dbt MCP server; the slide said "MCP server".
  - Slide corrected, with preview stages marked.
- Proposed: alpha A18 in `ALPHA.md`, one layer that computes and explains (semantic and context layers linked) for long tasks over tables and documents. No benchmark chosen; most candidates are known at listing level only.
- Proposed: a modules section in `README.md`, giving each part's file, command and what the experiments showed about it.
- Open, for us to decide: the ledger counts Sol's $2.60 on OpenRouter against both Sol's cap and the $12 shared by the small models. With it the small models are at $11.29 of $12; without it, $8.69. Running small models on ADE-bench needs either reading or a raised cap.

## 2026-12-09 — A larger model builds the one-time layer for each project
- Measured: the builder with Ossie's validator and our compiler as tools, rebuilding the six projects with gpt-6-luna for $0.25. On the Ossie checklist it scores 0.63, against 0.56 for the previous build.
  - Fields described: 3% to 17%.
  - Measures with an aggregation hint: 0% to 17%.
  - Fields with notes: 2% to 15%.
  - Code now marks every time field.
- Measured, self-discovery then solve: two attempts on the 33 evaluation tasks. 62% against 58% with no layer, +1.8 points (interval −6.8 to +10.6), at about twice the tokens. No clear gain.
- Read: the blockers to construction are, in order:
  - coverage: the shipped database holds raw tables, while tasks work on dbt models. Fixed by building every model first.
  - meaning: gpt-6-luna adds little meaning; it describes 17% of fields, against 63% in our hand-made DABstep layer.
  - freshness and isolation: a task's setup changes the project.
- Decided: `openai/gpt-6.2-sol`, at $2 in and $10 out per million tokens from OpenRouter's live catalogue, builds one layer for each project. It has its own cap of $8.
  - It builds from the fully built dbt estates, with programs, the validator and the compiler.
  - At each task's setup the layer is filtered to what that task's container holds: datasets absent there are dropped, with every part that names them. That keeps it fresh, and it keeps out anything a ticket asks the agent to create.
  - gpt-6-luna solves the 33 evaluation tasks twice with it.

## 2026-12-09 — Self-discovery, then solve: a fifth condition on ADE-bench
- Decided: the cap for `gpt-6-luna` is raised from $40 to $45.
- Decided: a fifth condition, **self**, on the 33 evaluation tasks, two attempts.
  - The agent gets the layer code builds from its own container after setup: structure and the project's declarations, no model.
  - It discovers first, guided by its ticket, recording notes, keys, joins and metrics. Each passes the same checks as the builder's, on a copy of the container's database.
  - Then it solves.
  - The model and the limits are those of every other condition, so discovery is paid from the same budget.
- What it tests: whether discovery aimed at the ticket in hand does better than a layer built beforehand, the per-task condition.

## 2026-12-09 — Probing the ADE layers, an isolation fault, and a fair layer for each task
- Found, probes on the 15 learning tasks (`notebooks/trace-patterns/layer_probes.py`, no model):
  - **Coverage.** The prepared layers held 29 of the 54 tables and dbt models the agents touched; airbnb 0 of 5. They were built from the database as shipped, which holds raw tables, while the tasks work on dbt models built at setup.
  - **Visibility.** 0 of the agents' notes appeared in any first message; the outline showed descriptions only. f1's outline ran to 20,000–30,000 characters.
  - **Declarations out of reach.** Almost none of the projects' declared keys and joins sit on tables in the shipped database.
- Fixed:
  - The bridge's outline now shows each dataset's notes.
  - The Engineer's first message puts the datasets a ticket names first, whole, and every other one in one line. A test covers it.
- Done: all six dbt projects built on copies of their shipped databases, with every node passing. Coverage of what the learning tasks touched becomes 55 of 55.
- Found, an isolation fault. A task's setup can delete or break parts of the project to make the ticket, and the shipped project still holds them. A layer built from the shipped project can describe what a ticket asks the agent to create.
  - The earlier prepared layers name models absent from the shipped database: 14 in f1, 4 in quickbooks, 1 in airbnb. Their agents read those models' files.
  - Whether a setup deletes them cannot be told without the post-setup state.
  - Those layers showed no gain, so no result is inflated. But their isolation is not assured, and they are reported with this caveat.
- Decided: a layer is built for each task from that task's container after setup, which is what the agent will see. A builder agent copies the container's database and project and builds the layer with code, programs and agents. It never reads the ticket, the setup script, the tests or the solution. A second job uses the layer: the 33 evaluation tasks, two attempts.
- Decided: the type system for the deck and its figures.
  - DIN Alternate Bold for headers, kickers, section labels, table headers, card titles and big numbers.
  - Arial for subheaders, body text and chart labels.
  - Secondary text darkened from #5d6157 to #474b43, and subheaders set in charcoal.
  - This replaces Avenir Next, the house typeface of the talk-deck skill, for this deck only.

## 2026-12-09 — ADE-bench, final for the talk: no layer helped measurably
- Measured, mean pass over valid attempts, paired by task against no layer (57%, 115 trials):

  | Layer | Points against no layer |
  |---|---|
  | Found by code | +5.7, interval −3.6 to +15.3 |
  | Documented | +4.3, interval −4.9 to +13.9 |
  | Agent-built | +2.3, interval −6.6 to +12.0 |
  | Learned, on the 33 evaluation tasks | +3.3, interval −9.3 to +17.2 |

  Agent-built against documented: −2.1. Learned against agent-built: −3.0.
- Found:
  - The learner added only 17 parts across six projects, and none for analytics_engineering or quickbooks.
  - With one learning task in some projects, there was little to learn from.
- Read: on ADE the layer held structure and documentation the agent could read anyway. On DABstep it held a rule the questions needed. The open test is whether the richer layer from programmatic discovery changes ADE.
- Spent: `gpt-6-luna` $34.30 of $40; OpenRouter $8.68 of $12.

## 2026-12-09 — Programmatic discovery: agents that write programs, and what ADE shows so far
- Found in the build traces: the agents probed one query at a time.
  - 9 of 10 proposers ran out of their 50 tool calls.
  - They spent 221 calls reading files and 164 on single queries.
  - They added 13 notes and 3 metrics in all.
- Done: a Python sandbox for discovery agents (`discover/sandbox.py`), with a skill file on when to write a program, and a test.
  - Each program runs in a fresh Docker container with DuckDB.
  - The database and the dbt project are mounted read-only; there is no network.
  - `/work` is kept between runs.
  - A live probe showed the database readable, the project not writable, and the network blocked.
- Measured, the six projects built twice, one change apart (`notebooks/trace-patterns/build_compare.py`):

  | | SQL only | With the sandbox |
  |---|---|---|
  | Parts kept | 179 | 249 |
  | Joins | 7 | 23 |
  | Notes | 13 | 32 |
  | Metrics | 3 | 5 |
  | Parts that state meaning | 99 | 122 |
  | Agents out of tool calls | 9 of 16 | 9 of 16 |
  | Cost | $0.20 | $0.33 |

  The agents ran 1 to 10 programs per project. This layer has not been run on ADE-bench.
- Measured, ADE-bench so far, mean pass over valid attempts. 101 trials were lost when the laptop slept, because Harbor's 600-second limit counts wall time; they are left out.

  | Condition | Pass rate | Against no layer |
  |---|---|---|
  | No layer | 57%, about 2.4 attempts per task | |
  | Layer found by code | 63% | +5.7, interval −3.6 to +15.3 |
  | Documented layer | 71% on 24 tasks | +3.1, interval −9 to +16 |
  | Agent-built layer | 69% on 26 tasks | +4.2, interval −11 to +21 |

  No interval excludes zero. 8 of 48 tasks flip between attempts with no layer.
- Decided: attempts 2 and 3 of the documented and agent-built layers are dropped for time. The timed-out first attempts are run again under `caffeinate`, then the learner, then one pass of the learned layer on the 33 evaluation tasks.

## 2026-12-09 — The agent-built layer (alpha A17): built, versioned, and learning from traces
- Done: `harness/discover/builder.py`, five skill files, and prompts for the proposer and the critic. The build runs in stages:
  - code: the structure, then the project's declared meaning;
  - code lists the hard cases it could not decide;
  - one proposer for each slice of 25 datasets, adding descriptions, notes, keys (composite too), joins and metrics;
  - a critic that refutes only with a query;
  - code re-checks the parts and assembles one Ossie file for each project.

  It is built once per project, from the database and the dbt project as shipped, never from a task. 6 tests cover it with no model.
- Done: `bh ade-build` built six layers for $0.20 in all:
  - 179 parts were kept and 3 refuted;
  - every layer loads as Ossie;
  - each project keeps `documented.yaml`, `semantic_model.yaml` and `build.json` in `brains/ade/<project>/`. `build.json` records each part's author, evidence and verdict.
- Fixed, from the analysis of the joins:
  - camelCase identifiers (`raceId`) are keys;
  - a key name repeated through dbt's layers belongs to the staging table;
  - datasets carry their table's own name;
  - the bridge takes `schema.table` names;
  - the documented layer says how dbt SQL names each table: `source()` or `ref()`. An agent had hard-coded a source's table name.
- Corrected: the analysis read 13 of 37 describe results as cut by the bridge. They were cut by our trace, which keeps 8,000 characters. The model received them whole.
- Found, an open edge case: the proposer read a link table as keyed by its pair of columns. The critic answered that each column is unique on its own in this extract. Whether a key is designed or only holds on this sample cannot be settled by a check.
- Done: `bh layers` and a test. Every layer version that a run records must match a layer file we keep. On 2026-12-09, 24 versions used by 6,059 runs all resolve.
- Done: the upgrade stage on ADE (`learn/ade.py`, `bh ade-learn`). The split is in `tasks/ade-splits.json`, drawn before any agent-built result: 15 learning and 33 evaluation tasks, with a task's variants kept together.
  - The improver reads each learning task's ticket, commands, changes, last message and verdict, never its tests or Harbor's `verifier/`.
  - It adds parts through the builder's checks, and a critic reviews them.
- Running: ADE-bench under four conditions, three attempts each: no layer, the layer from code alone, the documented layer and the agent-built layer. Then the learned layer on the 33 evaluation tasks.

## 2026-12-09 — ADE-bench: a layer from code alone does not help; build the layer with agents
- Measured: ADE-bench, 48 tasks, one attempt. No layer passed 26; the layer discovered by code at setup passed 30. The difference is +8.3 points, interval −4.2 to +20.8: not significant. Two more attempts per task and condition are running (rule 3).
- Found, the mechanics work:
  - The agent called `semantic_describe` in 36 of 48 runs, and every call succeeded.
  - The outline costs input tokens: the median rose from 77k to 127k a task.
  - Two of our bugs stopped four setups and were fixed with tests: a join test between text and integer columns, and a layer file too large for one command line.
- Found, the cause: the layer holds structure and no meaning. It has 0 descriptions, 0 metrics and 0 notes, against 54 described fields, 8 metrics and 8 notes in our DABstep layer.
  - The 13 tasks that fail in both conditions end with dbt building cleanly and the agent reporting success. Their outputs are wrong on meaning: cumulative standings, one row per inventory item, a row for every day, metric definitions.
  - The dbt projects declare meaning that discovery ignored: for example, 148 of 148 columns described in intercom, and 101 of 112 in asana.
- Decided: build the agent stages of the loop in `DESIGN.md` section 21 now, as alpha A17, and test them on ADE-bench before the talk:
  - proposer agents with skill files;
  - a critic agent;
  - code checks;
  - Ossie assembly, once per project from the estate as shipped.
- Decided: the cap for `gpt-6-luna` is raised from $35 to $40.

## 2026-12-09 — Small models on the frozen test set, final
- Measured, 120 questions each, one attempt:
  - Qwen 4 35B: 52 right without the layer and 92 with layer v3. Where the benchmark's verdict is known, 48 and 85: +0.31, interval +0.21 to +0.41.
  - Inkling Mini: 54 and 99. Where known, 53 and 93: +0.33, interval +0.24 to +0.43.
  - gpt-6-luna on the same questions: 59 without the layer and 99 of 119 with v2.

  With the layer, the small models come within 7 points of gpt-6-luna. This supersedes the interim figures below.
- Found, from test traces as totals:
  - Without the layer, Inkling Mini was stopped by a limit in 44 of 120 runs and misread the fee wildcard in 55. With it, 3 and 8.
  - Of the 49 questions it gained, the run without the layer had been stopped by a limit in 38 and hit an SQL error in 35. With the layer, 36 used a fee dataset.
  - Qwen, with the layer, still misread the wildcard in 22 runs.

## 2026-12-09 — The learning experiment, final
- Measured, the protocol in `EVAL.md` section 5.1. The setup:
  - 323 evaluation questions the improver never read.
  - One harness version (`6218b2a0`) for all 2,907 answers.
  - Every run a rate limit ended was run again.
- Results against the mean of the three runs of the starting layer, by known official verdicts:
  - round 1: +5.2 points, interval +2.4 to +8.0;
  - round 2: +7.9, interval +5.6 to +10.4;
  - round 3, three runs: +6.5, interval +4.1 to +9.0;
  - our hand-made version 3: +5.5, interval +2.7 to +8.3.
- With our judge where the verdict is unknown: +11.2, +13.7, +12.2 and +11.2.
- Noise: the three start runs differ by 0.9 to 2.2 points, and about 33 questions change verdict between any two of them.
- Read: learning from 90 answered questions, without seeing an expected answer, reached what we reached by hand from development traces. Round 3 added nothing over round 2.
- Checked: the three round-3 runs share no run, and their answers differ on 29 to 33 questions. Their equal totals (259 of 323) are a coincidence of verdicts that net out.
- Found: the gain is larger on question types absent from learning: round 2, +13.8 against +5.1, by known verdicts. Much of it is one rule the improver found by itself: a payment's fee is the sum over every fee rule that matches it.
- Caveat: one model, and DABstep's hard questions are 96% fee questions (363 of 378). The loop learned the fee schedule's logic; whether it learns other kinds of logic is untested.

## 2026-12-09 — With the layer, small models reach gpt-6-luna; what the traces show (interim)
- Measured, interim, DABstep's frozen test set, by our judge, on the questions both conditions answered:
  - Qwen 4 35B: 42% right without the layer and 80% with layer v3, on 55 questions. Where the benchmark's verdict is known: +35 points, interval +22 to +48.
  - Inkling Mini: 41% and 83%, on 66 questions. Where the benchmark's verdict is known: +38 points, interval +24 to +52.
  - gpt-6-luna on the same 120: 49% without the layer and 83% with layer v2.
  - The runs without the layer are not finished.
- Found, from test traces read by script as totals only (rule 22), Inkling Mini without and with the layer:
  - SQL queries a question: 19.0 against 6.6.
  - Runs stopped by a limit: 39% against 3%.
  - Runs that read NULL as the fee wildcard and missed the empty list: 44% against 7%.
  - Tokens read a question: 251k against 103k.

  Qwen shows the same pattern, but it still misread the wildcard in 18% of its runs with the layer. Of the 33 questions Inkling Mini gained, its run without the layer had been stopped by a limit in 27 and hit an SQL error in 25; with the layer, 26 used a fee dataset. The script is `notebooks/trace-patterns/small_models_layer.py`.
- Proposed, not decided, from development traces only: the outline carries each dataset's short instructions, the wildcard rule among them. On development, Qwen skipped `semantic_describe` in 7 of 36 runs and misread the wildcard in 8. Today the rule can be reached only through that tool.
- Corrected: on 28 questions the learning gain looked limited to question templates seen in learning. On the larger set it is not. Round 2 gains +6.9 points on seen templates and +13.9 on unseen ones, by known verdicts; the same holds for round 1. The script is `notebooks/trace-patterns/learning_templates.py`; it now leaves out runs ended by an error.
- Found: the learning evaluation and ADE-bench together reached gpt-6-luna's limit of 2 million tokens a minute. Runs that ended in an error are left out of each comparison and run again; final numbers come after the reruns.

## 2026-12-08 — The small models beyond development, and ADE-bench with a discovered layer
- Decided: the cap for the OpenRouter models together is raised from $5 to $12. It pays for Qwen 4 35B and Inkling Mini on DABstep's frozen test set of 120, with and without layer v3, and for the better of the two on ADE-bench, with and without a layer.
- Decided: on ADE-bench the layer is discovered at each trial's setup, with no model, from the project's DuckDB file in the task's own container. It holds tables, row counts, keys, joins and rows without a match, written as an Ossie model to `/app/layer/`, and the bridge's tools are given with it. Nothing is taken from a task's solution or tests. This tests a layer built from nothing under Harbor's own setup.
- Done, harness fixes found on the runs:
  - The kit retries an error when any class it derives from is a transport error. A test covers the renamed `OpenAIConnectionError`.
  - A Harbor run that ends in an error still writes its record, with its cost and the error.
  - `bh harbor-collect` writes its file aside and moves it into place, so that two calls at once cannot both append.
  - Traces keep 8,000 characters of a text, up from 2,000.
- Done: the learning evaluation runs from a frozen copy of the code (harness `6218b2a0`), so that every round and every rerun keeps one harness version while the fixes above go in.

## 2026-12-08 — What the traces show about how the layer is used
- Done: two read-only passes over traces. The first covers the 36 development questions in every condition and model, about 395 runs. The second covers the 33 build-task trials. Both use development runs only; the first script refuses any folder named for test, held-out, learning or Harbor runs. The scripts are in `notebooks/trace-patterns/`.
- Caveat: the build-task pass also read Harbor's `verifier/checks.json` for our own build tasks, to say which columns were wrong. Under rule 22 (*proposed*), nothing taken from those checks may change a layer or a prompt. The proposals below rest on the agent's own steps in the traces.
- Found, development questions, `gpt-6-luna`, re-judged verdicts:
  - Without the layer: 13 of 36 right, 9.4 SQL queries a question, 33% of them exploring the schema.
  - With layer v2 read: 31 of 36 right, 4.5 queries a question, 16% exploring, and no SQL errors.
  - Without the layer, the first aggregate came after 1.46 queries on average; with v2, after 0.66.
  - Queries that derive dates from `day_of_year` went from 17–33 a condition to 0, because `payment_context` carries the month.
- Found, the commonest error with layers v0 and v1: 32 of their 50 SQL errors name `is_intracountry` as a column. It is a field computed in the layer, and the outline does not show that the raw tables lack it.
- Found, the wildcard rule. On the two questions that ask for fee IDs, all 12 runs that skipped `semantic_describe` read NULL as "matches anything", missed the empty lists, and were wrong. 10 of the 11 runs that called it were right. Without the layer, 13 of 36 `gpt-6-luna` runs show this wrong reading; Qwen shows it in 15 runs and Inkling Mini in 18. With the layer, Inkling Mini and `gpt-6-luna` show it in no run and Qwen in 8.
- Found, the 40-row cap on the sql tool: 45 of 161 queries under read v2 page through a list again. All 45 are in four list questions.
- Found, the small models on layer v3, by our judge:
  - Qwen 4 35B: 13 right without the layer, 26 with it.
  - Inkling Mini: 11 without, 30 with. Without the layer it was stopped by a limit in 17 runs; with it, in 1.
  - Nemotron, partial: 4 of 16 without the layer.
- Found, build tasks: without the layer, the agent matched payments to fee rules as the layer does but charged one rule per payment, not the sum over every rule that applies. With the layer, all 8 hard-task scripts loaded the layer's views and queried the fee datasets. No command failed, and tool calls fell from 50 to 27 (read) and 33 (compiled). The compile tools were called 0 times in 11 trials.
- Found, our own gaps:
  - The layer's `views.sql` is 7,556 characters, but the shell shows 6,000, so 26 of 29 reads were cut.
  - Traces keep 2,000 characters of a command.
  - The final `pipeline.py` is not saved.
  - The kit does not retry `OpenAIConnectionError`, langchain_openai's own name for a dropped connection. That lost one data-eng-bench trial.
- Proposed, not decided: changes to the bridge. Each would be measured on questions it did not see:
  - The outline states the wildcard rule, and marks fields computed in the layer as not present in the raw tables.
  - A way to return a whole list.
  - `views.sql` written with each view built on the views before it, about 3,000 characters.
  - The final scripts kept with the trace.
- Proposed, not decided: the kit retries an error when any class it derives from is a transport error. This waits until the learning evaluation ends, so that every round of it runs on one harness version.

## 2026-12-08 — Three benchmarks, and a loop that learns from each batch
- Our direction: two more benchmarks beside DABstep: a dbt benchmark and data-eng-bench, with the harness and the sandbox, in Docker. Show the worth of semantic discovery and the layer on all three. And show learning: over batches of tasks, the system learns from its mistakes, and performance on the next batch improves.
- Decided: the cap for `gpt-6-luna` is raised from $12 to $35, within the $10 to $25 more that we set aside for this.
- Decided: ADE-bench (dbt Labs, 48 tasks, through Harbor) is scale 2. Spider 2.0-DBT failed to download through Harbor (its own git checkout step).
- Done: ADE-bench downloaded into `external/harbor/ade-bench`. Harbor's oracle scores 1.0 on its first task here, with the data download inside the build.
- Done: data-eng-bench's repository checked out without Git LFS, the database we had downloaded put in place (its hash matches the one the repository pins), and its base image built locally from the public Dockerfile. Each task asks for 2 CPUs and 8 GB, so tasks run one at a time on this laptop.
- Decided, replacing the design below: learning happens on the first few batches only, and is judged on one fixed set it never reads. Otherwise there is nothing left to benchmark on, and a rise could come from easier batches. Plan `runs/learn-dabstep-1/plan.json`, drawn once with seed 20261209 from the 413 questions no tuning touched: 3 learning batches of 30, and 323 questions to evaluate on. Every layer version is scored on those 323: the starting layer (version 0) twice, which gives the run-to-run spread; the layer after each of the 3 rounds; and our hand-improved version 3 as a reference. Learning is shown only if a later round beats the starting layer by more than the spread between its two runs.
- Done: the improver (`harness/learn/`), on the kit floor, with `gpt-6-luna`. Its tools read a batch (which questions were wrong, the answers given, the queries run, never an expected answer), query the data, read the layer, and add a note, a dataset defined by a query, or a metric. An edit is admitted only if the layer still loads as Ossie and passes every check it passed before. At most five edits a round. 4 tests.
- Superseded: the learning experiment, which tests alpha A14. The benchmark's questions are shuffled with a seed into batches. The loop runs batch b with the current layer and records its score; then an improver agent reads that batch's traces and which questions failed (never an expected answer) and proposes small edits to the layer; every edit must pass Ossie's validation and every check against the data before it is admitted. The score that counts for a batch is the one before the loop learned from it. The comparison is a frozen layer on the same batches in the same harness. The loop fails if its curve does not rise above the frozen one beyond the run-to-run spread.
- Proposed, not decided: for this experiment, a batch's traces may be read by the improver once the batch has been scored. That narrows rule 22 for this experiment only, and every batch's score is taken before it is read.
- Measured, the 25 development questions where Qwen 4 35B finished both conditions: 10 right without the layer and 19 with it (+0.24, interval +0.04 to +0.44), by our judge.

## 2026-12-08 — Harder build tasks, with the layer in the sandbox
- Our direction: medium and harder tasks, or the tasks stay simple and straightforward; record the outcomes.
- Done: four hard build tasks that need the fee rule: monthly fees per merchant with their share of volume; a two-step card-scheme steering report; a fee dashboard drawn as a stacked bar chart from its own table; and a coverage report of the fee rules. Their references use the fee datasets of the layer. Harbor's oracle passes all four.
- Done: the bridge writes the layer into the sandbox when it is given: the model, and the SQL of its query-defined datasets, which the bridge's tools run before each query and a script can run too.
- Measured, `gpt-6-luna`, one attempt, layer version 3: built right 1 of 4 with no layer, 4 of 4 with the layer read, 4 of 4 with the compiler offered. Without the layer the fees were wrong in every row of three tasks. With the layer the work took 6.5 model calls against 13.2 and cost a third as much.
- Found: the agent used the layer's fee datasets in its scripts and never took SQL from the compiler, which makes 43 runs in a row with no call to the compile tools.
- Found, data quality: 882 of the 1,000 fee rules apply to no payment.
- Caveat: the tasks and their checks are ours and share the layer's fee definition. They show the agent reaching and using the organization's definition, not that the definition is right.
- Spent: $10.56 of the $12 for `gpt-6-luna`.

## 2026-12-08 — The semantic bridge, compared with boringdata's
- Decided: what we called the activation layer is now the semantic bridge, in code (`harness/bridge/`) and in the records. The key in a setting keeps its first name, so that settings stay comparable with earlier records.
- Read: boringdata's Boring Semantic Layer, its README and two posts by its author. It gives a model four tools (list models, get a model, get a time range, query) and no raw SQL. No accuracy numbers are given. The comparison is in `DESIGN.md` section 20.4.
- Proposed, not decided: borrow a tool for a field's values and a dataset's time range. Traces show queries spent on `SELECT DISTINCT` for exactly that.

## 2026-12-08 — Version 2 on the whole benchmark, and version 3 to follow the Ossie specification
- Measured, layer version 2 on all 445 questions, `gpt-6-luna`, one attempt, by the benchmark's verdict where known and our judge for the rest: 63.8% to 80.4% right, against 58.7% to 69.0% with version 0 and 42.0% to 43.1% with no layer. Version 2 minus version 0 is +0.05 (interval +0.03 to +0.08) counting only known verdicts, and +0.12 (+0.08 to +0.15) with the rest. A question took 4.4 model calls and $0.0042, against 5.6 and $0.0062.
- Measured, on the 293 questions that played no part in any tuning: version 2 64.2% to 81.6%, version 0 58.0% to 68.9%. On the frozen test set of 120 the gain is smaller and its interval touches zero.
- Found: with version 2, 83 answers have no known verdict, against 64. The range widens because the agent now gives exact amounts that no public submission gave.
- Found: two runs were lost to the provider's rate limit and are counted as wrong. The kit now waits and retries on a rate limit.
- Checked against the Ossie specification and its own validator (`validation/validate.py`, at our pinned commit). Every version passes. The validator's portability report flagged version 2: 3 non-portable extensions, 19% of the document. The specification says core meaning must not depend on an extension, that a producer should use core constructs where it can, and that a dataset may not use another dataset as its source.
- Done: version 3 (`brains/dabstep/semantic_model.yaml`). Each fee dataset carries its SQL in `source`, as a self-contained query over the tables, which the specification allows. No extension is left. Integer time grains carry `is_time`, and a list-valued field is typed `Opaque`. It computes exactly what version 2 does: the same rows, totals and hash in both fee datasets. The validator reports no non-portable extension. 115 checks pass.
- The bridge still names each such dataset as a temporary view, so that raw SQL can use it. That is the harness's convenience, not part of the layer's meaning.

## 2026-12-08 — Layer version 2: the fee rule as tested code in the layer
- Our direction: fix things and make the setup fit, so that an improvement can be seen.
- Done: the layer can now define its own datasets as SQL. A dataset names a view, and the view's SQL sits in an Ossie non-portable extension (vendor `brainharness`, dialect DuckDB). The brain only writes the statements; the harness creates them as temporary views on its own read-only connection, and only when the layer is given. Nothing in the database changes, and the agent with no layer never sees them.
- Done: version 2 of the layer (`semantic:0d7d9bb96c3a`). Three datasets carry the fee rule: `payment_context` (each payment with its merchant's account data and its month's volume and fraud rate), `fee_candidates` (each payment with every rule that fits it on all conditions but card scheme and ACI, for what-if questions), and `payment_fees` (the rules that apply to each payment as it happened), with a metric `total_fees`. The note on fees now points to them. 115 checks pass. Versions 0 and 1 are kept in `brains/dabstep/versions/`.
- How the rule was settled, on development questions only: a payment's fee is the sum over every rule that applies to it, not their average. Under that reading the views reproduce the development answer for 10 of 12 questions that compute fees, with exact amounts where the answer has one. For moving fraudulent payments to another ACI, "another" means any ACI other than the payment's own: that gives the right ACI on all three development questions, but the amount on the official one is 77.68 against 13.57 expected. Not settled.
- Done: a new measure of use. A raw query that runs and reads a dataset the layer defines is counted as use of the layer's code. `bh results` now shows how many runs read the layer first, compiled queries, raw SQL, and raw SQL on the layer's own datasets.
- Measured, the 36 development questions, `gpt-6-luna`, by the benchmark's verdict where known: no layer 12, version 0 21, version 1 25, version 2 28 (27 of 33 hard). With version 2 a question took 4.6 model calls against 6.1, and cost a third less. Offered the compiler, version 2 got 26, and the agent used it 8 times. These gains are partly in-sample: the readings were chosen against development answers.
- Decided: the cap for `gpt-6-luna` is raised from $9 to $12, under our earlier go-ahead to spend what a sound evaluation needs, to measure the fixes on the questions the tuning never touched.
- Open: the Harbor runner does not install the views yet, because each query there runs in a new process.

## 2026-12-08 — Headroom: where the layer still loses, and layer version 1
- Our question: a public agent on Haiku 4.5 has 75% on the same questions and ours with the layer has 59% to 69%, so something in our setup holds the agent back. Find it in traces, improve the harness and the bridge to the layer, and measure how well the layer is used. Then run Qwen, Inkling Mini and Nemotron on the development questions.
- Found, by question family on the whole benchmark (totals only): with the layer, 184 of 445 answers are wrong or of unknown verdict. Most fall in a few families that compute fees over payments: steering fraudulent payments to another ACI, total fees for a day, a month or a year, and steering traffic to a card scheme. Families that only list applicable fee ids are all right.
- Found, in development traces: version 0 of the layer told the agent to match fees against payments for every fee question. For a fee "in general" (a value and some conditions, no payment) the expected answers come from averaging over the rules that fit, where a rule with no value for a condition fits it. The agent with no layer did this and was right; with version 0 it matched payments and was wrong.
- How we found the reading: on development questions only, we tried readings of the fee rule against the development answers. That makes the development gain below partly in-sample.
- Done: version 1 of the layer (`semantic:c25bce209303`). One change, to the note on the fees dataset. Version 0 is kept in `brains/dabstep/versions/`. 61 checks pass.
- Measured, the 36 development questions, `gpt-6-luna`, one attempt, by the benchmark's verdict where known: version 0 21, version 1 25. Four questions went from wrong to right and none the other way. `changed` lists one difference: the brain. Same cost.
- Spent: $8.35 of the $9 for `gpt-6-luna`.
- Proposed, not decided: next, take the fee rule out of prose and into tested code that the agent calls, because prose is what loses the hard families. Measure use of the layer in every results table. Confirm version 1 on the frozen test set, which needs the cap raised. Then the small models on development, which needs OpenRouter credit.

## 2026-12-08 — The whole benchmark, so that our numbers can be set beside outside ones
- Decided: the result has to be reproducible and the task set has to be the benchmark's own, or it cannot be matched with numbers from outside. We spend the extra money this takes.
- Decided: so the remaining 293 questions are run now, with and without the layer. With development and the test set that is every question of the benchmark except 5 whose inferred answer is disputed. The cap for `gpt-6-luna` is raised from $5 to $9 for this.
- What we give up: after this run no question is left that has never been run. A later version of the layer is judged on the same questions, as totals, and nothing that changes the layer reads their traces. Development traces stay open for analysis.
- Decided, the order of work: first this evaluation, sound and matched with outside numbers, with the use of the layer read from traces. Then a bigger public benchmark, and on it a multi-agent discovery system that creates the semantic layer and updates it from traces, as an end-to-end closed loop that is itself evaluated. Only then our own architectures and questions: semantic discovery, the ontology, the neuro-symbolic bridge.
- Found, outside numbers: the benchmark publishes every scored submission. On all 450 questions its own baseline with GPT-5.4 has 32% (82% easy, 22% hard). Public agents that name Luna have 26% to 59%; one, `Hermes_luna`, has 54% (85% easy, 48% hard). Totals computed by us from the public score files.
- Found, our judge is a little lenient: on 3,073 public answers that the benchmark scored, our judge never fails an answer the benchmark passed, and passes about 5% that the benchmark failed. Our counts are therefore a few questions too high in both conditions.
- Done: each of our answers is judged by the benchmark's own verdict wherever the same answer appears in a public scored submission. 2,331 submissions, about a million scored answers, are folded into one table. `bh official` sets the two verdicts side by side.
- Measured, the whole benchmark, 445 of 450 questions, `gpt-6-luna`, one attempt: without the layer 42.0% to 43.1% right; with the layer 58.7% to 69.0%. The low figure counts only answers the benchmark has scored right. The high one adds answers nobody has submitted before that our judge passes: 5 without the layer and 46 with it. The gain is +0.17 to +0.26 and is all on hard questions. No run failed.
- Measured, the frozen test set by the same verdicts: 54 and 87 of 120. Our lenient judge had said 59 and 95.
- Measured, outside agents on the same 445 questions, by the benchmark's score: its GPT-5.4 baseline 32%, a public Luna agent 54%, a public agent on Haiku 4.5 75%.
- Measured, a second model on the 36 development questions: `qwen/qwen4-35b-a3b` got 15 without the layer and 23 with it by our judge.
- Found: three more faults in our own harness. OpenRouter's client counts its timeout in milliseconds, so our 40 seconds was 40 ms and every call timed out in silence. A dropped connection ended a run; the kit now tries the call again, and a run that ended in an error is run again. And the money cap was checked by each process alone: two Qwen processes together metered $1.01 against a cap of $0.80. OpenRouter charged $0.55, and the key has $0.30 left. The cap is now read from the shared ledger before every task.
- Spent: $8.11 of the $9 for `gpt-6-luna`.
- Proposed, not decided: submit our answers to the benchmark's leaderboard for an official score. It publishes them under our account.

## 2026-12-08 — A frozen test set on DABstep, run with and without the layer
- Decided: the brain, our original build, comes later. Now we understand and evaluate the semantic layer on actual analytics questions, beyond the development ones: with the layer and without it, and with the layer on the benchmark's own test questions.
- Decided: the money cap may be raised when a good set of runs needs it. No new figure was set, so the $5 cap for `gpt-6-luna` still holds.
- Done, before any run: a test set of 120 questions drawn from the 413 held-out ones, 20 easy and 100 hard, with seed 20261208. The ids are in `tasks/dabstep-splits.json` and the draw cannot be made again. 293 questions stay held out and have never been run.
- Frozen for this run: the semantic model `semantic:51db4d1797c6`, which was written before any question was read and has not changed; the agent, its prompt and its tools as in the second development pass; `gpt-6-luna`; one attempt for each question.
- Why a test set and not all 413: the layer will be upgraded later from development traces, and that upgrade needs questions nobody has run to be judged on. And both conditions on all 413 would cost about $6, which is over the cap.
- Rule for what follows: nothing that changes the layer reads a trace of a test question. Test runs are read as totals.
- Measured, on the 120 test questions, `gpt-6-luna`, one attempt: 59 right with no layer, 95 with the layer read. The paired difference is +0.30, interval +0.20 to +0.40. Hard questions: 42 and 77 of 100. Easy: 17 and 18 of 20. A right answer costs $0.0153 without the layer and $0.0078 with it. No run failed or was stopped.
- Found: the settings on development and on test differ in nothing, by `changed`.
- Found: the records of this run carry three harness versions for one code. The version was worked out when each record was written, and files were edited while the run went on. It is now worked out once, when the code is loaded.
- Spent: $3.89 of the $5 for `gpt-6-luna`.
- Found: the OpenRouter key is still empty in this project's `.env` and in the one it was copied from. Qwen, Nemotron and Inkling Mini have not run.
- Proposed, not decided: the small model of each family, from OpenRouter's public list read today: `qwen/qwen4-35b-a3b`, `nvidia/nemotron-3-nano-30b-a3b` and `thinkingmachines/inkling-2-mini`. Each lists tool calling and costs $0.06 a million tokens in. Their prices are in `models.py`, so they can run as soon as the key is set.

## 2026-12-08 — The story we show, analytics engineering with charts, and the larger estate with a closed loop
- Decided: we check the quality of what is built and of the data, and not only whether an answer is right.
- Decided: analytics engineering, for us, includes visualizations, and one script that holds every step of a multi-step job and compiles each one.
- Decided: the target at scale 1 is the fundamentals of what DABstep tests, alongside MotherDuck's published work on it. Their reported result is the mark to reach.
- Decided: next we take a bigger environment, with many more tables. There a closed-loop multi-agent system builds the semantic layer and upgrades it. It follows the Apache Ossie standard. It uses skills, it critiques and improves, it has to understand the tables, and it works in a structured, algorithmic way and not by brute force.
- Decided: we tabulate the threads we show: each idea, what we measure, and which models we use. From them the idea of the brain harness is built up. The showcase need not cover everything about the brain. It covers our setup, what a semantic layer can do, the models, and how well they do.
- Done: `STORY.md`, the story on one page, with the table of threads.
- Done: two more build tasks, seven in all. One script that builds a monthly table and then a line chart from it, as a Vega-Lite specification whose mark, fields and data are all checked. And a data-quality report: a fixed list of checks with the rows that fail each. Harbor's oracle passes all seven.
- Measured, on the seven tasks, `gpt-6-luna`, one attempt: 7 of 7 built right in each of the three conditions. Shell commands a task: 6.0 with no layer, 3.9 and 3.6 with it. Workbench numbers.
- Corrected: the compiler was called 4 times in the first pass of 36 question runs, and never in the 43 runs since (36 questions and 7 build tasks). An earlier note of ours said 41 runs with no call and left the first pass out.
- Spent so far: $2.24 of the $5 for `gpt-6-luna`.
- Done: the larger estate. Only the database file of data-eng-bench was downloaded, and counted: 579 source tables with 8,347 columns, 2,914 models built on them, 164 declared keys.
- Found: on those 579 tables plain profiling calls 3,141 columns a key and would test 516,111 pairs for a join. Fourteen bookkeeping column names and one rule about who owns a name bring that to 264 tests, of which 83 hold fully and 104 in part. Measured with a scratch script, not with tested code.
- Proposed, not decided: the loop in `DESIGN.md` section 21, and alpha A16. Code decides what code can decide. An agent exists only where judgement is needed. A second agent critiques. Every part is checked and written as Ossie. Each stage's method is one skill file.
- Proposed, not decided: the test that can fail. With the 164 declared keys hidden from the builder, three settings at the same model cost: code only, one agent after the code, and the loop with roles. The loop has to beat one agent, or it is not kept.
- Proposed, not decided: run the loop first at scale 1, where a run costs cents, to upgrade the DABstep layer from development traces.
- Noted: on today's traces a multi-agent setup showed no use at scale 1. The decision to use one is for the larger estate, and the test above is how we find out whether it earns its place.

## 2026-12-08 — A second use at scale 1: building in a sandbox, and what the harness has to measure
- Decided: the work to study is harness engineering. The agent has to use its tools and the layer rightly, and we have to be able to see whether it does.
- Decided: beyond asking and answering, we test multi-step work with the layer's help: building a workflow, a pipeline or a data product. For each run we record the cost, the steps, the tool calls, how often the agent looks at the layer, and whether the result is right.
- Decided: the work happens in a sandbox where shell commands can run. A task can be stated as one script that holds every step: fetch, query, and show the analysis. Later forms: a Dash application, or a Python script that does an analysis.
- Done: five build tasks of our own on the DABstep data, written as Harbor tasks (`workbench/README.md`). Each asks for one script that builds one or two tables. A hidden check runs the script from a clean state and compares each output with a table computed from the data. Harbor's oracle passes all five.
- Done: the Engineer agent on the kit floor, with one tool, `bash`, inside Harbor's container. The same three conditions as for questions. A new tool for the compiled condition, `semantic_compile`, hands back the SQL for named metrics and dimensions so that it can go into a script.
- Done: `bh build-tasks`, `bh harbor-collect`, and a results table for build runs: model calls, shell commands, failed commands, runs of the script, whether the manual was read, looks at the layer, SQL taken from the compiler, tokens, seconds, dollars. 70 tests.
- Measured, on the five tasks, `gpt-6-luna`, one attempt: 5 of 5 built right with no layer, with the layer read, and with the layer read and compiled. Shell commands a task: 6.0, 3.6 and 3.6. Cost a task: $0.0041, $0.0031 and $0.0033. The manual was read in every run. These are workbench numbers.
- Found: the tasks are at their ceiling for this model, so they cannot show the layer changing whether the work is right.
- Found: the compiler was never used. With the 36 question runs, that is 41 runs with a compile tool on offer and no call. Whether it is used cannot be left to the model.
- Spent so far: $2.22 of the $5 for `gpt-6-luna`.
- Found: no VM is needed at this scale. Harbor's containers on this laptop are the sandbox.
- Found, in our own tasks: "one row per merchant" did not say which merchants. 30 exist and 5 have payments. A first run failed two tasks for that reason alone. The statements now say that a row is written only where there are payments. That first run was stopped and is kept as `runs/dabstep-build-v0`.
- Found, in our own harness: a trace kept only the start of a long text, so exit codes and the ends of error messages were lost. A trace now keeps the start and the end.
- Proposed, not decided: these five tasks stay in the workbench as a test of the machinery. Evidence for the layer on build work comes from tasks and checks made by others: ADE-bench or Spider 2.0-DBT, which Harbor ships.
- Proposed, not decided: a harder build task about fees, with a reference that is accepted only if it reproduces the official answers to the development questions about fees.
- Proposed, not decided: a Dash application as a task, checked without a browser by calling its callbacks.
- Proposed, not decided: the next change to the harness is one where it, not the model, decides that the compiler is used: a line in the prompt first, then a guard. Testing it needs questions the compiler can answer, and the development split has 3 easy ones.

## 2026-12-08 — Scale 1 runs: the activation layer, a first model, and four faults in our own harness
- Decided: the keys come from the `.env` of our systems-discovery project. They were merged into this project's `.env`, which git ignores. No value was printed or logged.
- Decided: a cap of $5 for `gpt-6-luna` on evaluation, and $5 for testing OpenRouter models (Qwen, Inkling, Nemotron). This is now rule 20 in `AGENTS.md`, and the code enforces it from the records under `runs/`.
- Found: the OpenRouter key in that file is empty. Only the OpenAI key came across. `gpt-6-luna` answers. The OpenRouter models wait on a key.
- Done, the activation layer: `brain/compile.py` turns metric, dimension and filter names into SQL and holds no connection; `harness/activate/` holds the tools `semantic_describe` and `semantic_query` and records which parts of the layer each run touched. The compiler joins only towards the "one" side and refuses the rest. The whole semantic model now checks: 61 of 61.
- Done, tasks and judge: DABstep's questions as tasks, with the benchmark's own scorer kept unchanged. 36 development questions; 413 held out and not run; 5 left out because their inferred answer is known to be wrong.
- Done, the agent: an Inquire agent on the kit floor, in three conditions that differ in `brain_use` only. It runs on the plain loop or on Deep Agents, which differ in the graph only.
- Done, Harbor: version 0.28.0 installed as a tool, not a dependency. Its DABstep dataset is in `external/harbor/`. Our agent runs under it as an external agent.
- Done, money and records: a cap for each question and for each model; `bh inquire`, `bh results`, `bh rejudge`; the first experiment notebook. 65 tests.
- Measured, on the 36 development questions, `gpt-6-luna`, one attempt: no layer 13, layer read 26, layer read and compiled 26, layer read on Deep Agents 26. Read minus none is +0.36, interval +0.17 to +0.56. These are development measurements, not a result (`EVAL.md` section 6.1).
- Found: the agent never called the compiler in 36 runs. 30 of the 33 hard development questions are about fees, which the format cannot state as a metric.
- Found: on Deep Agents the model called none of the planning, file or subagent tools. Same score, a third more input tokens.
- Found: four faults in our own harness, each by reading traces (`DESIGN.md` section 20.7). The fourth threw away one reply in five and made Deep Agents look worse than the plain loop when the two are level. The recorded runs were judged again from their traces; the records as run are kept beside them.
- Found: the two passes were made from one commit with different code, so their records carried the same harness version. The version now carries a mark when the code differs from the commit.
- Found: Harbor's verifier and our judge agree on 93 of 96 answers. The 3 are one question, `dabstep-2762`, where the two sources of expected answers differ.
- Found: between two passes, 6 of 36 verdicts changed in every condition.
- Spent: $2.13 of the $5 for `gpt-6-luna`. Its prices ($0.10 a million tokens in, $0.50 out) come from price listing sites and were not read on OpenAI's own page. Every input token is counted at full price.
- Our question, asked today: should we build a multi-agent setup and discovery agents to create the semantic layer?
- Proposed, not decided: a discovery agent, yes, as condition E, built on the Discover agent we have. One agent first. Before it, one run of the layer with its prose notes removed, to learn what a discovery agent has to find: structure from the data, or rules from the documents. A multi-agent setup only when a trace shows what it would fix. On today's evidence it would be a method looking for a problem.
- Proposed, not decided: rule 21 in `AGENTS.md`, that a semantic model in `brains/` changes only through a logged decision; the DABstep split and scoring in `EVAL.md` section 2; the next controlled changes in `DESIGN.md` section 20.10.
- Open: how to spend the remaining $2.87; which source of answers judges the final run; the benchmark for scale 2; the OpenRouter key.

## 2026-12-08 — Three scaled experiments on one stack; scale 1 has its first semantic layer
- Decided: three scaled experiments with the same setup. First a very basic semantic layer on a small benchmark, a DuckDB test case of the kind MotherDuck published. Then larger estates, up to thousands of tables. First the conventional way of building the layer, then our own idea of the brain.
- Decided: the stack is Harbor, DuckDB, LangChain and Deep Agents. We write our own middleware and tools for how an agent connects to the semantic layer, uses it and curates it. The semantic layer uses Apache Ossie, whose converters and tools we can use. This settles the open decision on the `deepagents` package: we use it.
- Decided: a cheap model first, named to us as Luna. Then small open models through OpenRouter: Inkling Mini, Nemotron, Qwen, and other American open models. Keys will be added by us. Model identifiers are to be confirmed then.
- Decided: the use cases go beyond questions to SQL. They include curating analytics pipelines and data-engineering pipelines, judged by Harbor tasks with deterministic checks.
- Our question, as asked: how does a model use the semantic layer? What is the bridge between the two, and how are queries built once the layer exists? We call that the activation layer.
- Decided for now: the layouts and drawing of the slides can improve over time. They do not block the experiments.
- Done: the DABstep context data downloaded (CC BY 4.0, git-ignored) and registered in the dataset catalog; an adapter and loader; a shared adapter for any DuckDB file; the first semantic layer in the Ossie format at `brains/dabstep/semantic_model.yaml`, written from the manual and the data only; `brain/semantic.py`, which tests every part of a model against the data; the commands `bh dabstep` and `bh semantic`; 6 more tests (47 in all).
- Result: 60 checks pass, none fail, 1 is not checked. No model was called.
- Found: the Ossie format holds datasets, fields, keys, equality joins, metrics and free text for agents. It cannot hold how a fee rule matches a payment, which is nine conditions with wildcards. That went into free text, which nothing tests.
- Found: the benchmark's readme lists values for two columns that the data does not have.
- Found: the Ossie specification on its main branch is an unreleased development version (0.3.0.dev0) that says not to depend on it in production, and its Python package is not on PyPI. We pin one commit. The last release is 0.1.1.
- Changed: the project now needs Python 3.11 or later, which both Ossie's package and Deep Agents require.
- Proposed, not decided: the three scales, the five conditions and the activation layer in `DESIGN.md` section 20. Scoring scale 1 with the answers MotherDuck inferred from public submissions, and its split of 26 development questions.
- Open: the benchmark for scale 2; Harbor is not installed; no key is set.

## 2026-12-08 — Figures redrawn in one stricter language
- Our feedback on the two templates: better, but the diagrams must be neater and more structured.
- Done: one visual language for the deck's diagrams, written down in `presentation/figures/make_figures.py`. A container is a tint panel with a small-caps label. A card is a flat block inside it: white by default, fern or forest for the one thing the figure is about, the rule colour for what lies outside our system. A connector is a thin arrow on a column or row centre with a label beside it. Every figure sits on a grid whose columns and rows are stated in the code.
- Redrawn in it: the stack as four lanes on four columns; the five team diagrams on one shared template of four columns and a band for the checks; the life of a statement as a state diagram; propose and check as a flow with a fork; the neuro-symbolic split as two lanes that one task passes between.
- Done: a gallery slide with the three article snapshots, so that the team diagrams can use the full width.
- Changed: the four long team headers were shortened to one line, so that each diagram gets the height it needs.
- Still tables or text: the platform table, the three words, the three contracts, the minimal and scalable stack, the timeline, and the four panels of the problem's parts.
- Proposed, not decided: deck figures are generated from that one script, the way the project's own figures are generated from `figures/make_figures.py`.

## 2026-12-08 — Figures: the bar is a research lab's schematic
- Our feedback: the illustrations and schematics have to be premium, of the kind a research lab or a frontier lab draws, so that people understand the ideas.
- Done, as two templates to judge before the rest is redrawn: the stack as an architecture in three bands joined by flows (who asks, who works, who judges; the interface; the data stack teams already have), and OpenAI's data agent as a left-to-right flow with its scale and its checks. Both fill the slide at a readable size.
- Proposed, not decided: the same language for the other figures. One grid, bands and flows, one focal block, labelled arrows, the key numbers on the figure. Tables stay only where the content is a comparison.
- Still to redraw once the templates are accepted: the four other team diagrams, the life of a statement, propose and check, the timeline, the neuro-symbolic split, and the three contracts.

## 2026-12-08 — Second pass on the slides: title, illustrations, frontier teams decoded
- Our feedback on the first version: write the title well; use well-structured layouts and illustrations and not only tables; decode how the frontier data teams built theirs, Hex above all, and look at more examples, Replit included; add snapshots of the articles, so that the ideas are well perceived.
- Done: the title is now "Semantic Layers and the Agentic Data Stack", with the subtitle "For data and analytics engineering at enterprise scale". *Proposed*; the submitted abstract still carries the earlier title.
- Done: four drawn figures in the house style (the problem in four parts, the three shifts, the accuracy evidence, the stack) and five decode diagrams on one shared grid: draws on, the layer holds, kept current by, the agent reaches it by, checked by. One each for OpenAI, Anthropic, Hex, MotherDuck and GitHub. The deck has 52 slides.
- Done: snapshots of four articles, shown beside our decoding and credited. Listed in `presentation/figures/sources/SOURCES.md`.
- Read in full: OpenAI's post on its in-house data agent. Six layers of context: table usage, human annotations, enrichment from the code that builds each table, institutional knowledge, memory, and live queries. A daily offline pipeline; evaluations on golden SQL; pass-through permissions. Its lessons: fewer tools, guide the goal and not the path, meaning lives in code.
- Read through a fetch summary: GitHub's post on its internal analytics agent.
- Not read: Hex's two posts and Snowflake's post on its internal context layer. Both sites refused our fetch and we did not work around it. The Hex slide rests on what others report and says so.
- Not found: a write-up by Replit of an internal analytics agent. Its documentation describes connectors to warehouses and to Hex.
- Found, for our design: OpenAI's third lesson, that a table's meaning lives in the code that produces it, supports reading transformation code as evidence in Discover.
- Open: the title; reading Hex first-hand, by hand in a browser if need be.

## 2026-12-08 — First version of the slides
- Our direction, as stated: first a first version of the slides. Then a subset of the brain aimed at this presentation, the agentic data stack and the semantic layer for data and analytics engineering. The brain itself stays general: an ontology in the wider sense, simple, portable and interoperable. The sections we listed are all to be explored, neuro-symbolic systems among them.
- Done: `presentation/slides.md` now has 47 slides in five sections. Four are placeholders that wait for a run or for sources: the result, the traces, the map of benchmarks, and models trained on data work. It builds and passes the linter, and every page was looked at.
- Marked on the slides: five slides rest on candidates a scout gathered from vendors' pages. Their source lines say "not yet verified by us". They must be verified before the deck is shared.
- Read at abstract level, for the neuro-symbolic slides: arXiv 2606.31041 (a semantic model query compiled to SQL, 94% on Spider 2.0-Snow), 2608.16663 (bounded planning with deterministic compilation), 2609.17107 (an agent that reaches data only through an ontology-constrained graph), 2604.00555.
- Found, against a claim of ours: the split between a model that plans and code that compiles and checks is published. Added to `ALPHA.md` under what we do not claim. What we add has to be the layer built by an agent and tested statement by statement, on data engineering.
- Known polish: the three step-strip slides use small text; the stack and the lifecycle are tables and strips, not yet figures.
- Next, *proposed*: the subset of the brain for this use case. One dbt project on DuckDB as a Harbor task; the semantic part in the Ossie format; the context part as statements with checks; Discover reading both the code and the data; a compile step; three graded tasks with hidden checks.

## 2026-12-08 — Harbor as the standard, the cost of the benchmark, and where a semantic layer was already used
- Decided: Harbor and the dbt-based benchmarks are our environments. Anything usable through Prime Intellect is welcome too.
- Our question, as asked: which standards can we use and keep to? And is the semantic layer already used on a benchmark, DABstep for one?
- Checked, read in part: Prime Intellect's verifiers loads Harbor tasks through `HarborTaskset`, named by their Harbor Hub id. One task format serves evaluation and training.
- Written: `DESIGN.md` section 19, the standards we use and keep to. *Proposed.*
- Read in full: MotherDuck's post on DABstep. All 445 kept questions answered with a hierarchical semantic layer over raw tables, written by a strong model and tuned in a loop on the misses and their traces. Tuned on the evaluated questions; a vendor's own result.
- Read at abstract level: arXiv 2609.22259, a four-arm ablation on DABstep showing that the semantic content does most of the work and beats the same knowledge in the prompt; arXiv 2604.25149, where a 4 KB document adds 17 to 23 points on 100 questions.
- Consequence: that a layer helps analytics questions is already shown. We do not repeat it as our result. Added to `ALPHA.md` under what we do not claim. What is left to us: data-engineering tasks, an estate too large to read, a layer built without seeing the test questions, and a check on each statement.
- Found, against us: the post concludes that a tuned layer is coupled to the model it was tuned for. Our rule that nothing in a brain depends on one model is now a claim to test with two models.
- Estimate, unverified: the main benchmark costs about $0.54 to $2.96 of model use per trial by one second-hand account. That is $16 to $89 for the 30-task subset run once, and $167 to $915 for all 103 tasks with three trials. A full sweep takes a few hours on one machine. In `presentation/structure.md` section 6.
- Proposed, not decided: a pilot of three tasks first, to replace the estimate with a measured cost.

## 2026-12-08 — Scout: what industry ships, and where it agrees
- Returned: the third scout. `presentation/scout/industry-practice.md`, 65 candidates, 60 opened and 5 known from a snippet only. Quotations came through a fetch tool's extracts and are not checked by eye.
- Found, unverified: points that at least three sources state in their own words. Ground the agent in governed semantic definitions, not raw tables. A context layer wider than metric definitions. Context kept in the warehouse or catalog, next to the data. Queries run under the asking user's permissions. Reading is the default and writing is a separate path. A person reviews or owns definitions. Context is also learned from usage. Verified queries or answers are part of the context. Quality is measured with suites that are rerun when context changes. MCP is the interface offered to agents. Context is written as markdown or skills. A vendor-neutral standard exists, Apache Ossie.
- Found, for the history slide: the role of analytics engineer was named in 2018 and written up in early 2019; the semantic layer goes back to the BusinessObjects universe; dbt launched its Semantic Layer in October 2022 and took in MetricFlow in 2023.
- Found, against a claim of ours: "verified queries" and "verified answers" are already part of several vendors' context. A check attached to a statement is close to that. What we have not seen is a runnable check on every statement, and the scout's reading is not deep enough to say it is absent.
- Found, for the experiment: one vendor reports 73.8% of data-eng-bench tasks passed on one attempt with its own agent (snippet only, its own measurement). If that holds, the room left on that benchmark is about a quarter of the tasks, and the first run without a brain decides whether the benchmark can show an effect.
- Every figure in the file is a vendor's own unless noted.
- Next, *proposed*: read the primaries behind the industry section ourselves and draft its slides; read the Ossie specification.

## 2026-12-08 — Scouts: candidates for the estate and for the last section
- Returned: two of three scouts. `presentation/scout/benchmarks-evaluation.md` (34 benchmarks, 12 sources on evaluation method) and `presentation/scout/post-training-rl-frontier.md` (56 candidates). Both read pages through a fetch tool that condenses them, so every figure and quotation is unverified until we read the source. No benchmark's solutions or tests were opened.
- Found, unverified: the largest estates that run without a paid cloud account. TACO, 13,004 tables in 52 SQLite databases built from open data, text-to-SQL with generated questions. DAB, 2,811 tables in 28 databases on four engines, 2,754 of them in one dataset. BEAVER, 812 tables and 6,955 columns from three enterprise warehouses, access gated. data-eng-bench, 579 tables in 19 schemas with about 8,000 columns in one DuckDB file. Argo-Bench, 235 tables and 7.5 billion rows, simulated.
- Found, unverified: for many sources and destinations, ELT-Bench has 100 pipelines over 835 source tables and 203 data models. It needs Snowflake, Databricks or Redshift.
- Found: the README of data-eng-bench calls its data synthetic. The benchmark is public and standard; its data is not real company data. The figure of 579 tables is not in the README we read.
- Found: sources disagree on several counts (ADE-bench tasks, DAB queries, ELT-Bench's best result, BEAVER's tables by version). Both values are in the scout file.
- Not found by the scout: post-training aimed at data-engineering work; a first-hand cost account of building a training environment from a real data stack; an agent benchmark for migration or schema matching over hundreds of tables. Not finding is not proof of absence.
- Done: sixteen benchmarks added to `../_commons/catalog/benchmarks.md`, marked unverified.
- Proposed, not decided: data-eng-bench stays the main environment, for data engineering and analytics on one large warehouse. BEAVER or TACO is the second, for more tables. ELT-Bench is the one for sources and destinations if a cloud warehouse account is available.
- Open: the choice. The third scout, on industry practice, is still running.

## 2026-12-08 — The deck: five sections, the house style, public benchmarks only
- Decided: the large estate comes from a public benchmark, used as published. No generated estate and no added tables. This replaces the proposal earlier today.
- Decided: the talk has five sections: the problem; what enterprises do today; first principles; our experiment; what is still open. It is a package for learning what is there.
- Decided: the deck also covers how the industry changed since 2018; the argument over semantic layer, context layer and ontology, Palantir included; why the semantic layer is the lean place to start on existing pipelines; neuro-symbolic systems; environments for analytics and for reinforcement learning; evaluation and benchmarks; a minimal stack and a scalable one.
- Decided: decks are made with Marp in the house style of Project Airavatha, and the means are kept in `.claude/`: the `talk-deck` skill, three agents, the review workflow.
- Decided: we do not rebuild what exists. Agents use LangGraph and LangChain. For the semantic layer we check Apache Ossie first.
- Our order of work, as stated: first the sections and placeholders; then the systems, infrastructure and pipeline at several scales, starting very small; then how we build, show and validate the semantic layer, how agents use it, and tasks graded easy, medium and hard.
- Done: `presentation/STORYBOARD.md`; `presentation/slides.md` with 45 slides, of which 8 are drafted from sources we read and 28 are placeholders; it builds to a PDF and passes the linter. `presentation/REFERENCES.md` with a read status for each source.
- Found: Apache Ossie (incubating) is the Open Semantic Interchange under a new name: a vendor-neutral YAML specification for semantic models. Search summary only.
- Running: three scouts are gathering candidate sources on industry practice, on benchmarks and evaluation, and on post-training and open problems. Their output goes to `presentation/scout/` and is unverified until read.
- Proposed, not decided: the semantic part of the brain is read from and written to the Ossie format, and the context part stays as our typed statements.
- Open: which public benchmark; neuro-symbolic sources; the date and length of the talk.

## 2026-12-08 — The crux: scale and breadth
- Our view, to validate: this project is our workbench for building ideas, experimenting and learning. The crux of the brain, and of the talk, is what happens at scale and breadth. With thousands of tables or schemas, how does the layer help? With many sources and destinations, how does it help? What do the data stack and the agents each do, and how is a pipeline built?
- Consequence: a four-table shop and three NYC datasets cannot answer this. An agent can read all of a small estate with no help.
- Read in part: Anthropic, "How Anthropic enables self-service data analytics with Claude" (3 June 2026), the primary source of the accuracy numbers in Shankar's post. Confirmed there: at most 21% without skills; above 95% with them; under one point of change from raw access to thousands of earlier queries; a fall from about 95% to about 65% in a month with no maintenance. One team, its own evaluation, its own product.
- Found, for the crux: the same article names the failure at scale. With hundreds of plausible options among possibly millions of fields, the agent cannot pick the right one, or does not find it. Its fix is a router that narrows the search to a few dozen curated files.
- Found, against us: the article reports that letting a model write metric definitions from raw tables and query logs was worse on its evaluations than a smaller layer curated by people. Our Discover must show it does not repeat this. Our intended answer is a runnable check on every statement and a person's endorsement, and that answer is untested.
- Proposed, not decided: the scale ladder becomes the main experiment and stops being a stretch. One set of tasks, an estate grown from tens to thousands of tables, with and without the brain. The prediction that can fail: the gap grows with size and is near zero when the estate is small. A second axis is the number of source systems and destinations.
- State: the house deck system from Project Airavatha was copied into `.claude/skills/talk-deck/`, `.claude/agents/` and `.claude/workflows/`, and a deck folder was started in `presentation/`. That work is paused. The copied agents and the review workflow still point at Project Airavatha and are not adapted. The skill has no `SKILL.md` yet. `presentation/slides.md` is the unfilled template.
- Open: the environment for thousands of tables (an estate generated by our workbench, or a public benchmark padded with distractor tables); the infrastructure.

## 2026-12-08 — The talk: abstract, a folder, a first reference
- Decided: we work on the talk in `presentation/`.
- The abstract, as given: "Semantic Layer for Agentic Data Engineering and Analytics". It promises the open-source agentic data stack, the role of the semantic layer, context as the "gray matter", and a working demo on NYC Open Data and enterprise use cases that shows semantic and context layers working together. The full text is in `presentation/README.md`.
- Read in full: Shankar, "What Happens to Data Analytics After AGI?" (30 November 2026), given to us as a reference. Notes are in `presentation/references.md`.
- Found: the post draws the line our abstract needs. A semantic layer is deterministic and compiles to SQL. A context layer adds the informal knowledge analysts learn on the job: deprecated tables, dates on which a definition changed, synonyms, skills.
- Found: the post names "testing the jobs that build the context layer" as open. That is our alpha A4. It also reports that frontier teams already run curator agents and rate each piece of knowledge, so a self-maintaining context layer is not ours to claim.
- Found: two of the post's four context examples, a synonym and a diagnostic skill, have no clear home in our statement types.
- Found: against the abstract, the demo does not exist. No NYC data has been pulled, no real model has been called, and `compile` is not built.
- Open: the date of the talk (`PLAN.md` says 2026-12-07, which has passed and was never confirmed), its length, and whether the demo is live.

## 2026-12-06 — The whole idea decoded, and the repository
- Decided: the work is pushed to a private GitHub repository named `project-bagel`. The name is a working name. The package is still `brainharness`.
- Our view, to validate: we extract schema and metadata, logic, policies and semantics, and actions (kinetics) from data sources, ERP systems, documents, unstructured data and data lakes. All of it is connected and represented in one engine with a representation, a runtime and servers or an API. Agentic systems, pipelines and workflows sit on top and execute cleanly through it.
- Written: `FRAMING.md` section 11 (five kinds of source; four kinds of statement; the engine's three parts and the runtime's five verbs; three users and three contracts; known, open and new to us; cautions; an order of work), figure 16, alpha A15.
- Found: a check that returns no rows covers structure, meaning, and logic and policy. It cannot cover actions. An action is a claim about what may happen, so it needs a replay against a log or a dry run.
- Found: the brain has no action type. The nearest is the process step.
- Found: Palantir's documentation splits its Ontology into semantic and kinetic elements, with a language, an engine and a toolchain. Open-source projects that say they model actions too: Semantica, an Open Ontology SDK, ibl.ai's. All search summary only.
- Proposed, not decided: two components become three parts, the brain, a runtime with no model in it, and the agents. The brain still holds no connection and takes no action. This refines the two-component decision and does not undo rule 13.
- Proposed, not decided: no user changes a source system directly; a change goes through the runtime's `act`.
- Proposed, not decided: no action runtime and no server are built until an environment with actions and a policy is chosen and proof P1 has run.
- Open: that environment (tau-bench and CRMArena are candidates from memory, not checked); the project's name.

## 2026-12-06 — Step 4: the floor of the agent kit
- Decided: build the floor of the kit now. Step 2 was committed first.
- Done: `harness/kit/` (limits and a meter; one piece of middleware for trace, meter and limits; a read-only `sql` tool; a scripted model for offline tests; the versions of an agent's nine parts) and `harness/discover/agent.py` with `prompt.md` (the Discover agent: the floor plus a `propose` tool). The command `bh discover` runs it with a real model. Seven more tests (41 in all).
- Shown by the tests, with a scripted model on synthetic data: the agent goes through the same runner and judge as the mechanical baseline; a true statement is admitted, a false one is kept as rejected, three bad proposals are refused with a reason and not recorded; the model sees the meter after each tool result; a limit ends the run and the record is still written; a run that fails still leaves a trace and a record; editing the prompt shows as exactly one change.
- Not shown: anything about how well an agent discovers. No real model has been called. `bh discover` has only been run as far as "not ready".
- Proposed, not decided: three guards inside `propose` (anchors must be real columns; the check must read the tables the statement is about; a check that does not run is refused). They are harness rules, which Freehand argues against. We keep them because they protect what the brain holds, not how the task is done.
- Proposed, not decided: `propose` offers six statement types for now; a long query result is cut and not moved to a file; limits are one check of our own and not LangChain's limit middleware.
- Found: a check is written by whoever proposes the statement, so it can be empty of meaning. The second guard stops only the crudest case. The separate verifier is the real answer and is not built.
- Found: changing the row cut-off first showed as two changes, because it sat both in the tool's description and in the context description. It now belongs to the tool's definition only. A part must be named in one place.
- Open: prices per model for the money limit; where the meter goes; the two model tiers.

## 2026-12-06 — Step 2: evaluation primitives, adapters, traces, and the lean agent kit
- Decided: every agent we build for study gets the same lean kit, built with LangChain and LangGraph: a system prompt, instructions and memory, a file system with a backend, the tools it needs, a planning tool, file tools and subagents where needed, and skills. Its traces are recorded and studied. We take ideas from Freehand (Microsoft Research) and from the LangChain pattern and combine them.
- Our question, recorded as asked: is each of those parts really needed? We treat that as something to test and not to assume.
- Done in step 2: `harness/eval/` (task, setting, verdict, cost, run facts, record; scoring; the one-change rule), `harness/adapters/` (the interface and the mini-shop adapter with its probe), `harness/trace.py` (recorder and summary), `harness/diagnose.py` (five rules that read a trace), `harness/runner.py` (one function for every way of doing Discover), `harness/discover/mechanical.py` (a baseline with no model), the commands `bh recover` and `bh trace`, figure 15, and 13 more tests (34 in all).
- Result, on synthetic data only: the mechanical baseline recovers 6 of 10 known truths of the mini-shop on seeds 0, 1 and 2. It misses the two-column key, the meaning of the status code and both rules.
- Found: the baseline also admits three statements that are not truths (two name columns and a price column, each unique in the data). Their checks pass. A passing check shows agreement with today's data, not intent. "Share of checks passing" cannot be our only measure of a brain being right.
- Found: two builds of the mini-shop from one seed differ byte for byte. The environment fingerprint is now taken from the content.
- Found by the trace rules: three queries run twice, once to decide on a proposal and once to admit it.
- Found: Freehand's authors report that a minimal harness wins with frontier models and loses with smaller ones. Read status: README in full, paper not read, numbers not checked by us. Deep Agents made its planning tool opt-in in version 0.7.
- Consequence for our own design: `DESIGN.md` section 3.4 proposes that the graph uses the brain wherever a rule can decide. Freehand argues the other way. The comparison of ways to use the brain becomes a main experiment and is run on two model tiers.
- Proposed, not decided: the floor (a short descriptive prompt, one way to act, `propose`, a meter, limits, a workspace, a trace, a closed sandbox) and the additions that stay off until a trace asks for one (`DESIGN.md` section 18); nine parts of the harness that can change, each with a version in the setting (section 17.1); seven rules for changing them (section 17.4); leaving the repeated admission query as it is.
- Proposed, not decided: we do not add the `deepagents` package. The installed LangChain already has `create_agent` and the middleware for planning, summarization, context editing, limits and a shell.
- Not taken from Freehand: running with no sandbox, and a shell for Discover.
- Open: the two model tiers; one `sql` tool or several evidence tools for Discover; how a statement that passes its check by chance gets caught (more data, a model's judgement of the column, or a person's endorsement).

## 2026-12-06 — Build started: step 1, the scaffold
- Decided: we start the basic setup now and go one small step at a time. Initial work is committed.
- Decided: we keep our own workbench for synthetic environments, tasks and simulated users, apart from benchmark material, so that synthetic work cannot affect benchmark results.
- Done in step 1: `pyproject.toml` and a virtual environment through uv (Python 3.12, LangGraph 1.2, LangChain 1.5, DuckDB 2.0); the package `brainharness` with `brain/` (statement schema, store, check runner), `harness/connect/` (a read-only DuckDB connector), `workbench/` (the synthetic mini-shop with known truths, known falsehoods and two planned changes); a command line with `doctor`, `mini-shop` and `model-check`; 21 tests that need no network and no model.
- Shown by the tests, on synthetic data only: true statements are admitted, false ones are retired, a statement with no check is never delivered, and after a column is renamed exactly the two statements that depend on it turn stale.
- Found: this machine has about 10 GB of disk free and Docker has 8.3 GB of memory. One benchmark task asks for 10 GB of storage and 8 GB of memory. Git LFS is not installed. No keys are set yet.
- Proposed, not decided: the package name `brainharness` and the command `bh` are placeholders. The framework's Phase 1 gate still applies before any experiment is run.
- Open: free disk space before step 5; the model for each of the three roles.

## 2026-12-06 — Self-updating and self-improving checked and designed
- Context: we need the brain to stay true as the organization changes and to get better from use.
- Finding: these are two problems. Self-updating is maintenance after a change. Self-improving is learning from use.
- Written: `BRAIN.md` section 9 (five statement states, two pairs of dates, three loops, ten rules, how to test each), claims C13 and C14, proof P4, a proposed drift task set, alphas A13 and A14, figure 14.
- Sources, all search summaries: ACE (small updates; rewriting a whole context loses detail), Graphiti (invalidate with timestamps, keep history), MEME (dependent facts after an update), a memory paper (deduplicate, do not summarize). Also our own notes on ten self-improving systems.
- Found: memory benchmarks that test updates exist for chat assistants. We found none for a model of data. Nothing in our environment bank changes over time.
- Proposed, not decided: the ten rules in `BRAIN.md` section 9.3, above all that a proposer never admits its own statement and that the brain changes by small tested edits only.
- Open: whether P4 comes before P3; how large a drift set has to be.

## 2026-12-06 — Two components, the bank, the alpha register, and how the brain is used
- Decided: the project has two components. The brain is an interoperable semantic model kept as one portable folder. The harness uses the brain, connects to an organization or a benchmark environment, and is built with the LangGraph ecosystem only.
- Decided: business world model, context layer, ontology and semantic layer are other names for the brain or for parts of it. Recorded as claim C12, to be tested.
- Decided: we keep an environment bank and a task bank of trusted, evaluated environments (`BANK.md`), and an alpha register of what we contribute that is new (`ALPHA.md`).
- Decided: model access through OpenRouter, OpenAI and one more platform. Keys go in `.env`.
- Done: `BRAIN.md` rewritten (five levels, six layers, ten modules, the folder layout, the interface, how others build theirs); `DESIGN.md` restructured around the two components, with both sets of connectors, five ways to use the brain, and what we take from Harbor; `BANK.md`; `ALPHA.md`; `tasks/data-eng-bench.csv`; figures 9, 12 and 13.
- Found: Harbor's repository holds 85 adapters in one task format, including ADE-bench, Spider 2.0 dbt, DABstep, DA-Code, KramaBench, BIRD and CRMArena. It also has a skills mechanism for handing context to any agent, a trajectory format, and a LangGraph integration.
- Found: the 103 data-eng-bench tasks by their settings files: 3 easy, 47 medium, 45 hard, 8 very hard; 64 of them analytics.
- Not found: "typed graph plus markdown" on the Slite page we read. The typed graph is Colrows's wording and the pages are the LLM-wiki idea, both reported by Slite and Vectorize.
- Proposed, not decided: the harness uses the brain deterministically wherever a rule can decide (push, constrain, verify), offers a compile tool, and keeps free tool calls as the fallback. The brain's one source of truth is its typed statements; the graph, pages and index are rebuilt from them. Adopt Harbor's task and trajectory formats.
- Open: whether to call Harbor's runner or only use its formats; the decisions in `DESIGN.md` section 16.

## 2026-12-06 — Our own setup, three operations, and the definition of a brain
- Decided: we build our own setup: our own agents, harness and brain store. Outside tools are kept very few. LangGraph and LangChain are the only libraries for agent logic.
- Decided: the harness has three operations: Discover (fills the brain), Engineer (known work), Inquire (open questions).
- Decided: benchmarks are the proof. Without a benchmark result we do not claim the idea works.
- Our working view, to validate: a brain is an interoperable semantic model of an organization. It gives meaning, dynamics and constraints, and shows how things work, so that people and agents can understand what is going on in the business. Context layer, ontology and company brain are other names for parts of it. Written up in `BRAIN.md` with ten claims to test.
- Consequence: the earlier proposal to test existing tools first is dropped. Existing open-source context layers are comparisons at most, never dependencies.
- Done: `BRAIN.md`; `DESIGN.md` rewritten (stack, modules, the three operations as graphs, environment adapters and the probe, task sets, four proofs of concept); `EVAL.md` rewritten (eight things to evaluate, three-way split, rules); four new figures.
- Found: research on business world models and on "discovery agents" that recover system dynamics at run time exists (search summaries only). It bears on levels 4 and 5 of our definition.
- Proposed, not decided: the first version covers levels 1 to 3 only; the Engineer agent is measured against one existing coding agent so that a weak agent is not mistaken for a useless brain.
- Open: the decisions listed in `DESIGN.md` section 16.

## 2026-12-06 — Framed as a generic open-source harness; project set up; working rules set
- Decided: this work is a generic, open-source harness that develops a brain (ontology plus semantic layer) and uses it for engineering and discovery tasks.
- Decided: web research uses the built-in web search only. No Firecrawl. Enforced in `.claude/settings.json` and stated in `AGENTS.md`. Research earlier the same day had used Firecrawl.
- Decided: records are written in our own voice ("we"), with no "the user".
- Decided: figures use a white background with charcoal, off-white and greens (dark green, fern, olive, moss).
- Done: `FRAMING.md` with seven generated figures, `REFERENCES.md` (benchmark guide, existing projects, papers), `DESIGN.md` rewritten around the harness, `AGENTS.md`, `CLAUDE.md`, `.claude/settings.json`, `.gitignore`, `.env.example`. The folder became a git repository.
- Found: open-source projects that build and serve a brain already exist. ktx (Kaelio, Apache-2.0) is close to our whole idea for analytics; Wren AI, nao and an AWS accelerator are neighbours. In what we read, none shows an independent test on public benchmarks with held-out tasks, attaches a test to each statement, or covers data engineering (ktx is read-only).
- Found: in two data-eng-bench task statements, the ticket gives the output columns exactly and one names its source table. A brain may have little to add there. Each task also asks for 8 GB of memory and 10 GB of storage, more than this machine has free.
- Proposed, not decided: build the testing half of the harness first and treat ktx as one brain under test, beside a hand-written brain and our own.
- Open: the decisions listed in `DESIGN.md` section 13.

## 2026-12-06 — Design, evaluation spec and data card drafted (proposals, nothing built)
- Context: we want documented the use cases, how far the approach generalizes, the system design, evaluations, components, data layers, the data, context and semantic objects, run time, and the environment setup and what it takes.
- Written: `DESIGN.md` (new), `EVAL.md` and `DATA_CARD.md` (templates filled as drafts). `snowflake-data-eng-bench-retail` added to `_commons/catalog/datasets.md` as shortlisted and unverified.
- Checked for the setup section: this machine has Docker and uv; Git LFS and the Harbor runner are not installed; 14 GB of disk is free; Docker has 8 GB of memory. The benchmark's shipped dbt project has 1,526 staging, 41 intermediate and 786 mart SQL files by the repository listing.
- Not done: nothing was downloaded or run. The eval spec is not frozen. Thresholds X and Y are unset.
- Open: the decisions listed in `DESIGN.md` section 13.

## 2026-12-06 — Our unifying idea: a company or factory brain
- Context: build a company or factory brain, a mix of ontology and semantic layer. Use it for several kinds of discovery and engineering. Downstream: agentic, data and analytics engineering on the benchmark, with a very lean agent and discovery harness and the tools they need. Add self, auto and meta loops for improvement, with evaluations, tests and quality checks.
- Effect on the folder: Ideas 1 and 2 become parts of one system. Idea 2 (discovery) fills the brain. Idea 1 (the layer) is the brain and its use. Folder layout unchanged for now.
- Checked in the data-eng-bench repo: the staging layer names source systems including sap, sfdc, wms, pos, procurement and inventory. Each of the 103 task folders ships its reference solution (`solution/solve.sh`) and its tests (`tests/test_outputs.py`).
- Proposed, not decided: three stand-alone experiments on the benchmark's 30-task subset before any improvement loop is built: no brain; a small hand-written brain; a discovered brain. Fix a development and held-out task split first. Keep the discovery loop away from every task's `solution/` and `tests/`. Use an existing coding agent as the task agent and hold it fixed.
- Open: who it serves (object 1); the first question to pin; whether pass rate or cost is the primary metric.

## 2026-12-06 — Manufacturing and supply-chain substrate: searched, none ready (no decision yet)
- Context: we want a benchmark on a factory or manufacturing plant plus supply-chain orders, as the ground for the whole theme: ontology, semantic layer, company brain, semantic discovery, agentic systems, context and agentic engineering.
- Found: no released benchmark that is a manufacturing and supply-chain data estate with scored agent tasks. Pieces that exist: AssetOpsBench (IBM; plant asset maintenance agents; Apache-2.0), SALT-KG (SAP; real ERP sales orders with a metadata knowledge graph; 4 tables; repo archived), an Industry 4.0 production-line knowledge graph on an ISA-95-based ontology (Yahya et al.; MIT), simulated order-to-cash and procure-to-pay event logs in OCEL 2.0 (Berti; CC-BY-4.0). data-eng-bench's retail warehouse covers orders, procurement and inventory. Three are in `_commons/catalog/benchmarks.md`. Nothing was run.
- Field's own statement: a scoping review of 164 manufacturing-agent studies (Farid and Shafiee, preprint, 2026-10) lists "shared manufacturing data and benchmarks" as research priority G1; 92 studies used synthetic or author-built data. Sections 7.2 and the abstract were read.
- From memory, unverified: AdventureWorks (sample bicycle manufacturer with production, purchasing and sales), TPC-H, BPI Challenge 2019 (real purchase-order log), SupplyGraph, DataCo, Catena-X semantic models, Asset Administration Shell.
- "Company brain": a vendor term. The vendor posts read define it as a shared context layer; one says it and "context layer" are the same idea.
- Proposed, not decided: do the layer and discovery work on data-eng-bench first. Treat a manufacturing data estate as a separate build that the field lists as missing, and scope it only after a user is named.
- Open: is the domain manufacturing and supply chain, enterprise retail, or NYC civic data?

## 2026-12-06 — Benchmark search for a shared enterprise substrate (no decision yet)
- Context: we want one realistic, enterprise-scale data environment and benchmark that serves three use cases: semantic discovery; a semantic layer for analytics and data engineering; data science (DS-STAR-style). On it we want to build a harness, a discovery loop and agents, and to compare traces, cost and model combinations.
- Options found: data-eng-bench, ADE-bench (the one we had in mind), SynthCorp (not released), KramaBench, DAB, DABstep, DA-Code, Spider 2.0, DAComp, ELT-Bench, DataSpace, CoDA-Bench, dbt-llm-sl-bench. Recorded in `_commons/catalog/benchmarks.md` with read status. Nothing was run.
- Finding: no released benchmark covers all three use cases. None found ships a semantic layer or scores discovery on a warehouse.
- Finding: SynthCorp (Google, 2026-11-10) already reports context setting × model tier on enterprise data estates. This is Idea 1's core comparison. Logged in `1-semantic-layer/PROBLEM.md`.
- Proposed, not decided: data-eng-bench as the warehouse base, KramaBench for the data-science side, and extend rather than build a new benchmark.
- Open: does the substrate move from NYC Open Data to an enterprise benchmark (the folder and both drafts are still named for NYC)? Is data science a third idea or a task family inside the two?
- Revisit if: SynthCorp is released, or a first run shows data-eng-bench is saturated for the chosen models.

## 2026-12-06 — Folder holds two project ideas
- Context: this folder will have two project ideas: (1) semantic layer for agentic analytics and data engineering, (2) semantic discovery. We also wanted semantic discovery with agents explained.
- Options considered: two files in the root, or one subfolder per idea. Subfolders chosen as the default: each idea keeps its own eight objects and gate, and can move out as its own repo later. This can change.
- Decision: `PROBLEM.md` moved to `1-semantic-layer/PROBLEM.md` and widened to data engineering. The discovery/join task (T3) moved out of it. New Phase 0 draft at `2-semantic-discovery/PROBLEM.md`. `README.md` added as the index. Both ideas stay at Phase 0.
- Why: the two ideas have different tasks and evaluations, so they cannot share one set of objects.
- Sources: a first retrieval pass on discovery with agents is logged in `2-semantic-discovery/PROBLEM.md`, with read status per source. It is not the Phase 0 prior-work check.
- Open: which reading of "semantic discovery" (find data by meaning, or find the meaning of data); who each idea serves; one product or two; the status of the 2026-12-07 event in `PLAN.md`, for which nothing is built in this folder.
- Revisit if: the ideas merge into one loop (discover the layer, then use it), or one is killed at its Phase 0 gate.

## 2026-11-13 — Event set the deadline and the format
- Context: we present on 2026-12-07 to 50–100 people (mainly ML/AI and data engineers), as a talk + live demo.
- Decision: build toward that event; scope and timeline in PLAN.md (proposed, pending our confirmation of task, datasets and models).
- Why: 24 days is enough for one task, three datasets and one strong comparison, not more.
- Revisit if: talk length or format changes.

## 2026-11-13 — Project opened at Phase 0
- Context: first product in Products&Solutions. Intent is in PROBLEM.md.
- Decision: open the folder from templates; draft the objects; nothing built yet.
- Open: who it serves, task, objective, evaluation; whether this folder absorbs `Experiments/semantica`.
- Revisit if: the prior-work check shows the core comparison is already published.
