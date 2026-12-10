# Field map: ontologies, neuro-symbolic AI, autoformalization and verification, evals, reasoning, trust, and their applications

Built 2026-12-10 from five scouting notes, written field first: not from the point of view of our project.

| Note | Area | Sources |
|---|---|---|
| [01](01-neuro-symbolic.md) | Neuro-symbolic AI, with the EMNLP 2025 tutorial's 181 slides | 65 |
| [02](02-ontologies-knowledge-graphs.md) | Ontologies, knowledge graphs, knowledge representation with LLMs | 45, plus 20 seen |
| [03](03-autoformalization-verification.md) | Autoformalization and formal verification | 45, plus 28 located |
| [04](04-reasoning-evals-trust.md) | Reasoning, agent evaluation, trust and safety | 40, plus 24 leads |
| [05](05-applications.md) | Applications in eleven domains | 100 |

**Read status.** Most sources were read as abstracts only, and a few in part. Quotes came through a fetch tool that
summarises pages. Before any number or quote below goes into something we publish, the citation verifier checks it
against its page. References look like [03:42], meaning note 03, source 42.

---

## 1. The field describes one loop, in pieces

**State it formally → check it → act on it → evaluate it → govern it**

| Step | What it involves | Area |
|---|---|---|
| State formally | Natural language becomes a formal object: logic, SQL, PDDL, an ontology, a policy model | autoformalization; neuro-symbolic AI's "LLM → symbolic" |
| Check | A solver, constraints, tests or the data accept or reject it | verification |
| Act | An agent uses the result through tools | agents, reasoning |
| Evaluate | Benchmarks and judges score the whole loop | evals |
| Govern | Permissions, oversight and abstention | trust and safety |
| Domains | Each runs the loop at a different cost of checking the truth | applications |

Each area studies one or two of these steps. Below are the threads that run through several areas at once.

---

## 2. Seven threads that cut across the areas

### T1. Translation into formal form is the bottleneck, in every area
- **The field knows:**
  - **Neuro-symbolic AI:** solvers help on problems that are fully specified, but translation is the bottleneck and gets worse on real text [01:S34–S38, S35, S49].
  - **Autoformalization:** compiling is not the same as faithful. 87.2% of Lean statements compile, but only 57.7% are judged faithful [03:42]. Structural agreement between two legal formalizations is "essentially uncorrelated" with how they behave [03:40].
  - **Ontologies:** LLMs write valid SHACL syntax but not semantically equivalent complex constraints [02:44].
  - **Agents:** only 24.8–34.2% of natural-language-to-PDDL translations are semantically correct [05:X2].
  - **Applications:** "language model to formal object, then a symbolic engine checks it" is the most common hybrid pattern across domains [05].
- **The field lists as open:**
  - There is "no oracle for specification correctness other than the user", so metrics are needed [03:39].
  - "Automatic metrics for evaluating autoformalized statements" [03:22].
  - "Autoformalization for complex, real-world problems is still a major challenge" [01:S65].
  - Policies with tables, cross-references or implicit assumptions are hard to formalize without human vetting [03:35].
- **Debate:** Kleppmann calls the translation risk "manageable" [03:38]. Lahiri and Dantas et al. call it the central bottleneck [03:39, 41].

### T2. A check is only as good as its specification, and its harness
- **The field knows:**
  - Rewards from verifiers can be gamed: policies "assume what the proof was supposed to establish", and on DafnyBench up to 39.1% of results can be gamed [03:44, 45].
  - Flaws in how an agentic benchmark is built can misstate performance by up to 100% relative [04:18].
  - Defenses that hold against static attacks fall to adaptive ones [04:40].
  - LLM judges show position, verbosity and self-preference biases [04:14].
- **The field lists as open:**
  - "The checker, not the verifier, defines the reward" [03:45].
  - "How do you know that the properties that were proved are actually the properties that you cared about?" [03:38].
  - Judges on agent trajectories may get credit for "detection it does not have" [04:B4].
- **Debate:** does a verifier make a reward impossible to game? Kleppmann says roughly yes [03:38]; Lu and Ma et al. say no, because the harness leaks [03:44, 45].

### T3. Soundness against coverage: the verifier tax
- **The field knows:**
  - AWS's ARc reaches 99.4% soundness with 14.9% recall. Its soundness measure rewards abstaining [03:35].
  - Isolating the agent's control flow (CaMeL) gives provable security at 77% task success against 84% undefended [04:37].
  - Blocking unsafe actions can leave few tasks that are both safe and correct [03:41].
  - Scoring that penalizes uncertainty rewards guessing [04:33].
- **The field lists as open:**
  - Whether abstention can become a capability that holds across tasks and domains [04:36].
  - Changing the scoring of benchmarks that dominate leaderboards [04:33].
  - Provable resistance to prompt injection without losing utility [04:32].
- **Debate:**
  - **Over-refusal:** safety tuning over-refuses [04:C3].
  - **Abstention:** abstention is a capability to build [04:36].
  - **Scoring:** fix the scoring first [04:33].

### T4. Where knowledge and logic should live
- **The field knows:**
  - In SemEval-2026, explicit symbolic verification was "the most reliable strategy" for formal validity [01:S62].
  - Edits to knowledge in model weights don't spread consistently, and an in-context baseline does best [02:32].
  - LLMs are weak on long-tail facts, freshness and provenance; knowledge graphs on synthesis [02:19].
  - GraphRAG often underperforms plain RAG on real tasks [02:42].
- **The field lists as open:**
  - "Unifying Knowledge Editing and Retrieval Augmentation" [02:15].
  - Learning "when to make which API calls" across LLMs, knowledge graphs and search engines [02:19].
  - Extracting knowledge from large networks that is "provably sound and yet efficient" [01:S8, S58].
- **Debate:**
  - **External solver:** the logic lives in an external solver (LINC, Logic-LM, LLM-Modulo) [01:S36–S38, S15].
  - **Compiled in:** it is compiled into the network [01:S22].
  - **Recovered from activations:** it is recovered from the network's activations [01:S51].
  - **Kautz:** favors a neural system that calls a symbolic engine [01:S7].

### T5. Agreement is the expensive part of meaning
- **The field knows:**
  - Fully automating ontology development is "illusionary": ontology work is building consensus [02:17].
  - In the Dagstuhl report, Vrandečić notes that agreement and trust, not creation, are the main cost [02:14].
  - Industrial knowledge graphs are closely controlled internal assets with "no published formal evaluation of their benefits" [02:12].
  - Vendors (Palantir, Microsoft Fabric IQ, Databricks) present the ontology as a governed layer for agents and report no evaluation. Fabric IQ has agents propose changes that are applied only after approval [02:33–35].
- **The field lists as open:**
  - "Human-network communication as part of a multi-agent system that promotes communication and argumentation protocols" [01:S8, challenge 3].
  - Updating ontology-engineering methods for LLMs [02:14, 16].
  - "Do we even need LLMs for this problem?" [02:14].
- **Debate:**
  - **Speed:** LLMs speed ontology engineering up [02:18, 27].
  - **Consensus:** they cannot do the consensus part [02:17].
  - **Redundancy:** knowledge graphs are redundant [02:21]. This is a 5-page preprint, about healthcare only.

### T6. Whether our evaluations measure what they claim is itself unsolved
- **The field knows:**
  - Across 445 LLM benchmarks, construct validity is weak [04:21].
  - Evaluating on accuracy alone produces costly agents [04:17].
  - One run hides inconsistency: pass^8 is under 25% in τ-bench retail [04:24].
  - Contamination is hard to measure [04:15].
- **The field lists as open:**
  - Neuro-symbolic AI "is in need of standard benchmarks" [01:S8].
  - "How do we evaluate knowledge systems with LLM components?" [02:16].
  - "Reliable evaluation of language models remains an open challenge" [04:16].
  - Leaderboards underspecify how deployed agents should be evaluated [04:26].
  - "Evaluation beyond gold standards" [01:S65].

### T7. Domains differ in how cheaply their truth can be checked
- **The field knows:**
  - **Ranked by cost of checking:** from executable checks (data science, operations) through rule-based ones (enterprise, law) to answers only people can judge (education, humour) [05].
  - **Where formal structure has a reported number:**
    - analytics: a knowledge graph took GPT-4 from 16% to 54%, and an ontology check to 72% [05:DS12, DS13]. These are the authors' own benchmark, not replicated;
    - operations: dependency graphs gave up to 6.3x [05:OPS10];
    - manufacturing: +25 points [05:MFG6];
    - robotics: safety rates up by 10.8% and 20.4% [05:ROB7].
  - **Scores stay low where checking is cheap:**
    - DABstep, hardest tasks: 14.55%;
    - OpenRCA: 11.34%;
    - Spider 2.0: 21.3% [05].
- **The field lists as open:**
  - **Data science:** "over 90% lack explicit trust and safety mechanisms" [05:DS2].
  - **AIOps:** standard frameworks for building and evaluating its agents [05:OPS1].
  - **Enterprise agents:** need "framed autonomy" [05:ENT1].

---

## 3. Where the open problems meet: candidate spaces for an original contribution (*proposed*)

These are candidates to debate, not decisions. Each names:
- the open problems it answers;
- its closest existing work;
- how it could turn out to be a rediscovery;
- a test that can fail.

A gap marked "to confirm" comes from one scouting pass. Missing evidence of prior work is not evidence that none exists.

**C1. Faithfulness of formalized business meaning.**
- **Answers:** T1 and T6.
- **The idea:** definitions, metrics, rules and policies over an organization's data. "No oracle but the user" [03:39] is the field's own statement. Data offers something mathematics lacks: definitions can be executed. Comparing how two definitions behave on the same data is cheap, so it could be a partial oracle short of asking the user. In law, behavioral agreement already proved a different signal from structural agreement [03:40].
- **Closest work:**
  - for mathematics, BEq+, GTED and FormalAlign [03:16, 29, 19];
  - for policies, ARc's redundant formalization [03:35];
  - for SQL, Sequeda and Allemang's ontology check [05:DS13].
- **How it could be a rediscovery:** if text-to-SQL equivalence checking already covers it. To confirm.
- **A test that can fail:** does disagreement in behavior among k independent formalizations predict unfaithfulness, as judged by people, better than structural or compile-only signals? It fails if it doesn't.

**C2. Measuring the checker.**
- **Answers:** T2 and T6.
- **The idea:** plant known faults in the specification and in the harness of an agent pipeline. Measure how many the checks catch, and how far each fault moves what the agent does.
- **Closest work:** ARc's evaluation on mutated examples [03:35]; the Agentic Benchmark Checklist [04:18]; mutation testing in software engineering (from memory, to read).
- **How it could be a rediscovery:** if it is only mutation testing under a new name. The contribution has to be the downstream measure: how a planted fault changes what the agent does and claims.
- **A test that can fail:** it fails if the faults are caught trivially, or if they don't change agent outcomes.

**C3. The verifier tax as a measured curve, with abstention scored honestly.**
- **Answers:** T3.
- **The idea:** trace the curve of soundness against coverage for agents that work over formal structure. Score abstention honestly, as Kalai et al. ask [04:33]. Then ask where a domain should sit on the curve, given what a wrong number costs against what a refusal costs.
- **Closest work:** ARc [03:35], CaMeL [04:37], Dantas et al. [03:41].
- **A test that can fail:** it fails if no point on the curve beats the unchecked agent on expected cost.

**C4. Design for agreement, not automation.**
- **Answers:** T5.
- **The idea:** machines draft, and they find where definitions disagree. People decide only the contested points. Measure the people's effort for each agreed definition, and the accuracy downstream.
- **Closest work:** Neuhaus and Hastings [02:17]; LLM-assisted ontology engineering [02:27]; Fabric IQ's propose-then-apply [02:34].
- **A test that can fail:** it fails if definitions people decided don't beat machine drafts downstream, or cost more than they gain.

**C5. Structure against scale, measured where truth is executable.**
- **Answers:** the debate in T4, Sutton [01:S5] against Belle and Marcus [01:S59].
- **The idea:** measure the gain from explicit structure across model sizes on tasks whose answers can be executed and checked.
- **How it could be a rediscovery:** if this measurement already exists for data domains. To confirm.
- **A test that can fail:** for the structure side, it fails if the gain goes to zero as models grow.

---

## 4. New to us: what the field already knows that we did not

We list these so we don't rediscover them.

- **Classifications of neuro-symbolic systems:** Kautz's six designs [01:S7]; Garcez and Lamb's Types 1–6 and their three challenges [01:S8]; the neurosymbolic cycle [01:S58]; reasoning shortcuts [01:S45].
- **Semantics:**
  - Open world against closed world: OWL against SHACL [02:5, 8].
  - Warded Datalog± with Vadalog keeps ontological reasoning in PTIME [02:9].
  - owl:sameAs is often too strong [02:7].
  - RDF 1.2 can make statements about statements that are not asserted [02:38].
- **Formalization:**
  - Faithfulness metrics already exist: BEq+, GTED, FormalAlign, LLM judges calibrated by people [03:16, 29, 19, 42].
  - Compiling is not faithfulness [03:42].
  - Guaranteed safe AI's vocabulary: world model, safety specification, verifier, each with levels [03:15].
- **Agents and evals:** pass^k [04:24]; the Agentic Benchmark Checklist [04:18]; adaptive attacks [04:40]; isolating control flow (CaMeL) [04:37]; scoring that rewards guessing [04:33]; LLM-Modulo's two-way loop [04:3].
- **Analytics:** Sequeda and Allemang's results with a knowledge graph and an ontology on enterprise SQL questions, 16% to 54% to 72% [05:DS12, DS13].

## 5. What we have seen ourselves (kept apart from the field)

Our own runs touch several threads. They are our results, not the field's.
- **T1:** a rule (DABstep's fee rule) that our layer format could not state. Generated layers that load and validate but don't convert.
- **T2 and T6:** silent failures on dbt tasks; a 12-point swing from timing alone; judges that disagree.
- **T3:** agents skip an optional layer.
- **T4:** prose as context gave 43%, and computing the rule gave 64–80%.

## 6. Next: reading and checks before design

1. **Verify and read in full:** the citation verifier checks the key sources, then we read them in full:
   - Dalrymple et al. [03:15]; Lahiri [03:39]; Beyond Compilation [03:42]; ARc [03:35];
   - Hogan et al. [02:19]; Neuhaus and Hastings [02:17];
   - Kautz [01:S7]; Garcez and Lamb [01:S8];
   - Kapoor et al. [04:17]; LLM-Modulo [04:3];
   - Sequeda and Allemang [05:DS12, DS13]; Dantas et al. [05:X2].
2. **Confirm three absences:**
   - primary 2025–2026 work pairing LLMs with Datalog;
   - faithfulness metrics for formalizing business definitions, outside mathematics and law;
   - controlled measurements of structure against scale in data domains.
3. **Then debate C1–C5,** and write the one we choose into ALPHA.md with a test that can fail.
