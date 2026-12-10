---
marp: true
theme: learning-hour
paginate: true
size: 16:9
math: katex
footer: "Semantic Layers and Agentic Data Analytics"
title: "Semantic Bagel: Semantics and Agents"
description: "Semantic Layers and Agentic Data Analytics"
author: "Prabakaran Chandran"
---

<!-- _class: title hero -->
<!-- _paginate: false -->

<div class="series">Talk</div>

# Semantic Layers and Agentic Data Analytics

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

<p class="take">Each step moved closer to the question in this talk: how agents use what an organization means.</p>

---

<!-- header: Agenda -->

# Six parts, from why to what comes next

## The question each part answers, and its slides

<div class="rows">
<div class="hd">Part</div><div class="hd">Question it answers</div><div class="hd t">Slides</div>
<div class="n">Why</div><div>Why do agents get numbers wrong?</div><div class="t">4–5</div>
<div class="n">What</div><div>What is a semantic layer, who uses one, and what research says</div><div class="t">6–13</div>
<div class="n">Our system</div><div>How do we discover, check and serve a layer?</div><div class="t">14–17</div>
<div class="n">Results</div><div>What our layer did on DABstep</div><div class="t">18–21</div>
<div class="n">Scaling up</div><div>Larger estates: work in progress</div><div class="t">22</div>
<div class="n">Learnings</div><div>What comes next, and three ideas to keep</div><div class="t">23–24</div>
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

<p class="ab">Its failures came from ambiguity, staleness and retrieval</p>

</div>
</div>

<p class="src">Anthropic 2026, "How Anthropic enables self-service data analytics with Claude"</p>

<!-- One team, its own questions and product; not an independent result. Raw access to earlier queries moved accuracy under one point. -->

---

<!-- header: What -->

# A semantic layer is what the agent computes through

## The model chooses; the layer computes: seven parts from our own file

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/anatomy.svg"></div>
</div>

<p class="take">The key fixes the grain; every metric is computed from it, the same way each time.</p>

<p class="src">Our DABstep layer, version 3: the payments dataset, in Apache Ossie</p>

<!-- fraud_rate is a ratio of sums, a share of euros as the manual defines it. Our file has no cumulative metric and no access policy. The model-chooses / layer-computes split is in the appendix; Ye 2026 (abstract read): compiled definitions reached the gold answer on every task they covered. -->

---

# Many formats, one anatomy

## What every semantic layer holds, and Ossie (formerly OSI) between formats

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/formats-anatomy.svg"></div>
</div>

<p class="take">Every format holds the same parts; we write ours in Ossie and convert it to MetricFlow.</p>

<p class="src">Each format's own documentation · ossie.apache.org: "previously known as Open Semantic Interchange (OSI)"</p>

<!-- Speaker notes: Snowflake infers join cardinality; Databricks metric views take their grain from the source; dbt MetricFlow joins semantic models through shared entity names; LookML joins views inside an explore. Ossie entered the Apache Incubator in July 2026 under its new name. Our DABstep layer as files and as a tree is in the appendix. -->

---

# Anatomy of agentic data analytics

## Five steps from question to answer, and where each fails

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/agentic-loop.svg"></div>
</div>

<p class="take">The model chooses; code computes and checks.</p>

<p class="src">Our synthesis of Anthropic 2026, OpenAI 2026 and our own harness</p>

<!-- The four failure kinds follow Anthropic's account (ambiguity, staleness, retrieval) plus the silent wrong number we saw on dbt tasks: the agent says it is done and the check still fails. -->

---

# Three words, three questions: number, meaning, action

## One shop's fees through three lenses; <mark>vendors blur the words</mark>

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/three-words.svg"></div>
</div>

<p class="src">Shankar 2026; Databricks and Microsoft documentation; DABstep's manual, section 5</p>

<!-- Footnote detail: On DABstep, the manual as context alone gave 43%; with the semantic layer that computes its rule, 64–80% (slide 19) · context passages paraphrase the manual, section 5 · Shankar 2026 (read in full) · references 31, 41 · "run only by finance" is illustrative -->

---

# In a live data stack, context and definitions travel with the data

## IBM's streamhouse, redrawn; our two layers and one gap marked

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/streamhouse.svg"></div>
</div>

<p class="take">Context is attached as data flows; the number is computed where the agent asks.</p>

<p class="src">Aquino and Scapicchio 2026, IBM Think; figure redrawn, annotations ours</p>

<!-- IBM's page, "What is a streamhouse?", published 2026-10-22, read in full through a fetch tool. Its words: a streamhouse "continuously captures, transports, transforms, governs and serves the changing state of a business"; "metadata can be attached to datasets to describe their origin, ownership, meaning and permitted uses"; "consistent business definitions"; "the policies, metadata and business definitions applied earlier in the data flow can continue to accompany it"; it gives "applications and AI agents access to current, trusted context". The page never says "semantic layer"; mapping its metadata to our context layer and its business definitions to our semantic layer is our reading. "MCP, API, SQL" is a label on IBM's figure; the page's text does not mention MCP. Freshness is the gap: DABstep, ADE-bench and KramaBench are fixed snapshots, so nothing here tests a layer under streaming change. -->

---

# Case studies: four teams, four designs

## What each layer holds, how it stays fresh, and one telling figure

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/case-studies.svg"></div>
</div>

<p class="take">In-house teams refresh the layer with a model; Anthropic shows why: it decays.</p>

<p class="src">OpenAI 2026; Anthropic 2026; Analytics at Meta 2026; Hex documentation</p>

<!-- Meta: Analytics at Meta, Medium, 2026-03-30. Hex: its docs; "heavily prioritizes semantic models". Anthropic: the router narrows to "a few dozen curated files"; about 95% fell to about 65% in a month without upkeep. Quotes come from a fetch tool's extraction and were not checked by eye. -->

---

# Five nuances decide whether a layer helps

## Each seen in our own runs or in a cited source

<div class="grid text" style="grid-template-columns:1fr">
<div class="cell">

<table class="nu">
<tr><th>Nuance</th><th>What it looks like</th><th>Seen in</th></tr>
<tr><td>Described is not modeled</td><td>agents invent the thresholds and joins</td><td>OKF's Ossie use case</td></tr>
<tr><td>Optional means ignored</td><td>docs read 0.09 times a run; our layer, once</td><td>Fivetran; our records</td></tr>
<tr><td>Layers decay</td><td>about 95% fell to about 65% in a month without upkeep</td><td>Anthropic</td></tr>
<tr><td>Prose is not computation</td><td>the manual as text gave 43% on DABstep</td><td>our runs</td></tr>
<tr><td>Test before trust</td><td>verified queries; our conversion gate</td><td>Snowflake, Databricks; ours</td></tr>
</table>

</div>
</div>

<p class="src">OKF, Fivetran 2026, Anthropic 2026, Snowflake and Databricks documentation; the rest from our records</p>

<!-- OKF's use case names the failure on described metrics: agents "invent the missing thresholds and joins". Fivetran: with the docs required, zero wrong answers. Verified queries: Snowflake's Verified Query Repository and Databricks Genie's trusted assets. -->

---

# Analytics after AGI: agents take over, step by step

## Shankar 2026: execution first, then decisions, then the choice of questions

<div class="grid gW">
<div class="cell fig"><img src="figures/svg-src/after-agi.svg"></div>
<div class="cell">

### For layers

The job moves from computing the answer to judging which question matters.

### Two recent results

Semantic content beats the same knowledge pasted into the prompt.

A 4 KB document of measures adds 17 to 23 points.

</div>
</div>

<p class="src">Shankar 2026, Full Stack Data Lab, figure redrawn · Ye 2026; Rumiantsau and Fokeev 2026</p>

<!-- arXiv 2609.22259 (Ye 2026): a four-arm ablation on DABstep with four models; the semantic content raises hard-task accuracy most and beats the same knowledge pasted into the prompt. arXiv 2604.25149 (Rumiantsau and Fokeev 2026): on 100 questions, a 4 KB hand-written document of measures and conventions adds 17 to 23 points for three frontier models. Both abstracts only. Shankar: leading teams are finishing the first shift; testing the jobs that build the context layer is an open problem. -->

---

<!-- header: Our system -->

# Discover once, check, then compute on every task

## Data, multi-agent discovery (MADS), a gate, a bridge, the agent, the judge

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/architecture.svg"></div>
</div>

<p class="take">Discovery is the one-time cost; every task then reads, names and computes.</p>

<p class="src">Our harness; code and traces on slide 25 · Harbor: an open framework for agent benchmarks</p>

<!-- Rule 23: a semantic layer is an Ossie file that loads, passes Apache's validator and converts to MetricFlow; anything else is a draft. Sol's ADE layer passes all three steps; DABstep has no conversion target yet; the KramaBench lake layers are drafts (no time column). The bridge, the Ossie layer map and the modules table are in the appendix. -->

---

# MADS: agents discover the layer, code admits it

## Eight stages, once per data estate; OKF notes first, then Ossie

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/mads.svg"></div>
</div>

<p class="take">Code decides what code can; agents debate the rest; only checked parts become the layer.</p>

<p class="src">Our design, proposed: six stages built, two to build</p>

<!-- Footnote detail: Proposed design, DESIGN.md section 23 · built: estate and lake readers, the sandbox, the builder, LayerEditor, bh layer-check · to build: OKF writers, a context skill, surfaces, freshness · per task the agent reads OKF's index and asks Ossie for metrics -->

---

# MADS at work on one real lake: KramaBench legal

## 131 files, one build, the real numbers at each stage

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/mads-krama.svg"></div>
</div>

<p class="take">Code found the structure; agents found what code cannot; the gate kept us honest.</p>

<p class="src">Our build on KramaBench legal, 2026-12-09; traces on slide 25</p>

<!-- Before the reader fix all 323 fields were typed as text; the FTC files open with a title line and write numbers as "1,299". After it, 138 fields are integers. 80 parts proposed, 74 kept, 6 refuted; $0.0809. The two Massachusetts.csv files sit in the "State MSA Fraud and Other data" and "State MSA Identity Theft data" folders. The gate: valid Ossie, but MetricFlow needs a time column and names such as "# of Reports" break its naming, so the layer stays a draft under rule 23. -->

---

# The bridge is how an agent uses the layer: by name, through tools

## One Ossie file, our bridge's modules, and the agent's tools

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/bridge-anatomy.svg"></div>
</div>

<p class="take">The agent names what it needs; code writes the SQL, runs it, and records what was used.</p>

<p class="src">Our code, 2026-12-10; on slide 25 · dashed: proposed modules, not yet built</p>

<!-- The brain holds no connection: the Ossie file, a check of every part against the data, and the compiler, which turns names into one SQL statement and refuses unknown names, names that fit two datasets, and joins that would repeat rows. The bridge is harness code: the outline goes into the first message; semantic_describe reads named parts; semantic_query compiles and runs; semantic_compile hands the SQL back to an agent that writes code (the Engineer in dbt); views expose the datasets the layer defines as queries; the usage meter records which datasets, fields and metrics each run touched, through the layer or around it. The emitter writes the layer as dbt semantic models for MetricFlow; the gate (rule 23) checks that it loads, validates and converts. Proposed, DESIGN.md sections 22-23: OKF context notes, person-signed surfaces, freshness re-runs. The 8,347 columns are data-eng-bench's 579 source tables; the agent holds an outline and describes on demand (measurements moved to the appendix). -->

---

<!-- header: Results -->

# On DABstep, our layer helped three ways

## DABstep: 450 payment questions over five tables and a fee manual

<div class="grid text" style="grid-template-columns:1fr">
<div class="cell">

<table class="exp">
<tr><th>Experiment</th><th>Benchmark</th><th>Result</th><th>Verdict</th></tr>
<tr><td>DABstep</td><td>445 questions</td><td>43% → 64–80%</td><td><span class="verdict-help">helped</span></td></tr>
<tr><td>Small models</td><td>120 test questions</td><td>within 7 points of gpt-6-luna</td><td><span class="verdict-help">helped</span></td></tr>
<tr><td>Learning loop</td><td>323 unseen questions</td><td>+5 to +8 points</td><td><span class="verdict-help">helped</span></td></tr>
</table>

</div>
</div>

<p class="take">Version 3 of our layer passes our gate; v2 and the learned rounds (rows 1, 3) do not convert yet.</p>

<p class="src">Our runs, gpt-6-luna unless stated · ranges: known verdicts to our judge · gate: valid Ossie that converts to MetricFlow</p>

<!-- Intervals: DABstep v2 minus none on 413 questions never tuned on +21.5 [16.9, 25.9] by known verdicts; small models Inkling Mini +33 [24, 43], Qwen +31 [21, 41]; learning round 2 +7.9 [5.6, 10.4], round 3 three runs +6.5 [4.1, 9.0]; ADE clean, four attempts, 48 entries: documented +3.1 [-4.7, 11.5], Sol +2.6 [-7.3, 12.0]. KramaBench legal, no shortlist, realistic harness, two attempts: no layer 82%, code layer 82%, MADS layer 80%; files opened 5 against 2. The full table with build tasks and the first ADE run is in the appendix. -->

---

# Prose context is not enough; the layer computes the rule

## The full manual as text: 43%. With our layer, v2: 64–80%.

<div class="grid chart">
<div class="cell fig"><img src="figures/svg-src/dabstep-result.svg"></div>
<div class="cell">

<p class="big mid">43 → 64</p>

The agent reads the fee rule in the manual and still gets it wrong; the layer computes it.

</div>
</div>

<p class="src">Our runs, gpt-6-luna; every arm has the manual · ranges: known verdicts to our judge · public agents: DABstep's public scores; none official</p>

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

<p class="src">DABstep's 120 test questions, by our judge · small models on layer v3, gpt-6-luna on v2: the same definitions</p>

<!-- Footnote detail: Our runs through OpenRouter, one attempt each · intervals: Inkling Mini +24 to +43, Qwen +21 to +41 · small models ran layer v3, gpt-6-luna v2, which computes the same Inkling Mini +33 [24, 43], Qwen +31 [21, 41] by known verdicts; Inkling Mini stopped by a limit 37% to 3%, fee wildcard misread 46% to 7%. -->

---

# The layer learned from its own traces: +5 to +8 points

## Three rounds on 90 questions, tested on 323 it never saw

<div class="grid chart">
<div class="cell fig"><img src="figures/svg-src/learning-delta.svg"></div>
<div class="cell">

As much as our hand-made layer gained, learned from wrong answers alone.

</div>
</div>

<p class="src">Our runs, gpt-6-luna; points against the starting layer, with 95% intervals</p>

<!-- Footnote detail: Our runs, gpt-6-luna, 2,907 answers · lines are 95% paired intervals, by known verdicts · round 3, three runs: +6.5 (+4.1 to +9.0) · EVAL.md section 5.1 Round 2 +7.9 [5.6, 10.4]; hand-made layer +5.5; round 3, three runs, +6.5 [4.1, 9.0]. -->

---

<!-- header: Scaling up, work in progress -->

# Scaling up: from 5 tables to thousands, in progress

## What each tests, what we built, and the first signal

<div class="grid text" style="grid-template-columns:1fr">
<div class="cell">

<table class="exp">
<tr><th>Benchmark</th><th>Data and work</th><th>What we built for it</th><th>First signal</th></tr>
<tr><td>ADE-bench</td><td>7 dbt projects; build models</td><td>one-time layers; dbt bridge</td><td>+3, inside the noise</td></tr>
<tr><td>KramaBench</td><td>131 files; answer</td><td>lake discovery; a fair test</td><td>same accuracy; files 5 → 2</td></tr>
<tr><td>TACO</td><td>163–2,516 tables</td><td>discovery at scale</td><td>4,368 columns in 15 s</td></tr>
<tr><td>Next</td><td>BEAVER, LiveSQLBench</td><td>a larger, fair benchmark</td><td><span class="verdict-open">to choose</span></td></tr>
</table>

</div>
</div>

<p class="take">DABstep shows that computing the rule helps; at scale, we first fixed faults in our own test.</p>

<p class="src">Our runs; ADE-bench and KramaBench through Harbor · TACO's questions failed our quality check, so only its data was used</p>

<!-- Detail: ADE-bench clean protocol, four attempts, 48 entries, 192 trials an arm: documented +3.1 [-4.7, 11.5], Sol +2.6 [-7.3, 12.0]; the smallest gain 33 tasks can detect here is about 14 points; dbt's own skills on ADE-bench went 56% to 58.5% (read in part). KramaBench legal, our no-shortlist variant, complete (two attempts, 60 trials an arm): no layer 82% (exact 76%), code layer 82% (78%), MADS layer 80% (74%); median files opened 5, 2, 2. TACO: 8 of 40 sampled Seattle questions name Chinese places; the Seattle database was used to time discovery. data-eng-bench (579 tables) is in the backlog. -->

---

<!-- header: Learnings -->

# Next: both layers, for answering and for building

## They complement each other; four arms, measured at three scales

<div class="grid" style="grid-template-columns:1fr">
<div class="cell fig"><img src="figures/svg-src/next-experiment.svg"></div>
</div>

<p class="take">Our bet: the semantic layer's check before “done” is what silent dbt failures lack.</p>

<p class="open">Still open: find rules, not only structure · keep layers true as data changes · check statements about actions</p>

<p class="src">Proposed next experiment</p>

<!-- Footnote detail: Proposed, DESIGN.md section 22 · dbt's ADE-bench write-up asks "which architectural configurations are best. So how do you build a benchmark to answer that?" (read in part) · dbt scopes its semantic layer to answering, not building (dbt-agent-skills, read) · the OKF link follows OKF's own Ossie use case -->

---

<!-- _class: closing -->
# Three ideas to keep

## Semantic Layers and Agentic Data Analytics

<div class="grid g3 text">
<div>A layer helps when it computes the rule<span>The manual alone gave 43%; computing its rule, 64–80%.</span></div>
<div>Make the layer the default, and gate it<span>Agents skip optional context; a gate decides what counts as a layer.</span></div>
<div>Test fairly before you conclude<span>Arms side by side, one frozen copy, a checked harness.</span></div>
</div>

<p class="src">Prabakaran Chandran · pracha.me · our code and traces are on the next slide</p>

---

<!-- header: References -->

<!-- _class: refs -->
# References

## Sources cited in this talk, our code and our traces

<ul>
<li>Adyen and Hugging Face (2025). DABstep: Data Agent Benchmark. <a href="https://huggingface.co/datasets/adyen/DABstep">huggingface.co/datasets/adyen/DABstep</a></li>
<li>Analytics at Meta (2026). Inside Meta's home-grown AI analytics agent. <a href="https://medium.com/@AnalyticsAtMeta/inside-metas-home-grown-ai-analytics-agent-4ea6779acfb3">medium.com/@AnalyticsAtMeta</a></li>
<li>Anthropic (2026). How Anthropic enables self-service data analytics with Claude. Chang, C., et al. <a href="https://claude.com/blog/how-anthropic-enables-self-service-data-analytics-with-claude">claude.com/blog</a></li>
<li>Apache Ossie (incubating), formerly Open Semantic Interchange. <a href="https://ossie.apache.org/">ossie.apache.org</a></li>
<li>Aquino, J., and Scapicchio, M. (2026). What is a streamhouse? IBM Think. <a href="https://www.ibm.com/think/topics/streamhouse">ibm.com/think/topics/streamhouse</a></li>
<li>BEAVER benchmark. <a href="https://beaverbench.github.io/">beaverbench.github.io</a></li>
<li>Cube. AI context layer. <a href="https://cube.dev/product/ai-context-layer">cube.dev</a></li>
<li>Databricks. Genie Ontology; metric views. <a href="https://docs.databricks.com/aws/en/genie/genie-ontology">docs.databricks.com</a></li>
<li>dbt Labs. ADE-bench. <a href="https://github.com/dbt-labs/ade-bench">github.com/dbt-labs/ade-bench</a></li>
<li>dbt Labs. MetricFlow. <a href="https://github.com/dbt-labs/metricflow">github.com/dbt-labs/metricflow</a></li>
<li>Fivetran (2026). What a dbt project is worth to an AI agent. Kohlleffel, K. <a href="https://www.fivetran.com/blog/what-a-dbt-project-is-worth-to-an-agent">fivetran.com/blog</a></li>
<li>Google. What is LookML? <a href="https://docs.cloud.google.com/looker/docs/what-is-lookml">docs.cloud.google.com/looker</a></li>
<li>Harbor: a framework for agent evaluations. <a href="https://harborframework.com">harborframework.com</a></li>
<li>Hex. Threads and context. <a href="https://learn.hex.tech/docs/explore-data/threads">learn.hex.tech</a></li>
<li>KramaBench. MIT Data Systems Group. <a href="https://github.com/mitdbg/Kramabench">github.com/mitdbg/Kramabench</a></li>
<li>LiveSQLBench. <a href="https://livesqlbench.ai/">livesqlbench.ai</a></li>
<li>Microsoft. What is Fabric IQ? <a href="https://learn.microsoft.com/en-us/fabric/iq/overview">learn.microsoft.com/fabric/iq</a></li>
<li>Open Knowledge Format (OKF). <a href="https://github.com/open-knowledge-format/open-knowledge-format">github.com/open-knowledge-format</a></li>
<li>OpenAI (2026). Inside OpenAI's in-house data agent. Xu, B., Suresh, A., and Tang, E. <a href="https://openai.com/index/inside-our-in-house-data-agent/">openai.com</a></li>
<li>Rumiantsau, M., and Fokeev, I. (2026). Semantic layers for reliable LLM-powered data analytics. <a href="https://arxiv.org/abs/2604.25149">arXiv:2604.25149</a></li>
<li>Shankar, S. (2026). What happens to data analytics after AGI? Full Stack Data Lab. <a href="https://fsdatalab.github.io/blog/analytics-after-agi/">fsdatalab.github.io</a></li>
<li>Snowflake. Semantic views. <a href="https://docs.snowflake.com/en/user-guide/views-semantic/overview">docs.snowflake.com</a></li>
<li>TACO benchmark. <a href="https://huggingface.co/datasets/Akanezora/TACO-Benchmark">huggingface.co/datasets/Akanezora/TACO-Benchmark</a></li>
<li>Ye, Q. (2026). Which part of the context layer does the work? <a href="https://arxiv.org/abs/2609.22259">arXiv:2609.22259</a></li>
<li><b>Our code:</b> <a href="https://github.com/prabakaranc98/project-bagel">github.com/prabakaranc98/project-bagel</a> · <b>our traces:</b> <a href="https://huggingface.co/datasets/prabakaranchandran/brain-harness-traces">huggingface.co/datasets/prabakaranchandran/brain-harness-traces</a></li>
</ul>
