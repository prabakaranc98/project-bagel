---
marp: true
theme: learning-hour
paginate: true
size: 16:9
math: katex
footer: "Pracha's Learning Hour · Memory, Lifelong Learning and Self-Improvement"
---

<!-- _class: title -->
<!-- _paginate: false -->

<div class="series">Pracha's Learning Hour · Project Airavatha</div>

# Memory, Lifelong Learning and Self‑Improvement

## How humans and machines take in the new without losing the old, and when they get better

<div class="meta">
<div><b>Prabakaran Chandran</b>pracha.me</div>
<div><b>Comprehensive edition</b>Master template v0</div>
<div><b>December 2026</b>Learning Hour</div>
</div>

<!-- Layout: title. Series label, title (h1), subtitle (h2), meta row. No footer strip. -->

---

<!-- header: Template -->

# Seventeen layouts cover every slide in both decks

## Master template v0 · each layout has one job

<div class="grid g2 small text">
<div class="cell">

| Layout | Job |
|---|---|
| title | Opening slide |
| about | Speaker page, on demand |
| map | Sections and the question each answers |
| divider | Start of a section |
| concept | Figure with equation, reading, implication |
| taxonomy | Four families side by side |
| equation | Annotated equation |
| compare | Brain against machine, before against after |

</div>
<div class="cell">

| Layout | Job |
|---|---|
| evidence | Chart, reading, caveat |
| paper card | Question, method, result, consequence |
| mental model | A map that organises an area |
| flashcards | Two cards per slide |
| reading list | Foundations, methods, frontier |
| question log | Open questions and where they were answered |
| prompt | Interactive question |
| references | Full citations |
| closing | Ideas to keep |

</div>
</div>

<!-- Template-only slide. Delete in real decks. lint-ok: budget -->

---

<!-- _class: about -->
<!-- header: About -->

# About the speaker

## Research engineering, learning in public, and building from what is learned

<div class="grid">
<div class="cell who">
<div class="name">Prabakaran Chandran</div>

<span class="ph">[Current role and organisation]</span>


pracha.me

</div>
<div class="cell">
<div class="grid g2" style="margin-top:0">
<div class="cell">

### Work now


<span class="ph">[Two lines on current work]</span>


</div>
<div class="cell">

### Research interests


<span class="ph">[Three or four areas, comma separated]</span>


</div>
<div class="cell">

### Project Airavatha


Learning a field in depth, presenting it, and building from it: field maps, decks, reading lists, flashcards and demos.


</div>
<div class="cell">

### Elsewhere


<span class="ph">[Learning Hours archive, code, writing]</span>


</div>
</div>
</div>
</div>

<!-- Layout: about. Fill the bracketed fields once; reuse across decks. Facts only, no positioning copy. -->

---

<!-- header: Overview -->

# The deck moves from how brains learn to what is still open

## Seven sections over about four and a half hours

<div class="rows">
<div class="hd">Section</div><div class="hd">Question it answers</div><div class="hd t">Time</div>
<div class="n">Natural intelligence</div><div>How do brains store, consolidate and forget?</div><div class="t">40 min</div>
<div class="n">Learning theory</div><div>What makes learning from a changing stream hard?</div><div class="t">30 min</div>
<div class="n">Algorithms</div><div>Which methods protect old knowledge, and at what cost?</div><div class="t">50 min</div>
<div class="n">Memory systems</div><div>Where can knowledge live outside the weights, and how is that unlike retrieval?</div><div class="t">40 min</div>
<div class="n">Self-improvement</div><div>When does a system get better from its own outputs?</div><div class="t">40 min</div>
<div class="n">Systems and practice</div><div>How is this built, monitored and operated?</div><div class="t">40 min</div>
<div class="n">Frontier</div><div>What is open, and which questions are worth a thesis?</div><div class="t">30 min</div>
</div>

<!-- Layout: map. Order carries the sequence; no numbering. -->

---

<!-- _class: divider -->
<!-- header: Algorithms -->

# Algorithms

## Which methods protect old knowledge, and at what cost?

<div class="outcome"><b>After this section</b>You can name the four method families, the failure each one answers, and how forgetting is measured.</div>

<div class="map"><span>Natural intelligence</span><span>Learning theory</span><span class="on">Algorithms</span><span>Memory systems</span><span>Self-improvement</span><span>Systems and practice</span><span>Frontier</span></div>

<!-- Layout: divider. The map row shows where this section sits. -->

---

# Sequential training overwrites what earlier tasks relied on

## Catastrophic interference in networks with shared weights

<div class="grid gL3">
<div class="cell fig"><img src="figures/svg/forgetting.svg"></div>
<div class="cell">

### Equation

<div class="eq">

$\theta_{t+1} = \theta_t - \eta\,\nabla_\theta\,$*$\mathcal{L}_B$*$(\theta_t)$

</div>

Each step follows task B's loss only. Nothing in it refers to task A.


</div>
<div class="cell">

### Read it as


The weights move to where B's error is lowest. If A needed those weights, A's error rises, and it rises abruptly, not as a gradual fade.


</div>
<div class="cell line">

### What it changes


A fix must bring task A back into the update: through data, through a penalty, or through separate parameters.


</div>
</div>

<p class="src">McCloskey &amp; Cohen 1989, Psychology of Learning and Motivation · Ratcliff 1990, Psychological Review · French 1999, Trends in Cognitive Sciences</p>

<!-- Layout: concept (gL3). Figure left; equation, reading, implication right. -->

---

# Four method families each answer a different cause of forgetting

## Continual learning methods, grouped by what they change

<div class="grid g2x2 text">
<div class="cell panel">

### Replay

<div class="kv"><b>Changes</b><span>the data</span><b>Answers</b><span>old data is no longer seen</span><b>Cost</b><span>storage; privacy and retention rules</span></div>

</div>
<div class="cell panel">

### Regularisation

<div class="kv"><b>Changes</b><span>the loss</span><b>Answers</b><span>updates trample weights A needed</span><b>Cost</b><span>weak when classes arrive over time</span></div>

</div>
<div class="cell panel">

### Architecture

<div class="kv"><b>Changes</b><span>the parameters</span><b>Answers</b><span>shared capacity is overwritten</span><b>Cost</b><span>the model grows; routing is needed</span></div>

</div>
<div class="cell panel">

### External memory

<div class="kv"><b>Changes</b><span>where knowledge lives</span><b>Answers</b><span>facts change faster than retraining</span><b>Cost</b><span>retrieval quality; stale records</span></div>

</div>
</div>

<p class="src">Robins 1995, Connection Science · Kirkpatrick et al. 2017, PNAS · Rusu et al. 2016, arXiv · Lewis et al. 2020, NeurIPS · van de Ven, Tuytelaars &amp; Tolias 2022, Nature Machine Intelligence</p>

<!-- Layout: taxonomy (g2x2). Same fields in every cell so the eye compares across. -->

---

# EWC anchors each weight in proportion to its importance for the old task

## Elastic weight consolidation

<div class="grid gT3">
<div class="cell fig"><img src="figures/svg/ewc-annotated.svg"></div>
<div class="cell">

### Read it as


Learn task B, but tie every weight to where task A left it. The tie is stiff where the weight mattered for A.


</div>
<div class="cell">

### In practice


$\lambda$ sets the balance between keeping A and learning B. $F$ is the diagonal Fisher information, estimated from task-A gradients.


</div>
<div class="cell caveat">

### Limitation


A diagonal approximation; penalties accumulate over many tasks; weak in class-incremental settings.


</div>
</div>

<p class="src">Kirkpatrick et al. 2017, PNAS · van de Ven, Tuytelaars &amp; Tolias 2022, Nature Machine Intelligence</p>

<!-- Layout: equation (gT3). Annotated equation on top (TikZ), three readings below. -->

---

<!-- header: Natural intelligence -->

# Brains and continual learners both pair a fast store with a slow learner

## Complementary learning systems and their machine counterparts

<div class="grid gW">
<div class="cell fig"><img src="figures/svg-src/brain-halftone.svg"></div>
<div class="cell">

| Part | Brain | Machine |
|---|---|---|
| Fast store | hippocampus | replay buffer, retrieval index |
| Slow learner | neocortex | network weights |
| Transfer | replay, including during sleep | interleaved rehearsal in training |
| Without transfer | interference | catastrophic forgetting |

</div>
</div>

<p class="src">McClelland, McNaughton &amp; O'Reilly 1995, Psychological Review · Wilson &amp; McNaughton 1994, Science · Kumaran, Hassabis &amp; McClelland 2016, Trends in Cognitive Sciences · image: halftone of "Brain hirez.jpg" by Shannan Muskopf, CC BY-SA 3.0</p>

<!-- Layout: compare (g2). Hand-written SVG left; aligned rows right. Fern = brain, charcoal = machine. -->

---

# Forgetting is steep for the first hour and slow for weeks after

## Savings in relearning, from Ebbinghaus's self-experiments

<div class="grid gW">
<div class="cell fig"><img src="figures/svg/ebbinghaus.svg"></div>
<div class="cell">

### Read it as


After 20 minutes, relearning took 58% less effort than the first learning. After a month, it still took 21% less.


### Caveat


Savings measure relearning effort, not the share of items recalled.


<div class="line" style="margin-top:8px">

### Why it matters here


Spaced review is scheduled against this shape: early and often, then rarely.


</div>
</div>
</div>

<p class="src">Ebbinghaus 1885, Über das Gedächtnis · values from Murre &amp; Dros 2015, PLOS ONE, Table 3</p>

<!-- Layout: evidence (gW). One focal series in fern; direct labels; no legend. -->

---

<!-- header: Frontier -->

# Long continual training can remove a network's ability to learn

## Paper · Dohare et al. 2024, Nature 632, 768–774

<div class="grid g2x2">
<div class="cell">

### Question


Does standard deep learning keep its ability to learn new tasks when training never stops?


</div>
<div class="cell">

### Method


Train one network on a long sequence of tasks and measure how well it learns each new one. Compare standard backpropagation with continual backpropagation.


</div>
<div class="cell fig"><img src="figures/svg/plasticity.svg"></div>
<div class="cell line">

### What it changes


Forgetting has a twin: a network can become too stable by accident. Forgetting metrics alone will not show it; measure learning on new tasks too.


<p class="note">Result: standard methods decline until they learn no better than a shallow network. Reinitialising a small fraction of less-used units keeps plasticity.</p>

</div>
</div>

<p class="src">Dohare, Hernandez-Garcia, Lan, Rahman, Mahmood &amp; Sutton 2024, Nature</p>

<!-- Layout: paper card (g2x2). Question, method, result, consequence. Never reproduce the paper's figures; draw a schematic. -->

---

<!-- header: Memory systems -->

# Where knowledge lives depends on how long it lasts and how often it changes

## The places a learning system can keep what it knows

<div class="grid gW">
<div class="cell fig"><img src="figures/svg/memory-places.svg"></div>
<div class="cell">

### Use it


Facts that change weekly go in the store. Behaviour and format go in an adapter or a fine-tune. Task state stays in context.


<div class="line" style="margin-top:10px">

### Unlike retrieval


Retrieval ranks documents for a query. A memory system also decides what to write, when to update, and what to forget.


</div>
</div>
</div>

<p class="src">Schematic framing for this deck, not a result from a single paper</p>

<!-- Layout: mental model (gW). A map that organises the section; return to it later. -->

---

<!-- header: Algorithms -->

# Check: measuring forgetting in a continual learner

## Two cards from the Algorithms section

<div class="grid g2 text">
<div class="card">
<div class="q">

### Question

What does backward transfer measure?

</div>
<div class="a">

### Answer

The average change in accuracy on earlier tasks after training on all later ones. Negative values mean forgetting.

$$\mathrm{BWT}=\frac{1}{T-1}\sum_{i=1}^{T-1}\left(R_{T,i}-R_{i,i}\right)$$

<p class="note">R<sub>j,i</sub>: accuracy on task i after training through task j.</p>

</div>
</div>
<div class="card">
<div class="q">

### Question

Why report plain fine-tuning and joint training next to any method?

</div>
<div class="a">

### Answer

Fine-tuning ignores old tasks, so it bounds results from below. Joint training sees every task at once, so it has nothing to forget and bounds results from above. A method is judged by where it falls between them.

</div>
</div>
</div>

<p class="src">Lopez-Paz &amp; Ranzato 2017, NeurIPS</p>

<!-- Layout: flashcards. Front (question) on the tint, back (answer) below. Export to Anki from the same source. -->

---

# Read in this order: foundations, then methods, then the frontier

## Reading list for the Algorithms section

<div class="grid g3 read text">
<div class="cell">

### Foundations

<p class="t">Why there are complementary learning systems in the hippocampus and neocortex</p>
<p class="c">McClelland, McNaughton &amp; O'Reilly 1995, Psychological Review</p>
<p class="w">The argument for two learners with different speeds.</p>

<p class="t">Catastrophic forgetting in connectionist networks</p>
<p class="c">French 1999, Trends in Cognitive Sciences</p>
<p class="w">The clearest early account of the problem.</p>

</div>
<div class="cell">

### Methods

<p class="t">Overcoming catastrophic forgetting in neural networks</p>
<p class="c">Kirkpatrick et al. 2017, PNAS</p>
<p class="w">The regularisation baseline (EWC).</p>

<p class="t">Three types of incremental learning</p>
<p class="c">van de Ven, Tuytelaars &amp; Tolias 2022, Nature Machine Intelligence</p>
<p class="w">Which methods survive when classes arrive over time.</p>

</div>
<div class="cell">

### Frontier

<p class="t">Loss of plasticity in deep continual learning</p>
<p class="c">Dohare et al. 2024, Nature</p>
<p class="w">The second failure: losing the ability to learn.</p>

<p class="t">LoRA learns less and forgets less</p>
<p class="c">Biderman et al. 2024, TMLR</p>
<p class="w">Forgetting as a design choice in LLM fine-tuning.</p>

</div>
</div>

<!-- Layout: reading list (g3). Title, citation, one line on why. Only verified entries. -->

---

<!-- header: Questions -->

# Questions this deck has to answer

## Working list; each row points to where it is answered

<div class="grid text" style="grid-template-columns:1fr">
<div class="cell small">

| Question | Why it matters | Status |
|---|---|---|
| How is a memory system different from information retrieval? | Decides when RAG is enough | Partly answered · Memory systems |
| Can what a model learns in context be consolidated into its weights safely? | The machine version of sleep | Open · Frontier |
| What acts as the verifier when no ground truth exists? | Bounds every self-improvement claim | Open · Self-improvement |
| Does treating memory as continuous dynamics change the picture? | Lead: Sakana AI, Nov 2026 | To read · source not yet located |

</div>
</div>

<!-- Layout: question log. Your own questions; statuses: open, partly answered, answered, to read. -->

---

<!-- _class: prompt -->
<!-- header: Discussion -->

### Chat prompt

<div class="q">Your RAG assistant quotes last year's policy. Is that a memory problem, a learning problem, or an evaluation problem?</div>

<div class="how">Answer in one word in the chat. We will take three answers.</div>

<!-- Layout: prompt. For talks only. One question, one instruction. -->

---

<!-- _class: refs -->
<!-- header: References -->

# References

## Sources cited in this template

<ul>
<li>Biderman, D., et al. (2024). LoRA learns less and forgets less. <i>TMLR</i>.</li>
<li>Dohare, S., Hernandez-Garcia, J. F., Lan, Q., Rahman, P., Mahmood, A. R., &amp; Sutton, R. S. (2024). Loss of plasticity in deep continual learning. <i>Nature</i> 632, 768–774.</li>
<li>Ebbinghaus, H. (1885). <i>Über das Gedächtnis</i>. Leipzig: Duncker.</li>
<li>French, R. M. (1999). Catastrophic forgetting in connectionist networks. <i>Trends in Cognitive Sciences</i> 3(4).</li>
<li>Kirkpatrick, J., et al. (2017). Overcoming catastrophic forgetting in neural networks. <i>PNAS</i> 114(13).</li>
<li>Kumaran, D., Hassabis, D., &amp; McClelland, J. L. (2016). What learning systems do intelligent agents need? <i>Trends in Cognitive Sciences</i> 20(7).</li>
<li>Lewis, P., et al. (2020). Retrieval-augmented generation for knowledge-intensive NLP tasks. <i>NeurIPS</i>.</li>
<li>Lopez-Paz, D., &amp; Ranzato, M. (2017). Gradient episodic memory for continual learning. <i>NeurIPS</i>.</li>
<li>McClelland, J. L., McNaughton, B. L., &amp; O'Reilly, R. C. (1995). Why there are complementary learning systems in the hippocampus and neocortex. <i>Psychological Review</i> 102(3).</li>
<li>McCloskey, M., &amp; Cohen, N. J. (1989). Catastrophic interference in connectionist networks. <i>Psychology of Learning and Motivation</i> 24.</li>
<li>Murre, J. M. J., &amp; Dros, J. (2015). Replication and analysis of Ebbinghaus' forgetting curve. <i>PLOS ONE</i> 10(7).</li>
<li>Ratcliff, R. (1990). Connectionist models of recognition memory. <i>Psychological Review</i> 97(2).</li>
<li>Robins, A. (1995). Catastrophic forgetting, rehearsal and pseudorehearsal. <i>Connection Science</i> 7(2).</li>
<li>Rusu, A. A., et al. (2016). Progressive neural networks. arXiv:1606.04671.</li>
<li>van de Ven, G. M., Tuytelaars, T., &amp; Tolias, A. S. (2022). Three types of incremental learning. <i>Nature Machine Intelligence</i> 4.</li>
<li>Wilson, M. A., &amp; McNaughton, B. L. (1994). Reactivation of hippocampal ensemble memories during sleep. <i>Science</i> 265.</li>
</ul>

<!-- Layout: references. Volume and issue numbers must match REFERENCES.md before a deck ships. -->

---

<!-- _class: closing -->
<!-- header: Closing -->

# Three ideas to keep

## Memory, Lifelong Learning and Self‑Improvement

<div class="grid g3 text">
<div>Take in the new without overwriting the old<span>Replay it, protect what matters, or give it separate capacity.</span></div>
<div>Put knowledge where its rate of change is cheap to serve<span>Context for the task, a store for facts, weights for competence.</span></div>
<div>Improvement needs a check from outside the system<span>Practice with feedback, training with a verifier.</span></div>
</div>

<!-- Layout: closing. Three ideas, each with one supporting line. -->
