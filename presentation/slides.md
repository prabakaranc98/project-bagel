---
marp: true
theme: learning-hour
paginate: true
size: 16:9
math: katex
footer: "Semantic Layers and the Agentic Data Stack"
---

<!-- _class: title hero -->
<!-- _paginate: false -->

<div class="series">Talk</div>

# Semantic Layers and the Agentic Data Stack

## For data and analytics engineering at enterprise scale

<div class="meta">
<div><b>Prabakaran Chandran</b><br>pracha.me</div>
</div>

<!--
Version 5, 2026-12-09: 25 slides in five parts, legible from the back of the room. See STORYBOARD.md.
-->

---

<!-- header: About me -->

# From decision science to foundation models and LLMs

## What I did, 2019 to now, and the road ahead

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/intro-timeline.svg"></div>
</div>

<p class="take">Each step moved closer to the question in this talk: how agents use what an organisation means.</p>

---

<!-- header: Agenda -->

# Six parts, from why to what comes next

## About twenty minutes, one slide a minute

<div class="rows">
<div class="hd">Part</div><div class="hd">Question it answers</div><div class="hd t">Slides</div>
<div class="n">Why</div><div>Why do agents get numbers wrong?</div><div class="t">4–5</div>
<div class="n">What</div><div>What is a semantic layer, who uses one, and what research says</div><div class="t">6–13</div>
<div class="n">Our system</div><div>How do we discover, check and serve a layer?</div><div class="t">14–17</div>
<div class="n">Results</div><div>What a checked layer did on DABstep</div><div class="t">18–21</div>
<div class="n">Scaling up</div><div>Larger estates: work in progress</div><div class="t">22</div>
<div class="n">Learnings</div><div>What we learned, what comes next</div><div class="t">23–25</div>
</div>

---

<!-- header: Why -->

# Clean SQL, no error, and still the wrong number

## One shop's January fees: the same agent, with and without the layer

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/hook-compare.svg"></div>
</div>

<p class="take">The rule that a payment pays every matching fee rule lives in the manual, in no table.</p>

<p class="src">Our build task in Harbor's container, gpt-6-luna</p>

<!-- Speaker: same agent, same data, no error, wrong number. Write the rule down once, check it, and the agent gets it right. -->

<!-- Footnote detail: Our build task in Harbor's container, gpt-6-luna · €424.95 in two runs without the layer · €666.71 over 522 payments, recomputed -->

---

# Agents fail on meaning, not on SQL

## One team: 21% to above 95% with a semantic layer first

<div class="grid chart">
<div class="cell fig"><img src="figures/svg-src/accuracy.svg"></div>
<div class="cell">

<p class="big">95%</p>

once skills send the agent to a semantic layer first.

<p class="ab">It failed on ambiguity, staleness and retrieval</p>

</div>
</div>

<p class="src">Anthropic 2026, "How Anthropic enables self-service data analytics with Claude", read in part</p>

<!-- One team, its own questions and product; not an independent result. Raw access to earlier queries moved accuracy under one point. -->

---

<!-- header: What -->

# A semantic layer is what the agent computes through

## The model chooses; the layer computes: seven parts from our own file

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/anatomy.svg"></div>
</div>

<p class="take">The key fixes the grain; every metric is computed from it, the same way each time.</p>

<p class="src">brains/dabstep/semantic_model.yaml, the payments dataset, in the Apache Ossie format</p>

<!-- fraud_rate is a ratio of sums, a share of euros as the manual defines it. Our file has no cumulative metric and no access policy. The model-chooses / layer-computes split is in the appendix; Ye 2026 (abstract read): compiled definitions reached the gold answer on every task they covered. -->

---

# Many formats, one anatomy

## What every semantic layer holds, and Ossie (formerly OSI) between formats

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/formats-anatomy.svg"></div>
</div>

<p class="take">Every format holds the same parts; we write ours in Ossie and convert it to the others.</p>

<p class="src">Each format's own documentation, read or read in part 2026-12-09 · ossie.apache.org: "previously known as Open Semantic Interchange (OSI)"</p>

<!-- Speaker notes: Snowflake infers join cardinality; Databricks metric views take their grain from the source; dbt MetricFlow joins semantic models through shared entity names; LookML joins views inside an explore. Ossie entered the Apache Incubator in July 2026 under its new name. Our DABstep layer as files and as a tree is in the appendix. -->

---

# Anatomy of agentic data analytics

## Five steps from question to answer, and where each fails

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/agentic-loop.svg"></div>
</div>

<p class="take">The model chooses; code computes and checks.</p>

<p class="src">Our synthesis of Anthropic 2026 and OpenAI 2026 (each read), and of our own harness</p>

<!-- The four failure kinds follow Anthropic's account (ambiguity, staleness, retrieval) plus the silent wrong number we saw on dbt tasks: the agent says it is done and the check still fails. -->

---

# Three words, three questions: number, meaning, action

## One shop's fees through three lenses; <mark>vendors blur the words</mark>

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/three-words.svg"></div>
</div>

<p class="src">Shankar 2026 (read in full); Databricks and Microsoft documentation; DABstep's manual, section 5</p>

<!-- Footnote detail: On DABstep, the manual as context alone gave 43%; with the semantic layer that computes its rule, 64–80% (slide 19) · context passages paraphrase the manual, section 5 · Shankar 2026 (read in full) · references 31, 41 · "run only by finance" is illustrative -->

---

# In a live data stack, context and definitions travel with the data

## IBM's streamhouse, redrawn; our two layers and one gap marked

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/streamhouse.svg"></div>
</div>

<p class="take">Context is attached as data flows; the number is computed where the agent asks.</p>

<p class="src">Aquino and Scapicchio 2026, IBM Think (read in full); figure redrawn, annotations ours</p>

<!-- IBM's page, "What is a streamhouse?", published 2026-10-22, read in full through a fetch tool. Its words: a streamhouse "continuously captures, transports, transforms, governs and serves the changing state of a business"; "metadata can be attached to datasets to describe their origin, ownership, meaning and permitted uses"; "consistent business definitions"; "the policies, metadata and business definitions applied earlier in the data flow can continue to accompany it"; it gives "applications and AI agents access to current, trusted context". The page never says "semantic layer"; mapping its metadata to our context layer and its business definitions to our semantic layer is our reading. "MCP, API, SQL" is a label on IBM's figure; the page's text does not mention MCP. Freshness is the gap: DABstep, ADE-bench and KramaBench are fixed snapshots, so nothing here tests a layer under streaming change. -->

---

# Case studies: four teams, four designs

## What each layer holds, how it stays fresh, and one telling figure

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/case-studies.svg"></div>
</div>

<p class="take">In-house teams refresh the layer with a model; Anthropic shows why: it decays.</p>

<p class="src">OpenAI 2026 (read in full); Anthropic 2026 (read in part); Meta and Hex, read in part through a fetch tool</p>

<!-- Meta: Analytics at Meta, Medium, 2026-03-30. Hex: its docs; "heavily prioritizes semantic models". Anthropic: the router narrows to "a few dozen curated files"; about 95% fell to about 65% in a month without upkeep. Quotes come from a fetch tool's extraction and were not checked by eye. -->

---

# Five nuances decide whether a layer helps

## Each seen in our own runs or in a source we read

<div class="grid text" style="grid-template-columns:1fr">
<div class="cell">

<table class="nu">
<tr><th>Nuance</th><th>What it looks like</th><th>Seen in</th></tr>
<tr><td>Described is not modelled</td><td>agents invent the thresholds and joins</td><td>OKF's Ossie use case</td></tr>
<tr><td>Optional means ignored</td><td>docs read 0.09 times a run; ours about once a trial</td><td>Fivetran; our records</td></tr>
<tr><td>Layers decay</td><td>about 95% fell to about 65% in a month without upkeep</td><td>Anthropic</td></tr>
<tr><td>A number is not a meaning</td><td>the manual alone gave 43% on DABstep</td><td>our runs</td></tr>
<tr><td>Test before trust</td><td>verified queries; our rule-23 gate</td><td>Snowflake, Databricks; ours</td></tr>
</table>

</div>
</div>

<p class="src">OKF, Fivetran 2026, Anthropic 2026, Snowflake and Databricks docs: each read in part; the rest from our records</p>

<!-- OKF's use case names the failure on described metrics: agents "invent the missing thresholds and joins". Fivetran: with the docs required, zero wrong answers. Verified queries: Snowflake's Verified Query Repository and Databricks Genie's trusted assets. -->

---

# Analytics after AGI: agents take over, step by step

## Shankar 2026: execution first, then decisions, then the choice of questions

<div class="grid gW">
<div class="cell fig"><img src="figures/svg-src/after-agi.svg"></div>
<div class="cell">

### For layers

The job moves from computing the answer to judging which question matters.

### Two results we read

Semantic content beats the same knowledge pasted into the prompt.

A 4 KB document of measures adds 17 to 23 points.

</div>
</div>

<p class="src">Shankar 2026, Full Stack Data Lab (read in full), figure redrawn · arXiv 2609.22259 and 2604.25149 (abstracts only)</p>

<!-- arXiv 2609.22259 (Ye 2026): a four-arm ablation on DABstep with four models; the semantic content raises hard-task accuracy most and beats the same knowledge pasted into the prompt. arXiv 2604.25149 (Rumiantsau and Fokeev 2026): on 100 questions, a 4 KB hand-written document of measures and conventions adds 17 to 23 points for three frontier models. Both abstracts only. Shankar: leading teams are finishing the first shift; testing the jobs that build the context layer is an open problem. -->

---

<!-- header: Our system -->

# Discover once, check, then compute on every task

## Our system: data, discovery, a gate, a bridge, the agent, the judge

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/architecture.svg"></div>
</div>

<p class="take">Discovery is the one-time cost; every task then reads, names and computes.</p>

<p class="src">Modules: bh ade-build · bh layer-check · bh inquire · bh results; Harbor 0.28</p>

<!-- Rule 23: a semantic layer is an Ossie file that loads, passes Apache's validator and converts to MetricFlow; anything else is a draft. Sol's ADE layer passes all three steps; DABstep has no conversion target yet; the KramaBench lake layers are drafts (no time column). The bridge, the Ossie layer map and the modules table are in the appendix. -->

---

# MADS: agents discover the layer, code admits it

## Eight stages, once per estate; <mark>OKF</mark> is the scratchpad, Ossie what graduates

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/mads.svg"></div>
</div>

<p class="take">Code decides what code can; agents debate the rest; only checked parts become the layer.</p>

<p class="src">Proposed design, DESIGN.md section 23</p>

<!-- Footnote detail: Proposed design, DESIGN.md section 23 · built: estate and lake readers, the sandbox, the builder, LayerEditor, bh layer-check · to build: OKF writers, a context skill, surfaces, freshness · per task the agent reads OKF's index and asks Ossie for metrics -->

---

# MADS at work on one real lake: KramaBench legal

## 131 files, one build, the real numbers at each stage

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/mads-krama.svg"></div>
</div>

<p class="take">Code found the structure; agents found what code cannot; the gate kept us honest.</p>

<p class="src">Our build, brains/kramabench/legal/build-built.json; DECISIONS.md 2026-12-09</p>

<!-- Before the reader fix all 323 fields were typed as text; the FTC files open with a title line and write numbers as "1,299". After it, 138 fields are integers. 80 parts proposed, 74 kept, 6 refuted; $0.0809. The two Massachusetts.csv files sit in the "State MSA Fraud and Other data" and "State MSA Identity Theft data" folders. The gate: valid Ossie, but MetricFlow needs a time column and names such as "# of Reports" break its naming, so the layer stays a draft under rule 23. -->

---

# At hundreds of tables, structure prunes the search

## An interviewer's question, answered with our own measurements

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/scale-answer.svg"></div>
</div>

<p class="take">The agent never sees all 8,347 columns: it holds an outline and asks for what the question names.</p>

<p class="src">Our measurements, no model: DECISIONS.md and DESIGN.md section 21.2</p>

<!-- Footnote detail: Our measurements, no model: DECISIONS.md 2026-12-09 and DESIGN.md 21.2 · TACO's questions were too noisy to score (8 of 40 sampled Seattle questions name Chinese places); we used its database only · KramaBench legal timed at 3.1 to 4.5 s KramaBench legal code discovery timed at 1.4 to 15.8 s on a heavily loaded machine (load average above 100), 2026-12-09. -->

---

<!-- header: Results -->

# On DABstep, a checked layer helped three ways

## Three experiments on one benchmark, and their verdicts

<div class="grid text" style="grid-template-columns:1fr">
<div class="cell">

<table class="exp">
<tr><th>Experiment</th><th>Benchmark</th><th>Result</th><th>Verdict</th></tr>
<tr><td>DABstep</td><td>445 questions</td><td>43% → 64–80%</td><td><span class="verdict-help">helped</span></td></tr>
<tr><td>Small models</td><td>120 test questions</td><td>within 7 points of gpt-6-luna</td><td><span class="verdict-help">helped</span></td></tr>
<tr><td>Learning loop</td><td>323 unseen questions</td><td>+7.9 points</td><td><span class="verdict-help">helped</span></td></tr>
</table>

</div>
</div>

<p class="src">Our runs, gpt-6-luna unless stated · larger estates are work in progress (slide 22)</p>

<!-- Intervals: DABstep v2 minus none on 413 questions never tuned on +21.5 [16.9, 25.9] by known verdicts; small models Inkling Mini +33 [24, 43], Qwen +31 [21, 41]; learning round 2 +7.9 [5.6, 10.4], round 3 three runs +6.5 [4.1, 9.0]; ADE clean, three attempts, 48 entries: documented +4.9 [-3.5, 14.6], Sol +4.9 [-5.6, 14.6]. KramaBench legal, no shortlist, realistic harness, two attempts: no layer 82%, code layer 82%, MADS layer 80%; files opened 5 against 2. The full table with build tasks and the first ADE run is in the appendix. -->

---

# Prose context is not enough; the layer computes the rule

## The full manual as text: 43%. With the semantic layer: 64–80%.

<div class="grid chart">
<div class="cell fig"><img src="figures/svg-src/dabstep-result.svg"></div>
<div class="cell">

<p class="big mid">43 → 64</p>

The agent reads the fee rule in the manual and still gets it wrong; the layer computes it.

</div>
</div>

<p class="src">Our runs, gpt-6-luna; every arm has the manual and readme; not an official score</p>

<!-- Footnote detail: Our runs, gpt-6-luna, one attempt; not an official score · every arm receives the manual and readme as documents · ranges run from known verdicts to our judge; interval +16.9 to +25.9 · outside agents: Adyen, DABstep public task scores v2 minus none on 413 questions never used for tuning: +21.5 [16.9, 25.9] by known verdicts, +36.8 with our judge; all on hard, fee questions. -->

---

# With the layer, small models come within 7 points

## Because the layer does the fee logic they get wrong

<div class="grid chart">
<div class="cell fig"><img src="figures/svg-src/small-models-test.svg"></div>
<div class="cell">

Without the layer, small models misread the fee wildcard and run out of steps.

</div>
</div>

<p class="src">Our runs through OpenRouter, DABstep's frozen test set of 120 questions</p>

<!-- Footnote detail: Our runs through OpenRouter, one attempt each · intervals: Inkling Mini +24 to +43, Qwen +21 to +41 · small models ran layer v3, gpt-6-luna v2, which computes the same Inkling Mini +33 [24, 43], Qwen +31 [21, 41] by known verdicts; Inkling Mini stopped by a limit 37% to 3%, fee wildcard misread 46% to 7%. -->

---

# The layer learned from its own traces: +7.9 points

## Two rounds on 90 questions, tested on 323 it never saw

<div class="grid chart">
<div class="cell fig"><img src="figures/svg-src/learning-delta.svg"></div>
<div class="cell">

As much as our hand-made layer gained, learned from wrong answers alone.

</div>
</div>

<p class="src">Our runs, gpt-6-luna; protocol in EVAL.md section 5.1</p>

<!-- Footnote detail: Our runs, gpt-6-luna, 2,907 answers · lines are 95% paired intervals, by known verdicts · round 3, three runs: +6.5 (+4.1 to +9.0) · EVAL.md section 5.1 Round 2 +7.9 [5.6, 10.4]; hand-made layer +5.5; round 3, three runs, +6.5 [4.1, 9.0]. -->

---

<!-- header: Scaling up, work in progress -->

# Scaling up: from 5 tables to thousands, in progress

## What each tests, what we built, and the first signal

<div class="grid text" style="grid-template-columns:1fr">
<div class="cell">

<table class="exp">
<tr><th>Benchmark</th><th>Estate and work</th><th>What we built for it</th><th>First signal</th></tr>
<tr><td>ADE-bench</td><td>7 dbt projects; build models</td><td>one-time layers; dbt bridge</td><td>+5, inside the noise</td></tr>
<tr><td>KramaBench</td><td>131 files; answer</td><td>lake discovery; a fair test</td><td>same accuracy; files 5 → 2</td></tr>
<tr><td>TACO</td><td>163–2,516 tables</td><td>discovery at scale</td><td>4,368 columns in 15 s</td></tr>
<tr><td>Next</td><td>BEAVER, LiveSQLBench</td><td>a larger fair estate</td><td><span class="verdict-open">to choose</span></td></tr>
</table>

</div>
</div>

<p class="take">DABstep shows a checked layer works; at scale we first had to make the test fair.</p>

<p class="src">Our runs; ADE-bench and KramaBench through Harbor · TACO's questions failed our quality check, so only its data was used</p>

<!-- Detail: ADE-bench clean protocol, three attempts, 48 entries, 144 trials an arm (a fourth attempt is running): documented +4.9 [-3.5, 14.6], Sol +4.9 [-5.6, 14.6]; the smallest gain 33 tasks can detect here is about 17 points; dbt's own skills on ADE-bench went 56% to 58.5% (read in part). KramaBench legal, our no-shortlist variant, complete (two attempts, 60 trials an arm): no layer 82% (exact 76%), code layer 82% (78%), MADS layer 80% (74%); median files opened 5, 2, 2. TACO: 8 of 40 sampled Seattle questions name Chinese places; the Seattle database was used to time discovery. data-eng-bench (579 tables) is in the backlog. -->

---

<!-- header: Learnings -->

# Five things we learned from these experiments

## Each from a result, or from a fault in our own test

<div class="learn">
<div><span>1</span>A layer helps when it computes what the agent cannot get otherwise</div>
<div><span>2</span>Context as prose is not enough</div>
<div><span>3</span>Agents ignore an optional layer, so make it the default path</div>
<div><span>4</span>Check the harness before trusting a null</div>
<div><span>5</span>Run arms side by side: time alone made a 12-point swing</div>
</div>

<p class="src">From slides 17 to 21 and the records in DECISIONS.md</p>

---

# Next: both layers, for answering and for building

## They complement each other; four arms, measured at three scales

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/next-experiment.svg"></div>
</div>

<p class="take">Our bet: the semantic layer's check before “done” is what silent dbt failures lack.</p>

<p class="open">Still open: find rules, not only structure · keep layers true as data changes · check statements about actions</p>

<p class="src">Proposed, DESIGN.md section 22</p>

<!-- Footnote detail: Proposed, DESIGN.md section 22 · dbt's ADE-bench write-up asks "which architectural configurations are best. So how do you build a benchmark to answer that?" (read in part) · dbt scopes its semantic layer to answering, not building (dbt-agent-skills, read) · the OKF link follows OKF's own Ossie use case -->

---

<!-- _class: closing -->
# Three ideas to keep

## Semantic Layers and the Agentic Data Stack

<div class="grid g3 text">
<div>A layer helps when it computes the rule<span>The manual alone gave 43%; computing its rule, 64–80%.</span></div>
<div>Make the layer the default path, and gate it<span>Agents skip optional context; rule 23 decides what counts.</span></div>
<div>Test fairly before you conclude<span>Arms side by side, one frozen copy, a checked harness.</span></div>
</div>

---

<!-- header: References -->

<!-- _class: refs -->
# References

## Sources cited so far, with how far each was read

<ul>
<li>Ai, Y. (2026). Bounded semantic planning and deterministic compilation for reliable enterprise text-to-SQL. arXiv:2608.16663. Abstract read.</li>
<li>Apache Ossie (incubating). (2026). ossie.apache.org. Home page read.</li>
<li>Aquino, J., &amp; Scapicchio, M. (2026, October 22). What is a streamhouse? <i>IBM Think</i>. Read in full.</li>
<li>Adyen with Hugging Face. (2025). DABstep: Data Agent Benchmark for multi-step reasoning. Data, scorer and manual read.</li>
<li>dbt Labs. ADE-bench. GitHub. README and design post read in part.</li>
<li>Chang, C., Peng, C., Leder, J., Jiao, J., &amp; Cherry, J. (2026, June 3). How Anthropic enables self-service data analytics with Claude. <i>Anthropic</i>. Read in part.</li>
<li>Davletiyarov, B., Khan, J. A., &amp; Bartolini, A. (2026). Symbolic separation: grounding deep agents in knowledge graphs for trustworthy operational data analytics. arXiv:2609.17107. Abstract read.</li>
<li>Kim, H. J., Khoeurn, S., &amp; Yoon, Y. J. (2026). A semantic-layer-mediated agent for natural language to SQL over heterogeneous enterprise databases. arXiv:2606.31041. Abstract read.</li>
<li>Harbor framework. harborframework.com. Docs and adapters read in part.</li>
<li>Matson, J. (2026, June 8). The surprising truth about AI-native semantic layers. <i>MotherDuck</i>. Read in full; its own result.</li>
<li>Prime Intellect. verifiers. GitHub. README and Harbor page read in part.</li>
<li>Rumiantsau, M., &amp; Fokeev, I. (2026). Semantic layers for reliable LLM-powered data analytics. arXiv:2604.25149. Abstract read.</li>
<li>Shankar, S. (2026, November 30). What happens to data analytics after AGI? <i>Full Stack Data Lab, Carnegie Mellon University</i>. Read in full.</li>
<li>Snowflake Labs. data-eng-bench. GitHub README. Read in part.</li>
<li>Vasirani, M., &amp; Joseph, C. (2026, June 19). How we built an internal data analytics agent. <i>GitHub Blog</i>. Read through a fetch summary.</li>
<li>Xu, B., Suresh, A., &amp; Tang, E. (2026, January 29). Inside OpenAI's in-house data agent. <i>OpenAI</i>. Read in full.</li>
<li>Ye, Q. (2026). Which part of the context layer does the work? arXiv:2609.22259. Abstract read.</li>
<li>Zeng, Z., et al. (2026). Freehand: The bitter lesson comes to agent harnesses. arXiv:2612.02442. README read; paper not read.</li>
</ul>

---

<!-- _class: divider -->
<!-- header: Appendix -->

# Appendix

## The field in detail, first principles, and more results

---

# What a semantic layer looks like: one file, a tree of meaning

## Our DABstep layer: its files, and what the file holds

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/layer-tree.svg"></div>
</div>

<p class="take">The agent reads the tree, names a metric, and the compiler writes the SQL.</p>

<p class="src">brains/dabstep/semantic_model.yaml, Apache Ossie format · the context folder follows OKF and is planned</p>

<!-- Speaker notes: the five tables are the raw data; the three computed datasets are SQL views the layer defines, chained so that payment_fees applies every matching fee rule; total_fees is a metric on payment_fees. Relationships carry their cardinality. Each field has a name, an SQL expression, a type and, for time fields, is_time. The context folder would hold OKF concepts that point back into this file by metric and field name, at a pinned version. -->

---

# Scaling up: what a fair test of a layer needs

## KramaBench, 131 files: three faults in our own test, then the result

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/krama-check.svg"></div>
</div>

<p class="take">Check the harness first; then the layer gave the same answers from 2 files instead of 5.</p>

<p class="src">KramaBench legal, our variant without the file shortlist; two attempts, 60 trials an arm</p>

<!-- Footnote detail: KramaBench legal; our variant without the shortlist is labelled ours, never KramaBench's score · pilot, before the fixes: no layer 76.7%, code draft 73.3%, −3.3 [−20.0, +13.3], kept and not interpreted · the fair run, complete (two attempts, 60 trials an arm): no layer 82% (exact 76%), code layer 82% (78%), MADS layer 80% (74%); paired differences 0 to +1.7, inside the noise; median files opened 5, 2, 2; tokens 39k, 87k, 103k -->

---

# On dbt tasks, +5 points, still inside the noise

## ADE-bench: arms side by side from one frozen copy

<div class="grid chart">
<div class="cell fig"><img src="figures/svg-src/ade-clean.svg"></div>
<div class="cell">

<p class="big">+5</p>

points with Sol’s layer, +4 with the documented one; inside the noise.



</div>
</div>

<p class="src">ADE-bench under Harbor; three attempts, arms side by side from one frozen copy</p>

<!-- Footnote detail: Three attempts, 48 entries (39 base tasks), 144 trials an arm after rerunning 36 that failed to start; a fourth attempt failed to start during a network outage and is running again · pass rates: no layer 59.7%, documented 64.6%, Sol 64.6% · documented +4.9 [−3.5, +14.6], Sol +4.9 [−5.6, +14.6] · pass@2 with a layer 79% against pass@1 69–72%: choosing among attempts has room · dbt’s own skills on ADE-bench: 56% → 58.5% (read in part) · the old protocol, arms at different times, gave +12.1 for the same agent against itself. -->

---

# The model chooses; the semantic layer computes

## Names in, <mark>checked SQL</mark> out: metrics, dimensions and joins defined once

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/neuro-symbolic.svg"></div>
</div>

<p class="take">Judgement stays with the model; what can be computed is computed the same way every time.</p>

<p class="src">Our design, tested on DABstep in this talk · Ye 2026, arXiv:2609.22259 (abstract read): compiled definitions reached the gold answer on every task they covered</p>

---

# A layer is authored or discovered, then used

## Written by people or found by agents; used the same way

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/built-used.svg"></div>
</div>

<p class="take">Either way, the agent names metrics and the compiler writes the SQL.</p>

<p class="src">Formats: dbt, Looker and Snowflake documentation, references 26, 33 and 36, and Apache Ossie · verified queries: Google's docs, reference 38, and Snowflake's, read in part · our builder and bridge: slides 13 and 14</p>

---

# Every platform ships a layer; agents pick a first path

## Semantic layer first, or retrieval over metadata and docs

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/industry.svg"></div>
</div>

<p class="take">In-house teams let a model refresh the layer; vendors have people write it.</p>

<p class="src">Vendors' documentation and company posts, read in part, 2026-12-09</p>

<!-- Platforms: references 26 to 43, checked 2026-12-09. Companies: all rows read in part through a fetch tool's extraction, quotes not checked by eye; Meta from Analytics at Meta's Medium post, 2026-03-30. Omni also routes through its semantic layer. Replit: no published layer found; its agent explores the schema. The full tables are in the appendix. -->

---

# Every large platform now ships a semantic layer

## Snowflake, Databricks, dbt, Google and Microsoft, side by side

<div class="grid text" style="grid-template-columns:1fr">
<div class="cell">

| Platform | Semantic layer | Context for agents | Agent |
|---|---|---|---|
| Snowflake | semantic views | Horizon Context | Cortex Agents, CoCo |
| Databricks | metric views | Genie Ontology (preview) | Genie Agents |
| dbt Labs | MetricFlow | Agents Schema | dbt Wizard, via MCP |
| Google | LookML | Knowledge Catalog | Conversational Analytics |
| Microsoft | Power BI semantic models | Fabric IQ ontology (preview) | Fabric data agent |

</div>
</div>

<p class="src">Each vendor's own documentation and blogs, read 2026-12-09, references 26 to 43 · dbt Labs 2026, its own benchmark: Semantic Layer 98–100% against text-to-SQL 84–90% on 11 questions, read in part; not ADE-bench</p>

---

# Company data agents: semantic layer first, or retrieval

## What their layers hold, how they are kept, how agents use them

<div class="grid text" style="grid-template-columns:1fr">
<div class="cell">

<table class="who">
<tr><th></th><th>Company</th><th>Holds</th><th>Kept by</th><th>Agent</th></tr>
<tr><td rowspan="4" class="grp sem"><span>semantic layer first</span></td><td><b>Anthropic</b></td><td>metrics, skills</td><td>Claude drafts, people own</td><td>layer first</td></tr>
<tr><td>Hex</td><td>semantic models</td><td>admins, repo sync</td><td>models first</td></tr>
<tr><td>Databricks Genie</td><td>joins, SQL, examples</td><td>editors, feedback</td><td>trusted SQL</td></tr>
<tr><td>Snowflake Cortex</td><td>semantic view, verified SQL</td><td>YAML; people verify</td><td>reads the view</td></tr>
<tr><td rowspan="3" class="grp ret"><span>retrieval</span></td><td><b>OpenAI</b></td><td>schema, lineage, memory</td><td>a daily pipeline</td><td>retrieval</td></tr>
<tr><td>Meta</td><td>query history, cookbooks</td><td>models read every query</td><td>gathers first</td></tr>
<tr><td>Ramp</td><td>metadata, owners' docs</td><td>owners; dbt tests</td><td>indexed fetch</td></tr>
</table>

</div>
</div>

<p class="take">In-house teams let a model refresh the layer; vendors have people write it.</p>

<p class="src">Each company's own posts and docs, all read in part through a fetch tool, quotes not checked by eye · Meta: Analytics at Meta, Medium, 2026-03-30 · Omni also routes through its semantic layer · Replit: no published layer found; its agent explores the schema</p>

---

# The agentic stack puts meaning between agent and data

## Who works, what the data means, and the stack teams already have

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/stack.svg"></div>
</div>

<p class="take">The meaning band is the subject of this talk: built from the data, checked on it, read by the agent.</p>

<p class="src">Our map · the layers follow Anthropic 2026 and OpenAI 2026</p>

---

# Our layer: one Apache Ossie file, tested on the data

## The DABstep layer: five tables, and three fee queries built on them

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/layer-map.svg"></div>
</div>

<p class="take">The layer holds rules, never answers; each query is tested on the data before it is kept.</p>

<p class="src">brains/dabstep/semantic_model.yaml, version 3, drawn from the file · Apache Ossie (incubating), a vendor-neutral YAML format; home page read, its validator run</p>

---

# The bridge brings the layer into the agent's sandbox

## Harbor builds and judges the task; our harness only adds the layer

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/bridge-flow.svg"></div>
</div>

<p class="take">The agent sees an outline first, then asks for any part; it never sees a task's tests.</p>

<p class="src">Our harness and its semantic bridge · Harbor 0.28, run on DABstep and ADE-bench</p>

---

# What helped became modules; a gate decides what counts

## Every number regenerates; rule 23 says what a semantic layer is

<div class="grid text" style="grid-template-columns:1fr">
<div class="cell">

<table class="mods">
<tr><th>Module</th><th>What it does</th><th>Run it</th></tr>
<tr><td>Layer and checks</td><td>one Ossie file, tested on the data</td><td><code>bh semantic check</code></td></tr>
<tr><td>Discovery</td><td>MADS: code, proposers, a critic</td><td><code>bh ade-build</code></td></tr>
<tr><td>Semantic bridge</td><td>outline, describe, query</td><td><code>bh inquire</code></td></tr>
<tr><td>Layer check</td><td>rule 23's three steps</td><td><code>bh layer-check</code></td></tr>
<tr><td>Records</td><td>layers, verdicts, cost, one page</td><td><code>bh results</code></td></tr>
</table>

<div class="rule23"><b>Rule 23.</b> A semantic layer is an Ossie file that loads, passes Apache's validator and converts to MetricFlow; anything else is a draft.
<div class="chips"><span class="chip ok">Sol's ADE layer: passes all three</span><span class="chip">DABstep: no target yet</span><span class="chip warn">KramaBench lakes: drafts</span></div></div>

</div>
</div>

<p class="src">Our repository; results/index.html regenerates from runs/ with no model call · rule 23 in AGENTS.md · KramaBench lake layers have no time column, so MetricFlow can define no measure · DABstep has no dbt project to convert into</p>

---

# The layer helped on DABstep; dbt is still open

## Every experiment, its arms and its verdict; 95% paired intervals

<div class="grid text" style="grid-template-columns:1fr">
<div class="cell">

<table class="exp">
<tr><th>Experiment</th><th>Tasks</th><th>Arms</th><th>Model, tries</th><th>Result, 95% interval</th><th>Verdict</th></tr>
<tr><td>DABstep</td><td>445</td><td>none, layer</td><td>luna, 1</td><td>+21.5 [16.9, 25.9]</td><td><span class="verdict-help">helped</span></td></tr>
<tr><td>Small models</td><td>120</td><td>none, layer</td><td>small, 1</td><td>+33 [24, 43]</td><td><span class="verdict-help">helped</span></td></tr>
<tr><td>Learning loop</td><td>323</td><td>start, learned</td><td>luna, 3</td><td>+6.5 [4.1, 9.0]</td><td><span class="verdict-help">helped</span></td></tr>
<tr><td>Build tasks</td><td>4 + 7</td><td>none, layer</td><td>luna, 1</td><td>1 → 4 of 4; 7 → 7</td><td><span class="verdict-help">hard only</span></td></tr>
<tr><td>ADE, first run</td><td>33</td><td>none, 6 layers</td><td>luna, 1–2</td><td>+1.8 to +6.3, span 0</td><td><span class="verdict-open">inconclusive</span></td></tr>
<tr><td>ADE, clean run</td><td>39 of 60</td><td>none, 2 layers</td><td>luna, 4</td><td>+4.9 [−5.6, 14.6]</td><td><span class="verdict-open">not proven</span></td></tr>
<tr><td>KramaBench</td><td>131 files</td><td>none, code, MADS</td><td>luna, 2</td><td>82 / 82 / 80%; files 5 → 2</td><td><span class="verdict-open">navigation</span></td></tr>
</table>

</div>
</div>

<p class="src">luna is gpt-6-luna · DABstep: v2 minus none, 413 questions never tuned on · small models: Inkling Mini; Qwen +31 [21, 41] · ADE: first run confounded by run time; clean run, three attempts, 39 of 60 base tasks (48 with variants)</p>

---

# Our results have limits, and three problems stay open

## What we have not shown, and what is left to solve

<div class="grid g2 text lg div">
<div class="cell">

### Not shown

- Mostly one model
- Fees are DABstep's one logic family
- dbt: about +5, not yet proven
- No official score

</div>
<div class="cell">

### Open

- **Build:** find rules, not only structure
- **Keep:** stay true as data changes
- **Trust:** check a statement about an action

</div>
</div>

<p class="take">Next for dbt: through MetricFlow, a 30-day rolling total is 834; a naive SUM, 886,234.</p>

<p class="src">Our results · Shankar 2026 (read in full) · MotherDuck 2026, its own result · dbt bridge prototype, runs/dbt-bridge-prototype/: dbt parse accepted 35 of 35 layers, MetricFlow validated 30; not yet measured on ADE</p>

---

# Agents build the layer; code checks every part

## Code profiles, <mark>proposers</mark> add meaning, a critic refutes, checks admit

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/build-flow.svg"></div>
</div>

<p class="take">Six dbt projects got a layer for $0.33; programs found 3× the joins of one query at a time.</p>

<p class="src">Our builder, alpha A17; it never reads a ticket, its tests or its solution · GPT-6.2 Sol's six one-time layers: $6.61, all pass Ossie's validator, 0.70 on our checklist against 0.63 for gpt-6-luna; fields still thin, 13% described</p>

---

# With the layer, fewer queries and fewer misreadings

## gpt-6-luna on 36 tuning questions; small models on the frozen test set

<div class="grid chart">
<div class="cell fig"><img src="figures/svg-src/trace-work.svg"></div>
<div class="cell">

### Small models, test set

Inkling Mini stopped by a limit: 37% → 3%

Fee wildcard misread: 46% → 7%; Qwen 39% → 18%

<p class="ab">The layer says an empty rule field matches anything</p>

</div>
</div>

<p class="src">Our traces, read by script, notebooks/trace-patterns/ · gpt-6-luna: one run per condition, on the questions we tuned on · small models: test traces read as totals only</p>

---

# On dbt tasks, noise moved more than any layer

## dbt expects the gains “from more context”; 33 tasks, paired by task

<div class="grid chart" style="grid-template-columns:1.75fr 1fr">
<div class="cell fig"><img src="figures/svg-src/ade-delta.svg"></div>
<div class="cell">

<p class="big">+12</p>

points from rerunning the same agent an hour later, no code changed.

<p class="ab">With a layer the first edit came after 4.2 commands, not 6.5. Every failure was silent.</p>

<p class="note">Clean rerun, 39 tasks (48 with variants) × 3 attempts × 3 arms: documented +4.9, Sol +4.9, both inside the noise</p>

</div>
</div>

<p class="src">dbt Labs, ADE-bench write-up, read in part; it tested no layer · lines are 95% paired intervals; layer rows ran at their own times · detectable gain: 18 points with 1 attempt on 33 tasks, 9 with 4, 7.5 with all 48 entries and 4 · Fivetran 2026 saw optional docs read 0.09 times a run, not on ADE-bench</p>

<!-- Speaker: only 16 of the 33 tasks can move a difference: 11 always pass and 6 always fail. Run side by side, no layer and discover both gave 23 of 33. The clean rerun: no layer, documented and Sol's layer, side by side from one frozen copy. -->

---

# Frontier teams add a context layer, kept by agents

## Three first-hand accounts, as each team describes its own system

<div class="grid g3 text">
<div class="cell">

<img src="figures/sources/anthropic-self-service.png" style="width:100%; border-radius:6px; outline:1px solid #dfe3d8; margin-bottom:14px">

**Anthropic.** Skills that route to a semantic layer.

</div>
<div class="cell">

<img src="figures/sources/motherduck-semantic-layers.png" style="width:100%; border-radius:6px; outline:1px solid #dfe3d8; margin-bottom:14px">

**MotherDuck.** A layer a model wrote, tuned on questions.

</div>
<div class="cell">

<img src="figures/sources/github-qubot.png" style="width:100%; border-radius:6px; outline:1px solid #dfe3d8; margin-bottom:14px">

**GitHub.** Context as markdown, by data tier.

</div>
</div>

<p class="src">Snapshots of the three articles, June 2026, each read · OpenAI's account is in the appendix</p>

---

# Agents fail on ambiguity, staleness and retrieval

## Three causes behind most wrong answers, as one team reports them

<div class="grid g3 text lg div">
<div class="cell">

### Ambiguity

Many plausible fields for one concept, such as an active user.

<p class="note">Fix: fewer, governed sources of truth</p>

</div>
<div class="cell">

### Staleness

Definitions change; what the agent knows does not.

<p class="note">Fix: maintenance and validation</p>

</div>
<div class="cell">

### Retrieval

The answer exists; the agent does not find it.

<p class="note">Fix: skills that route the search</p>

</div>
</div>

<p class="src">Anthropic 2026, "How Anthropic enables self-service data analytics with Claude" · one team's account of its own system</p>

---

# The layer does the fee logic small models get wrong

## Totals from traces of the frozen test set, read by script

<div class="grid text" style="grid-template-columns:1fr">
<div class="cell">

| A question | Qwen, none | Qwen, layer | Inkling, none | Inkling, layer |
|---|---|---|---|---|
| SQL queries | 14.1 | 8.4 | 18.3 | 6.6 |
| Stopped by a limit | 14% | 3% | 37% | 3% |
| Fee wildcard misread | 39% | 18% | 46% | 7% |
| Tokens read | 134k | 79k | 242k | 103k |

</div>
</div>

<p class="take">The layer says an empty rule field matches anything; without it, small models guess.</p>

<p class="src">Our traces, notebooks/trace-patterns/small_models_layer.py · test traces read as totals only · on development, Qwen skipped the layer's description in 7 of 36 runs</p>

---

# A layer speeds the first edit; failures stay silent

## Means per trial on 33 evaluation tasks, from every trace, as totals

<div class="grid gW text">
<div class="cell">

| A trial | None | Found | Documented |
|---|---|---|---|
| Commands run | 14.9 | 11.4 | 11.2 |
| Before the first edit | 6.5 | 4.5 | 4.2 |
| Commands that failed | 2.0 | 1.7 | 1.5 |
| Reads of the layer | 0 | 1.2 | 0.9 |

</div>
<div class="cell caveat">

### Silent

Every failing agent said it was done. None hit a cap. A layer may matter most as a check before "done".

<p class="note">Fivetran saw the same: docs available but optional, read 0.09 times a run (2026)</p>

</div>
</div>

<p class="src">Our traces, ade_reasoning.py and ade_variance.py · built per task: 10.0 commands, 4.2 before the first edit · Kohlleffel 2026, Fivetran, five interfaces to one dbt project, read in part; not ADE-bench</p>

---

# We write our layer in Apache Ossie, an open format

## Formerly Open Semantic Interchange; a vendor-neutral YAML specification

<div class="grid gW text">
<div class="cell">

### What it is

A vendor-neutral YAML specification for metrics, dimensions and joins, so that every tool and agent reads one definition. Apache 2.0.

### Why it matters here

A format to read and write, in place of inventing one.

</div>
<div class="cell caveat">

### Not yet

We have read its home page and run its validator; not the whole specification. It covers the semantic layer, not context.

</div>
</div>

<p class="src">Apache Ossie (incubating), ossie.apache.org · home page read</p>

<!-- Which vendors have joined is from a scout and not verified. -->

---

# We judge by the benchmark's own verdicts wherever they are known

## Its 2,331 public scored submissions, folded into one table

<div class="grid g3 text">
<div class="cell panel">

### How

Where a public submission gave the same answer as ours, its score is the benchmark's verdict on ours.

</div>
<div class="cell panel">

### Our own judge

It never failed an answer the benchmark passed. It passed about one in seven that it failed.

</div>
<div class="cell caveat">

### Why a range

Some answers were never submitted. The low end counts known verdicts; the high end adds our judge's.

</div>
</div>

<p class="src">Adyen, DABstep public task scores (read, as totals) · our comparison on 3,073 public answers</p>

---

# On dbt tasks, the layer must cover the models and speak dbt

## What the probes and traces of ADE-bench showed, and what we changed

<div class="grid gW text">
<div class="cell">

| Gap | Measured | Change |
|---|---|---|
| Coverage | 29 of 54 tables tasks touched | dbt models built first: 55 of 55 |
| Visibility | no note reached the first message | notes shown; the ticket's tables first |
| Meaning | 3% of fields described; 63% by hand | validator and compiler as tools; a larger builder |
| Form | a table outline, not dbt's own | an Ossie-to-MetricFlow bridge, next |

</div>
<div class="cell caveat">

### Not the fix

Self-discovery by the solver: +2 points at twice the tokens.

</div>
</div>

<p class="src">Our probes on 15 learning tasks · Apache Ossie validator · apache/ossie-converters (dbt), read in part</p>

---

# It knew the tables; nobody had written down the rule

## The manual says a payment pays every fee rule that matches it

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/walk-hook-2.svg"></div>
</div>

<p class="src">DABstep manual (read); our trace: the agent matched the rules right and charged one rule a payment</p>

<!-- Speaker: the meaning lives in prose and in people's heads. The schema cannot say "sum every matching rule". -->

---

# Write the rule down once, check it, and the same agent gets it right

## The layer holds the rule as a dataset, tested on the data

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/walk-hook-3.svg"></div>
</div>

<p class="src">Our layer, Apache Ossie format; €666.71 over 522 payments and 903 rule matches, recomputed 2026-12-09 · our learning loop found the same rule from verdicts alone</p>

<!-- Speaker: this is the whole talk in one picture. The rest asks: does it hold on a benchmark, for small models, can agents build the layer, and where does it fail. -->

---

# The gain holds on 413 questions never used for tuning

## Paired differences in points, with 95% intervals

<div class="grid gT3">
<div class="cell fig"><img src="figures/svg-src/dabstep-delta.svg"></div>
<div class="cell">

### The layer

Version 0, written before any question was read: +17 to +26 points.

</div>
<div class="cell">

### The fix

Version 2 adds +5 to +11 points more; both intervals sit above zero.

</div>
<div class="cell caveat">

### Caveat

The 32 questions we tuned on are left out here. On them the gain is larger.

</div>
</div>

<p class="src">Our runs · intervals from resampling questions</p>

<!-- Draft. -->

---

# Five sections go from the problem to what is still open

## The question each section answers

<div class="rows">
<div class="hd">Section</div><div class="hd">Question it answers</div><div class="hd t">Time</div>
<div class="n">The problem</div><div>Why does an agent that writes correct SQL still give wrong answers on a large estate?</div><div class="t">6 min</div>
<div class="n">What enterprises do today</div><div>What do Snowflake, Databricks and others ship for agents on data, and where do they agree?</div><div class="t">8 min</div>
<div class="n">First principles</div><div>What must an agentic data stack hold for analytics engineering to scale?</div><div class="t">10 min</div>
<div class="n">Our experiment</div><div>Can an agent build that layer, and does it help on a realistic estate?</div><div class="t">10 min</div>
<div class="n">What is still open</div><div>Which problems remain once agents execute, and who is working on them?</div><div class="t">6 min</div>
</div>

<!--
Times are for a 40-minute talk and scale with the slot. Two things meet in this talk: analytics becoming engineering, and agents arriving.
-->

---

# The problem has four parts: the estate, its meaning, the agent, the check

## What has to exist before an agent can do analytics work

<div class="grid" style="grid-template-columns:1fr; grid-template-rows:minmax(0,1fr) auto">
<div class="cell fig"><img src="figures/svg-src/problem-parts.svg"></div>
<div class="cell"><p class="figline">The agent can do the work. What it lacks is what the data means, and a check that it does not run itself.</p></div>
</div>

<p class="src">Our framing of the problem</p>

<!-- Draft. Walk left to right. The second block is the subject of the talk. -->

---

# Agents take over execution first, then decisions, then the choice of questions

## Who leads each level of analytics, across three shifts

<div class="grid" style="grid-template-columns:1fr; grid-template-rows:minmax(0,1fr) auto">
<div class="cell fig"><img src="figures/svg-src/left-shifts.svg"></div>
<div class="cell"><p class="figline">Leading teams are finishing the first shift. There, work broke on messy data more than on agent mistakes.</p></div>
</div>

<p class="src">Shankar 2026, Full Stack Data Lab · the source's figure, redrawn</p>

<!-- Draft. Once agents execute, what the agent knows about the business is the limit. -->

---

# The failures grow with the size of the estate

## Thousands of tables, many sources and many destinations

<div class="grid g3 text">
<div class="cell panel">

### Choosing

With hundreds of plausible fields among possibly millions, the agent cannot pick the right one.

</div>
<div class="cell panel">

### Finding

The answer exists and is documented, and the agent does not find it. One team routes it to a few dozen curated files.

</div>
<div class="cell line">

### Still to show

<span class="ph">[estate sizes of public benchmarks, once confirmed]</span>

</div>
</div>

<p class="src">Anthropic 2026, "How Anthropic enables self-service data analytics with Claude"</p>

<!-- Draft. This is the crux: a small estate can be read whole, so a layer should show little there. -->

---

# Since 2018 analytics moved from a tool to a system, then to agents

## How the industry changed, from warehouses to analytics engineering to agents

<div class="grid text" style="grid-template-columns:1fr">
<div class="cell">

<div class="strip">
<div style="flex:1"><b>Before 2018</b><span>Each BI tool carries its own semantic layer: universes, LookML</span></div>
<div style="flex:1"><b>2018 to 2019</b><span>The analytics engineer is named, and analytics becomes engineering</span></div>
<div style="flex:1"><b>2022 to 2023</b><span>The semantic layer becomes a product of its own: dbt Semantic Layer, MetricFlow</span></div>
<div style="flex:1"><b>2025</b><span>Agents reach the stack, and a shared format begins</span></div>
<div style="flex:1" class="on"><b>2026</b><span>Context layers and agents ship on every platform; the shared format moves to Apache</span></div>
</div>

</div>
<div class="cell">

<p class="figline">The semantic layer left the BI tool, became shared, and now serves agents.</p>

</div>
</div>

<p class="src">dbt Labs 2019, 2022, 2023, 2025 · Apache Ossie 2026 · gathered by a scout; not yet verified by us</p>

<!-- Draft from scout candidates. Verify each date on its primary page before sharing. -->

---

# OpenAI stacks six layers of context and rebuilds them every day

## How it is built: sources, upkeep, layer, access, checks

<div class="grid" style="grid-template-columns:1fr; grid-template-rows:minmax(0,1fr) auto">
<div class="cell fig"><img src="figures/svg-src/decode-openai.svg"></div>
<div class="cell"><p class="figline"><b>What to take from it:</b> a table's meaning lives in the code that builds it, more than in its schema.</p></div>
</div>

<p class="src">Xu, Suresh &amp; Tang 2026, OpenAI, "Inside OpenAI's in-house data agent" · read in full · our drawing</p>

<!-- Draft. Their three lessons: fewer tools, guide the goal and not the path, meaning lives in code. -->

---

# Anthropic routes every question to a semantic layer first

## How it is built: sources, upkeep, layer, access, checks

<div class="grid" style="grid-template-columns:1fr; grid-template-rows:minmax(0,1fr) auto">
<div class="cell fig"><img src="figures/svg-src/decode-anthropic.svg"></div>
<div class="cell"><p class="figline"><b>What to take from it:</b> the layer is procedure as much as knowledge: which source to consult, and in what order.</p></div>
</div>

<p class="src">Anthropic 2026, "How Anthropic enables self-service data analytics with Claude" · read in part · our drawing</p>

<!-- Draft. Every answer carries a footer naming the tier it came from. -->

---

# Hex rates every item in a knowledge graph it rebuilds nightly

## How it is built: sources, upkeep, layer, access, checks

<div class="grid" style="grid-template-columns:1fr; grid-template-rows:minmax(0,1fr) auto">
<div class="cell fig"><img src="figures/svg-src/decode-hex.svg"></div>
<div class="cell"><p class="figline"><b>What to take from it:</b> knowledge is rated, and the rating can go down. We could not read Hex first-hand.</p></div>
</div>

<p class="src">Hex 2026, Knowledge Engine and Evals posts · as reported in Shankar 2026 and gathered by a scout; not yet verified by us</p>

<!-- Draft. Read Hex's two posts first-hand before this slide is shared. -->

---

# MotherDuck lets a model write the layer, tuned on the questions

## How it is built: sources, upkeep, layer, access, checks

<div class="grid" style="grid-template-columns:1fr; grid-template-rows:minmax(0,1fr) auto">
<div class="cell fig"><img src="figures/svg-src/decode-motherduck.svg"></div>
<div class="cell"><p class="figline"><b>What to take from it:</b> a model can write the layer if an evaluation set keeps it honest. The result fits the model it was tuned for.</p></div>
</div>

<p class="src">Matson 2026, MotherDuck, "The Surprising Truth About AI-Native Semantic Layers" · read in full · its own result · our drawing</p>

<!-- Draft. The path was 88, 93, then 100 percent. -->

---

# GitHub keeps context as markdown, changed through pull requests

## How it is built: sources, upkeep, layer, access, checks

<div class="grid" style="grid-template-columns:1fr; grid-template-rows:minmax(0,1fr) auto">
<div class="cell fig"><img src="figures/svg-src/decode-github.svg"></div>
<div class="cell"><p class="figline"><b>What to take from it:</b> context is owned by whoever owns the data, tier by tier, and it changes the way code does.</p></div>
</div>

<p class="src">Vasirani &amp; Joseph 2026, GitHub, "How we built an internal data analytics agent" · read through a fetch summary · our drawing</p>

<!-- Draft. Two query engines, chosen by the question. -->

---

# Where the platforms agree, and what none of them shows

## Common ground across the products, and the gap

<div class="grid g2 text">
<div class="cell">

### Where they agree

- Ground the agent in governed definitions, not raw tables
- Keep context beside the data, in the warehouse or catalog
- Run under the asking person's permissions; read by default
- A person owns each definition

</div>
<div class="cell caveat">

### What we have not seen

An independent result on a public benchmark with held-out tasks. A runnable check on every statement.

</div>
</div>

<p class="src">Each point is stated by at least three vendors · gathered by a scout; not yet verified by us</p>

<!-- Draft from scout candidates. The right-hand side is the limit of our reading, not proof of absence. -->

---

# The interface holds four kinds of statement about a business

## What each kind says, and how it can be tested

<div class="grid g2x2 text">
<div class="cell panel">

### Structure

<div class="kv"><b>Says</b><span>what exists: tables, keys, lineage</span><b>Tested by</b><span>a query on the data</span></div>

</div>
<div class="cell panel">

### Meaning

<div class="kv"><b>Says</b><span>what things are and how they connect</span><b>Tested by</b><span>a query that returns no rows</span></div>

</div>
<div class="cell panel">

### Logic and policy

<div class="kv"><b>Says</b><span>how a number is computed; what must hold</span><b>Tested by</b><span>a query, or a trusted number</span></div>

</div>
<div class="cell panel">

### Actions

<div class="kv"><b>Says</b><span>what can be done, by whom, to what</span><b>Tested by</b><span>a replay or a dry run; not built</span></div>

</div>
</div>

<p class="src">Our framing for this project · not yet tested on a benchmark</p>

<!--
Draft. The first three kinds can be tested by a query on today's data. An action is a claim about what may happen, so it needs another kind of test.
-->

---

# Six requirements force the design of the layer

## What must be true of the interface, and what follows from each

<div class="grid text" style="grid-template-columns:1fr">
<div class="cell">

| The interface must | So the layer |
|---|---|
| say one thing at a time | is made of typed statements |
| be able to be wrong | carries a runnable test on each |
| show why | keeps evidence on each |
| follow a changing business | gives each a status and dates; deletes nothing |
| outlive any agent or model | is one folder of plain files, with no connection |
| be used, not only read | is reached to read, to compute and to act |

</div>
</div>

<p class="src">Our design · the core is built, and tested on synthetic data only</p>

<!--
Draft. This is the first-principles slide for the layer we call the brain.
-->

---

# The brain is one model of an organization; analytics engineering is one use

## Simple, portable and interoperable, by design

<div class="grid g2x2 text">
<div class="cell panel">

### Simple

One statement per file, in plain text. Each says one thing and carries its test.

</div>
<div class="cell panel">

### Portable

One folder. It holds no connection, so it moves between agents, models and tools.

</div>
<div class="cell panel">

### Interoperable

It reads and writes shared formats: semantic models, tasks, tools, skills.

</div>
<div class="cell line">

### Three uses

Discover fills it. Engineer builds with it. Inquire asks open questions of it.

</div>
</div>

<p class="src">Our design · portability across models is a claim we have not tested</p>

<!-- Draft. The same layer is what others call an ontology once it also describes actions. -->

---

# A semantic layer is the lean place to start, on existing pipelines

## Why it is feasible, small, and worth having first

<div class="grid text" style="grid-template-columns:1fr">
<div class="cell">

| Who measured | Without the layer | With it |
|---|---|---|
| A paper: hard DABstep tasks, four models | 14% to 37% | 55% to 77% |
| A paper: 100 retail questions, three models | 46% to 51% | 68% to 69% |
| MotherDuck: every DABstep question | 93%, all in the prompt | 100%, tuned on them |

</div>
<div class="cell line">

It is text beside the data. Nothing in the pipelines has to change first.

</div>
</div>

<p class="src">Ye 2026, arXiv:2609.22259 (abstract) · Rumiantsau &amp; Fokeev 2026, arXiv:2604.25149 (abstract) · MotherDuck, its own result</p>

<!-- Draft. All three are analytics questions on small estates. None is data engineering. -->

---

# A statement moves through five states, and only a passing check admits it

## Candidate, tested, endorsed, stale, retired

<div class="grid" style="grid-template-columns:1fr; grid-template-rows:minmax(0,1fr) auto">
<div class="cell fig"><img src="figures/svg-src/statement-life.svg"></div>
<div class="cell"><p class="figline">Only a passing check moves a statement forward, and nothing is ever deleted.</p></div>
</div>

<p class="src">Our design · tested on synthetic data only</p>

<!-- Draft. A candidate whose check fails goes straight to retired. -->

---

# Agents use the layer in three ways: read, compute, act

## Three contracts between the layer and whatever uses it

<div class="grid gW text">
<div class="cell">

| Contract | The agent asks | The layer returns |
|---|---|---|
| Read | what does this mean? | the statement, its evidence, its test |
| Compute | what is this number? | a query built from tested statements |
| Act | make this change | preconditions checked, the change, a log entry |

</div>
<div class="cell caveat">

### State

Read is built. Compute is designed. Act is not designed.

</div>
</div>

<p class="src">Our design</p>

<!-- Draft. Act is where a semantic layer becomes an ontology in Palantir's sense. -->

---

# Recent systems let the model plan and a compiler or graph execute

## Neuro-symbolic designs for data agents, published this year

<div class="grid text" style="grid-template-columns:1fr">
<div class="cell">

| System | The model does | Code does | Reported |
|---|---|---|---|
| Semantic model queries | plans over a semantic layer | compiles SQL for each dialect | 94% on Spider 2.0-Snow |
| Semantic path compilation | grounds phrases, picks governed options | joins, grain, SQL, checks | 37 of 38 right on every run, against 21 |
| Symbolic separation | reasons freely | validates and resolves graph queries | task success from 43% to 86% |

</div>
<div class="cell line">

Each figure is its authors' own. All three are analytics questions, not data engineering.

</div>
</div>

<p class="src">Kim et al. 2026, arXiv:2606.31041 · Ai 2026, arXiv:2608.16663 · Davletiyarov et al. 2026, arXiv:2609.17107 · abstracts read</p>

<!-- Draft. The split we propose is not new. What we add is the layer being built by an agent and tested statement by statement. -->

---

# At scale the layer has to be built and kept by machines, and checked

## Why people cannot curate thousands of tables, and one warning

<div class="grid g3 text">
<div class="cell panel">

### Why machines

People cannot curate thousands of tables, and agreeing on definitions is the scarce resource.

</div>
<div class="cell panel">

### What works

A model writes the layer and an evaluation set keeps it honest. Without that set, authorship is confident guessing.

</div>
<div class="cell caveat">

### The warning

One team let a model write metric definitions from raw tables and logs. It did worse than a smaller, curated layer.

</div>
</div>

<p class="src">Shankar 2026 · MotherDuck, its own result · Anthropic 2026</p>

<!-- Draft. Our answer to the warning is a check on every statement and a person's endorsement. It is untested. -->

---

# A minimal stack for agentic analytics, and what a scalable one adds

## The smallest set of components, then what changes with size

<div class="grid text" style="grid-template-columns:1fr">
<div class="cell">

| Part | Minimal | Scalable |
|---|---|---|
| Engine | one DuckDB file | a warehouse |
| Transformation | SQL files | a dbt project with tests |
| Semantic layer | one file of metrics and joins | governed definitions in the catalog |
| Context layer | a folder of statements with checks | the same, refreshed when data changes |
| Agent | one prompt, two tools | additions a trace has justified |
| Evaluation | a few tasks with checks | a benchmark with hidden tests |

</div>
</div>

<p class="src">Our build · most of the minimal column exists; the scalable one does not</p>

<!-- Draft. The formats stay the same across the two columns; only the size changes. -->

---

# One question: does a tested layer help more as the estate grows

## The prediction, and how it can fail

<div class="grid g3 text">
<div class="cell panel">

### The prediction

With the layer, the same agent resolves more tasks, and the gap grows as the estate grows.

</div>
<div class="cell panel">

### What would refute it

No gap beyond the run-to-run spread, or a gap that does not grow with size.

</div>
<div class="cell line">

### What we do not test

That a layer helps analytics questions. Others have shown that.

</div>
</div>

<p class="src">Written before any run</p>

<!-- Draft. -->

---

# We ran the smallest scale whole and counted the largest

## Three public environments on one stack; only the first is run

<div class="grid gW text">
<div class="cell">

| | DABstep | A dbt benchmark | data-eng-bench |
|---|---|---|---|
| Estate | 5 tables and a manual | dbt projects | 579 source tables, 2,914 models |
| Work | analytics questions | engineering tickets | engineering tickets |
| Judged by | the benchmark's scorer | hidden tests | hidden tests |
| State | run: 445 of 450 | to choose | database counted |

</div>
<div class="cell caveat">

### Note

Both datasets are synthetic, as their publishers say. Five DABstep questions are left out: their expected answer is disputed.

</div>
</div>

<p class="src">Adyen, DABstep data and scorer (read) · data-eng-bench database, counted by us</p>

<!-- Draft. Scale 2 is ADE-bench or Spider 2.0-DBT; Harbor ships an adapter for each. -->

---

# The harness is small on purpose: one prompt, a few tools, a meter

## What every agent we build starts with

<div class="grid gW text">
<div class="cell">

| Part | What it is |
|---|---|
| Prompt | about 190 words on the runtime; no workflow rules |
| Tools | read-only `sql`; the bridge's tools; `bash` in a sandbox |
| Meter | calls, tokens, time and dollars, after each result |
| Limits | per task, and per model across all runs |
| Trace | every call, and which parts of the layer it used |

</div>
<div class="cell caveat">

### State

Run with `gpt-6-luna` on 445 questions and 11 build tasks. Deep Agents scored the same, at a third more tokens.

</div>
</div>

<p class="src">Our harness · the minimal design follows Freehand, Microsoft Research 2026 (README read; paper not read)</p>

<!-- Draft. Additions such as a planning tool, file tools or subagents come in only after a trace shows the failure they fix. -->

---

# The semantic bridge is how the agent reads and queries the layer

## Our tools beside boringdata's Boring Semantic Layer

<div class="grid gW text">
<div class="cell">

| | Boring Semantic Layer | Our bridge |
|---|---|---|
| What exists | `list_models`, `get_model` | an outline; `semantic_describe` |
| A query | `query_model` | `semantic_query`; `semantic_compile` for scripts |
| Raw SQL | none | kept, read-only, traced |
| Checks | not described | every key, join and metric |

</div>
<div class="cell caveat">

### What runs showed

The agent read the layer first in 406 of 445 runs. It never called the compile tools in 43 runs.

</div>
</div>

<p class="src">boringdata, Boring Semantic Layer README and two posts by its author (read) · our runs</p>

<!-- Draft. -->

---

# Prose lost the hard questions; tested datasets won them back

## How the layer improved, and where each change was found

<div class="grid gW text">
<div class="cell">

| Version | What changed | Found from |
|---|---|---|
| 0 | written from the manual and the data | before any question |
| 1 | a fee "in general" told from fees paid | a development trace |
| 2 | the fee rule as three tested datasets | development answers |
| 3 | the same, with its SQL in `source` | Ossie's validator |

</div>
<div class="cell caveat">

### Not settled

Moving fraudulent payments to another ACI: we find the right ACI and the wrong amount.

</div>
</div>

<p class="src">Our runs and traces · Apache Ossie specification and validator (read in part)</p>

<!-- Draft. Version 3 computes exactly what version 2 does. -->

---

# Traces show the agent reaching for the layer, then querying less

## Totals over 445 questions, from every run's trace

<div class="grid gW text">
<div class="cell">

| | No layer | Version 0 | Version 2 |
|---|---|---|---|
| Read the layer first | – | 410 | 406 |
| Raw SQL a question | 9.0 | 5.6 | 3.6 |
| Queries on the layer's datasets | – | – | 493 |
| Model calls a question | 6.8 | 5.6 | 4.4 |

</div>
<div class="cell caveat">

### Our own faults

Seven, found in traces: from collided queries to a timeout read in milliseconds. Each fixed, with a test.

</div>
</div>

<p class="src">Our traces</p>

<!-- Draft. -->

---

# With the layer, hard build tasks pass 4 of 4, not 1 of 4

## One script in a sandbox; a hidden check reruns it

<div class="grid gW text">
<div class="cell">

| Task | No layer | With the layer |
|---|---|---|
| Monthly fees per merchant | fees wrong | right |
| Card-scheme steering, two steps | wrong | right |
| Fee dashboard, table then chart | fees wrong | right |
| Fee-rule coverage report | right | right |
| Model calls a task | 13.2 | 6.5 |

</div>
<div class="cell caveat">

### Caveat

The tasks and checks are ours and share the layer's fee definition. They test its use, not its truth.

</div>
</div>

<p class="src">Our runs in Harbor's containers, gpt-6-luna</p>

<!-- Draft. Seven simpler tasks pass in every condition. -->

---

# At 579 tables, plain profiling drowns; structure prunes the search

## data-eng-bench's source tables, counted with no model

<div class="grid gW text">
<div class="cell">

| | Plain profiling | With structure |
|---|---|---|
| Keys proposed | 3,141 columns | one each, 316 tables |
| Join tests | 516,111 | 264 |
| Joins that hold | not run | 83 fully, 104 in part |

</div>
<div class="cell caveat">

### What is left

Tables with no key, names owned twice, joins that hold in part. That is the work for agents.

</div>
</div>

<p class="src">Our measurement, one script · on four tables the same profiling found 6 of 10 truths</p>

<!-- Draft. -->

---

# Next: an agent proposes each statement, and a check admits it

## The core step of the loop for the larger estate

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/propose-check.svg"></div>
</div>

<p class="src">Our design · built on 2026-12-09 as proposers and a critic, and run on ADE-bench's six projects</p>

<!-- Draft. -->

---

# Public benchmarks test execution more than meaning

## What today's benchmarks for data agents measure

<div class="grid g3 text">
<div class="cell panel">

### Form

<span class="ph">[a map: benchmark by what it tests and how large its estate is]</span>

</div>
<div class="cell panel">

### Needs

<span class="ph">[each benchmark's paper or README]</span>

</div>
<div class="cell panel">

### State

<span class="ph">[sources being gathered]</span>

</div>
</div>

<!-- Placeholder: the header is a working claim, not a checked finding.  -->

---

# Environments for analytics agents are where testing and training meet

## Analytics environments and reinforcement learning environments

<div class="grid gW text">
<div class="cell">

| | For testing | For training |
|---|---|---|
| Unit | a task, its container, its hidden test | the same task |
| Runner | Harbor | verifiers, from Prime Intellect |
| Signal | passed or not | a reward |

</div>
<div class="cell caveat">

### Not found yet

Training aimed at data-engineering work, as opposed to answering questions.

</div>
</div>

<p class="src">Harbor documentation · Prime Intellect, verifiers docs (read in part)</p>

<!-- Draft. One task format serves both. The right-hand note is the limit of a scout's search. -->

---

# Models are being trained on data work

## Post-training and reinforcement learning for data agents

<div class="grid g3 text">
<div class="cell panel">

### Form

<span class="ph">[a table: who trained what, on which signal, with what result]</span>

</div>
<div class="cell panel">

### Needs

<span class="ph">[papers, read at least at abstract level]</span>

</div>
<div class="cell panel">

### State

<span class="ph">[sources being gathered]</span>

</div>
</div>

<!-- Placeholder: the header is a working claim, not a checked finding.  -->

---

# Trust, governance and intent sit above the layer

## Problems that appear once agents decide and direct

<div class="grid g3 text">
<div class="cell panel">

### Trust

People act on analyses they cannot check. Proposed: cite analyses an expert verified, and test conclusions under small variations.

</div>
<div class="cell panel">

### Governance

One agent team works for many people. Proposed: permissions scoped to a task, and oversight matched to reversibility.

</div>
<div class="cell panel">

### Intent

Goals stay in people's heads. Proposed: a layer that captures intent and checks actions against it.

</div>
</div>

<p class="src">Shankar 2026, Full Stack Data Lab</p>

<!-- Draft. -->

---

# Testing the builder of the context layer is still open

## Evaluate the job that builds the layer, not each analysis

<div class="grid gW text">
<div class="cell">

### The open problem

Agents run too many one-off analyses to test each. So test the layer they all depend on, and the job that keeps it current.

### What it asks of us

Score the builder: true statements recovered, wrong ones admitted, cost.

</div>
<div class="cell">

<img src="figures/sources/shankar-after-agi.png" style="width:100%; border-radius:4px; outline:1px solid #dfe3d8; margin-bottom:14px">

</div>
</div>

<p class="src">Shankar 2026, Full Stack Data Lab · snapshot of the article</p>

<!-- Draft. Her example: if the definition of a qualified lead is out of date, every campaign result built on it is wrong. -->

---

# An agent asked for one shop's fees wrote clean SQL and got it wrong

## DABstep's payments data: five merchants, one year, 1,000 fee rules

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/walk-hook-1.svg"></div>
</div>

<p class="src">Our build task in Harbor's container, gpt-6-luna with no layer; the same €424.95 in two runs</p>

<!-- Speaker: start here. Same agent, same data, a clean query, no error, and a wrong number. Ask the room what went wrong. -->
