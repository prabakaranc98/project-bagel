# Plan

## The experiment programme (from 2026-12-09, *proposed*)

One question runs through all of it: **how much does a checked semantic layer, with a context layer beside it, help agents answer and build, as an estate grows from a few tables to thousands, and how do we discover that layer when it does not exist?**

Every experiment changes one thing, runs its arms side by side from one frozen copy, uses only tasks whose reference solution passes in our setup, and scores layers that pass rule 23. Mechanisms are read from development traces only. Designs: `DESIGN.md` sections 22 (two layers, three scales) and 23 (MADS).

| # | Experiment | Benchmark, estate | One change (arms) | Measures | Trace study | Status, result |
|---|---|---|---|---|---|---|
| E1 | Does a checked layer help answering? | DABstep, 5 tables | none → layer (read, compiled) | Exact answers | Queries per question, share exploring, misread rules | **Done: 43% → 64–80%** |
| E2 | Does it help small models more? | DABstep test set | none → layer, three small models | Same | Where small models misread the fee rule | **Done: +33 to +38 points** |
| E3 | Can the layer improve itself from traces? | DABstep, 90 learning questions | start → learned | Held-out answers | Which notes the loop adds | **Done: +7.9 points** |
| E4 | Is the ADE signal real? Noise floor and mechanisms | ADE-bench, first protocol | the same agent against itself | Paired intervals, flip rate | Commands before first edit, edit size, silent failures | **Done: the agent moved ±12 against itself; every failure silent** |
| E5 | Does a layer help dbt building? | ADE-bench, 39 tasks (48 entries) | none → documented → Sol one-time layer, 4 attempts | Pass rate, paired | Layer reads, first edit, failure kinds | First signal, three attempts (a fourth running): +4.9 for both layers, inside the noise; to probe further |
| E6 | Choose among attempts with the layer's checks (A19) | ADE-bench | single attempt → best of k by checks | Pass rate at equal cost | Which check picked the winner | Gate from E5: pass@4 against pass@1 |
| E7 | Does the dbt-native bridge help (A20)? | ADE-bench | Ossie describe → Ossie via MetricFlow | Pass rate; MetricFlow calls | Calls to MetricFlow where a metric applies | Module built; agent tools next |
| E8 | Update and validate the layer while building | ADE-bench | none → the agent adds its model to Ossie and passes rule 23 before "done" | Pass rate; silent failures caught | Gate failures that changed the agent's work | Planned |
| E9 | Does a layer help on 100+ tables? | KramaBench legal, 131 tables | none → code layer → MADS layer | Exact answers (23 tasks), all 30 | Files opened, describe calls, which file was used | First signal, two attempts: same accuracy (82 / 82 / 80%), files opened 5 → 2; to probe further |
| E10 | Does the context layer's format matter? | KramaBench legal | MADS notes in Ossie → the same notes as an OKF bundle | Same | Concepts opened via the index | Planned |
| E11 | Does context content help, and resolve conflicts? | KramaBench legal; DABstep with its manual | Ossie+OKF → plus conventions, canonical choices, described metrics | Answers; conflicts resolved to the canonical source; requests rejected by surfaces | Where the agent met a conflict and what it followed | Planned |
| E12 | How good is MADS discovery, stage by stage? | Golden discovery set (gold facts in OKF) | code only → + exploration → + context → + critic | Facts recovered, false facts, cost per stage | Proposer–critic debates: what was refuted and why | Planned; who reviews the gold is open |
| E13 | Does the gain grow with the estate (H3)? | DABstep 5 → ADE ~60 → Krama 131 → a larger healthy benchmark → NYC 2,516 | estate size | Gain with intervals at each size | Navigation cost against size | Planned; the larger benchmark is not chosen yet (BEAVER is gated) |
| E14 | Is every layer a semantic layer (rule 23)? | All layers | — | Loads, validator, converts | — | **Running** (`bh layer-check`) |
| E15 | Does a layer help discover insights that hold? | DABstep, then Krama | none → layer | Claims recomputed and true; false claims | Which claims went through the layer | Planned |
| — | Small models on large estates | — | — | — | — | Waits for OpenRouter money |

**Later, not now:** an ontology or typed system for the largest estates (actions, types), and the brain that holds all three layers (`BRAIN.md`).

## The event build (2026-11-13 to 2026-12-09)

> **2026-12-08:** the dates below have passed and none of the gates was met. The current
> structure for the talk is in [presentation/structure.md](presentation/structure.md). This
> file is kept as the first plan.

**Event:** 2026-12-07 (24 days from 2026-11-13) · talk + live demo · 50–100 attendees, mainly
ML/AI engineers and data engineers/analysts.
**Unknown:** talk length, event name and host, whether the repo goes public on the day.

## What the audience must walk away with
1. **One claim, shown with evidence:** on real NYC data, agents fail mostly because semantics
   are missing, not because capability is missing (or the opposite, whatever the data says).
   Shown as a *context × model size* result.
2. **A failure they watched happen live,** then watched get fixed by adding semantics.
3. **Something to use the next day:** a repo with the semantic layer, the benchmark and the
   harness, runnable in one command.

ML engineers will judge the eval rigor; data engineers will judge whether the semantics are
real. Both get served by showing the actual traps, the gold queries and the failures, not just
a score.

## Story arc (proposed)
| # | Beat | What's on screen |
|---|------|------------------|
| 1 | **Hook** | Ask an agent a plain NYC question live. It answers confidently, and wrong |
| 2 | **Why** | The trap behind it (code meaning, status semantics, BBL vs BIN, duplicates) |
| 3 | **Gray matter** | Data ≠ semantics. The semantic layer and ontology: what's in it, how it was built |
| 4 | **Same question, with semantics** | Same agent, right answer, and the trace shows it used the layer |
| 5 | **Evidence** | Benchmark result: context (C0→C3) × model size heatmap, with intervals |
| 6 | **Behavior** | Traces: does it consult the semantics, abstain when it should, stay stable under paraphrase? Where small models break |
| 7 | **Honest limits** | What failed, what's not solved, what's next |
| 8 | **Take it** | Repo, live demo URL, how to add a dataset |

## Scope for 24 days
**Must-have (v1)**
- Task: T1 civic QA, `f(question, snapshot) → answer + SQL + datasets used`
- Data: 311 + HPD violations + PLUTO (the BBL spine), as frozen DuckDB snapshots
- Semantic layer: entities, join keys, code meanings, pitfalls, as YAML that serves as the ontology source
- Context conditions: C0 raw, C1 metadata, C2 semantics, C3 ontology tool (lightweight)
- Benchmark: 60–100 questions with gold SQL executed on the snapshot, tagged by trap type
- Models: 1 small local, 1 mid, 1 frontier (exact picks: ours to make)
- Harness: one command → results table + traces
- Demo app: question box, condition toggle, answer + SQL + trace. Runs **offline** on the snapshot

**Stretch (only if ahead on Dec 1)**
- Decision models on typed 311 routing decisions (link to `Experiments/decision-models`)
- Public deployed demo URL
- Second domain slice (collisions, DOB)

**Out:** live API calls during the talk, fine-tuning, multi-agent setups.

## Timeline (phases from FRAMEWORK.md)
| Dates | Phase | Gate (must be true to move on) |
|-------|-------|--------------------------------|
| Nov 13–18 | **0–1 Scout + Define** | 5+ real traps found on pulled data · prior-work check done · task, metric and models fixed · snapshot frozen · hypotheses written down |
| Nov 19–25 | **2 Data + baseline** | Semantic layer v1 (C1, C2) · 60+ questions with gold · harness runs C0 baseline end to end |
| Nov 26–Dec 1 | **3 Build + run** | C3 ontology tool · full grid run · results + traces frozen **Dec 1**, no new experiments after |
| Dec 2–5 | **4–5 Productize + package** | Demo app works offline · repo README runs from a fresh clone · slides · backup video recorded |
| Dec 6 | Rehearse ×2 | Full run-through on the presenting machine, with Wi-Fi off |
| **Dec 7** | **Event** | |

Nov 26 is Thanksgiving, so plan that week light.

## Demo safety
- Everything runs on the local snapshot; there is no live NYC API dependency
- Replay mode: cached model responses for the scripted questions, so the demo is deterministic even if an API or the Wi-Fi fails
- A backup screen recording of the full demo
- Pick the hook question in advance and test it 20+ times; it must fail at C0 and succeed at C2 reliably

## Risks
| Risk | Mitigation |
|------|-----------|
| Result is null or messy (semantics don't help much) | Still a talk: report it honestly, show where it helps and where it doesn't. Pre-register hypotheses so it's a finding, not a fishing trip |
| Benchmark too small to be convincing | Intervals on every number; trap-type breakdown; show the questions themselves |
| Scope creep (ontology formalism, decision models) | Cut lines above; stretch only if ahead on Dec 1 |
| Prior work already did this | Check in week 1; if so, position as "applied to civic data + an open layer", and cite it |
| API cost / rate limits | Small local model + cached runs; budget the grid before running it |

## Decisions we need to make (this week)
1. Talk length → sets how many beats survive
2. Model picks (small / mid / frontier) and API budget
3. Repo public on the day? (license: MIT or Apache-2.0)
4. Confirm T1 as the task and the three datasets
