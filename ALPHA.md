# Alpha: what we add

Last updated: 2026-12-06. The alpha is the delta between what already exists and what we
contribute: an idea of ours, stated so that it can be tested, with the closest existing work
beside it.

**None of these is verified as new.** "Closest existing work" lists what we have found so
far; a fuller prior-work check is owed for each before we claim it.

## How an alpha moves

| State | Meaning |
|---|---|
| Idea | Written down, with a test |
| Checked | We looked for prior work and recorded what we found |
| Tested | The experiment ran |
| Holds, or does not hold | The result, logged with its numbers |
| Dropped | With the reason |

A result that does not hold stays in this file. It is still a finding.

## The register

| # | Alpha | Why it might matter | Closest existing work | How we test it | State |
|---|---|---|---|---|---|
| A1 | **A test on every statement.** A statement is delivered only if a runnable check passes | Storing context is easy; keeping it right is the hard part | ktx flags contradictions for review; the Context Layer paper has a trust status. Neither attaches a test, in what we read | Plant wrong statements; measure what the checks catch and what that changes (C4) | Idea |
| A2 | **One source of truth, everything else derived.** Typed statements are written; graph, pages and index are rebuilt | The views can never disagree; the brain stays one portable folder | Colrows describes a typed, versioned graph; the LLM wiki keeps pages. We have not seen the two tied by a rebuild rule | Run with pages and word search only (C11) | Idea |
| A3 | **One brain for three operations.** The same model serves Discover, Engineer and Inquire | Existing tools serve one use, mostly answering questions | ktx is read-only; data-engineering benchmarks ship no brain | Proofs 1 and 3 on the same brain schema | Idea |
| A4 | **Discovery scored without labels.** Hide joins and keys that the shipped code already uses; score what the builder recovers | Discovery has had no cheap, objective score on a warehouse | Table-discovery benchmarks score search over many tables; none we saw derives the reference from a project's own code | Proof 2 | Idea |
| A5 | **The brain as a self-check.** Rules in the brain become tests the Engineer agent runs on its own output | Uses the brain at the end of a task as well as the start | Not seen | Compare Engineer with brief only against brief plus self-check | Idea |
| A6 | **A harness that configures itself.** A fixed, budgeted probe writes a profile; the harness switches tools and discovery kinds from it | One harness for many environments with no hand tuning | Harbor makes tasks portable; it does not inspect the data inside them | Manual steps needed on a second environment | Idea |
| A7 | **A protocol for judging any brain.** No brain, prose, hand-written, discovered; three-way split; cost reported | Claims about context layers are mostly vendor numbers | SynthCorp varies retrieved documents; the Context Layer paper tuned on its test set and says so | Proof 1 | Idea |
| A8 | **Five levels that unify the names.** Semantic layer, ontology, context layer and world model as levels of one model | A shared vocabulary, and a way to scope work | Each term has its own literature; we found no single account | Express a published semantic layer and a published ontology in our statement types (C12) | Idea |
| A9 | **Structure against prose.** The same content as typed statements and as plain notes | Tells us whether the typed system earns its cost | One paper found full documentation in the prompt nearly enough | Proof 1, settings S2 and S3 (C2) | Idea |
| A10 | **Discovery kinds as a map.** Ten kinds of discovery, from "what exists" to "what is risky", each with its own check | Makes "discovery" something that can be planned | The fields exist separately: data profiling, entity resolution, process mining, causal discovery | Coverage: which kinds the harness can run per environment | Idea |

| A11 | **The graph uses the brain, not the model's choice.** Five ways: push, pull, compile, constrain, verify. The harness decides wherever a rule can | Agents given tools often do not call them, or call them wrongly | Compiled semantic layers do one of the five; we have not seen the five compared on one benchmark | Pull only, against push and verify, against all five | Idea |
| A12 | **A brain that never touches the organization.** It gets a query function from the harness and holds no connection | One brain works with any harness, and one harness with any environment | Context layers we read connect to the warehouse themselves | Move one brain between two harness setups with no change | Idea |
| A13 | **Drift sets.** Change a static benchmark in known ways to test whether a brain notices and repairs itself | Benchmarks do not change over time, so self-updating has no test on data | Memory benchmarks for chat assistants test updated facts; SynthCorp simulates events but is not released | Proof 4 | Idea |
| A14 | **Learning by small tested edits.** One statement at a time, admitted by a check and never by its proposer | Avoids a brain that rewrites itself into something shorter and vaguer, or that reinforces its own errors | ACE grows a context by small updates but has no test gate, in what we read | A learning curve against admitting every proposal | Idea |

## What we do not claim

- **Building a context layer.** Open-source tools do it already.
- **A new benchmark.** We reuse existing ones and derive task sets from them.
- **A new agent framework.** Our agents are plain LangGraph graphs.
- **Self-improving agents as such.** The loops are well covered; ours is specific in what it edits and how it is tested.

## Rules for this file

1. Every alpha names its closest existing work, even if the answer is "not seen".
2. Every alpha has a test that can fail.
3. A new idea goes in here before any code is written for it.
4. When a prior-work check finds the idea already done, the alpha is marked dropped, with the source.
