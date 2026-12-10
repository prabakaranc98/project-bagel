# Field study 01: neuro-symbolic AI

Compiled 2026-12-10. This map describes the field on its own terms, so that a later design can start
from the field's questions and not only from our own. It records sources and what they say. It does
not interpret them.

**How we searched.** We used the built-in web search and web fetch only. We started from arXiv
abstract pages and publishers' pages, then used general web search. Search queries held titles and
topics, never personal names.

**Read status.** Each source carries one of these:

- *read in full*: we read the whole text.
- *read in part*: we read named sections of the full text.
- *abstract only*: we read the abstract page.
- *listing only*: we saw only a search listing or an index entry, not the abstract page.
- *from memory*: not checked at all.

Where a venue comes from memory and not from the page we opened, the row says so. Claims are
taken from the abstract or the page we read, in its own terms.

**Size.** The table holds 65 sources, more than the 25–40 we aimed for. The extra rows come from
two places: the tutorial's own references, and paired sources on each side of a live debate. Rows
marked *listing only* are the first to drop if a shorter list is needed.

---

## 1. Sources

### 1.1 Foundations and classic works

| # | Kind | Year | Authors | Title | Venue / id | Link | Claim (from abstract or page) | Read status |
|---|---|---|---|---|---|---|---|---|
| S1 | foundation | 1988 | J. A. Fodor, Z. W. Pylyshyn | Connectionism and cognitive architecture: A critical analysis | *Cognition* 28(1–2):3–71 | [copy](https://pages.ucsd.edu/~msereno/_170_2003/fodor-pylyshyn.pdf) | Systematicity of cognitive capacities is offered as a strong argument that the mind's architecture is not connectionist at the cognitive level. Connectionism may instead describe how a classical architecture is implemented. | listing only (abstract seen in search snippets) |
| S2 | foundation | 1990 | P. Smolensky | Tensor product variable binding and the representation of symbolic structures in connectionist systems | *Artificial Intelligence* 46:159–216; doi 10.1016/0004-3702(90)90007-M | [MSR page](https://www.microsoft.com/en-us/research/publication/tensor-product-variable-binding-representation-symbolic-structures-connectionist-systems/) | Defines the tensor product representation, a fully distributed connectionist encoding of variable bindings and symbolic structures that supports recursive construction. | listing only |
| S3 | foundation | 1994 | G. Towell, J. Shavlik | Knowledge-Based Artificial Neural Networks (KBANN) | *Artificial Intelligence* 70:119–165 | [abstract](https://pages.cs.wisc.edu/~shavlik/abstracts/towell.aij94.abstract.html) | Maps propositional domain theories into neural networks and refines them with backpropagation. On two molecular-biology problems the resulting networks classified unseen examples more accurately than the other systems compared. | abstract only |
| S4 | foundation | 2016/2017 | B. M. Lake, T. D. Ullman, J. B. Tenenbaum, S. J. Gershman | Building Machines That Learn and Think Like People | arXiv 1604.00289; *Behavioral and Brain Sciences* (the page says "in press") | [abs](https://arxiv.org/abs/1604.00289) | Human-like learning needs causal models, intuitive physics and psychology, compositionality and learning-to-learn. The paper proposes combining neural networks with more structured cognitive models. | abstract only |
| S5 | foundation (critique) | 2019 | R. Sutton | The Bitter Lesson | essay, incompleteideas.net, 13 March 2019 | [mirror](https://www.cs.utexas.edu/~eunsol/courses/data/bitter_lesson.pdf) | "general methods that leverage computation are ultimately the most effective, and by a large margin"; "building in how we think we think does not work in the long run." | read in full (a 2021 mirror copy; the original page failed with a TLS certificate error) |
| S6 | foundation (cognition) | 2022/2024 | I. Dasgupta, A. K. Lampinen, S. C. Y. Chan, et al. (8 authors) | Language models show human-like content effects on reasoning tasks | arXiv 2207.07051; *PNAS Nexus* 3(7) pgae233 (2024) | [abs](https://arxiv.org/abs/2207.07051) | On natural language inference, syllogism validity and the Wason task, language models do better when the content supports the correct logical inference, as humans do. | abstract only |

### 1.2 Definitions, taxonomies and position papers

| # | Kind | Year | Authors | Title | Venue / id | Link | Claim (from abstract or page) | Read status |
|---|---|---|---|---|---|---|---|---|
| S7 | position / taxonomy | 2022 (lecture Feb 2020) | H. A. Kautz | The Third AI Summer: AAAI Robert S. Engelmore Memorial Lecture | *AI Magazine* 43(1):105–125; doi 10.1002/aaai.12036 | [AAAI](https://ojs.aaai.org/index.php/aimagazine/article/view/19122) | Proposes six designs for neuro-symbolic systems (section 3). Calls Neuro[Symbolic] the design with "the greatest potential to combine the strengths of logic-based and neural-based AI." | read in part (Part III, the taxonomy) |
| S8 | position / taxonomy | 2020/2023 | A. d'Avila Garcez, L. C. Lamb | Neurosymbolic AI: The 3rd Wave | arXiv 2012.05876; *Artificial Intelligence Review* 56(11):12387–12406 (2023), doi 10.1007/s10462-023-10448-w | [abs](https://arxiv.org/abs/2012.05876) | Relates 20 years of neural-symbolic computing to trust, safety, interpretability and accountability. Reads Kautz's taxonomy as Types 1–6, names five ingredients and sets three challenges for the next decade. | read in part (arXiv v2: abstract, taxonomy section, conclusion) |
| S9 | position | 2019 | A. d'Avila Garcez, M. Gori, L. C. Lamb, L. Serafini, M. Spranger, S. N. Tran | Neural-Symbolic Computing: An Effective Methodology for Principled Integration of Machine Learning and Reasoning | arXiv 1905.06088 (*Journal of Applied Logics* 2019, from memory) | [abs](https://arxiv.org/abs/1905.06088) | Argues that the interpretability and accountability concerns raised by deep learning call for principled reasoning inside learning systems. Surveys neural-symbolic computing as a route to explainable AI. | abstract only |
| S10 | position | 2020 | G. Marcus | The Next Decade in AI: Four Steps Towards Robust Artificial Intelligence | arXiv 2002.06177 | [abs](https://arxiv.org/abs/2002.06177) | "I propose a hybrid, knowledge-driven, reasoning-based approach, centered around cognitive models." | abstract only |
| S11 | position | 2020/2022 | A. Goyal, Y. Bengio | Inductive Biases for Deep Learning of Higher-Level Cognition | arXiv 2011.15091 (*Proc. Royal Society A* 2022, from memory) | [abs](https://arxiv.org/abs/2011.15091) | Inductive biases tied to higher-level, sequential conscious processing could close the gap in out-of-distribution and systematic generalization between machine learning and humans. | abstract only |
| S12 | position | 2021 | A. Santoro, A. Lampinen, K. Mathewson, T. Lillicrap, D. Raposo | Symbolic Behaviour in Artificial Intelligence | arXiv 2102.03406 | [abs](https://arxiv.org/abs/2102.03406) | A symbol's meaning rests on a shared convention: "something is a symbol only for those who demonstrably and actively participate in this convention." The authors recommend studying symbolic *behaviour* rather than particular mechanisms. | abstract only |
| S13 | taxonomy | 2021 | M. van Bekkum, M. de Boer, F. van Harmelen, A. Meyer-Vitali, A. ten Teije | Modular Design Patterns for Hybrid Learning and Reasoning Systems: a taxonomy, patterns and use cases | arXiv 2102.11965 (*Applied Intelligence*; the page says accepted) | [abs](https://arxiv.org/abs/2102.11965) | A taxonomic vocabulary and more than 15 design patterns built from a few elementary patterns. The authors say the patterns extend and refine Kautz's categories. | abstract only |
| S14 | position | 2023 | A. Sheth, K. Roy, M. Gaur | Neurosymbolic AI – Why, What, and How | arXiv 2305.00813 (*IEEE Intelligent Systems*; the page says "to appear") | [abs](https://arxiv.org/abs/2305.00813) | Frames neurosymbolic AI through human perception (sensing into symbols) and cognition (reasoning with knowledge). Says it could help explainable, safety-constrained decisions, for example in healthcare. | abstract only |
| S15 | position | 2024 | S. Kambhampati, K. Valmeekam, L. Guan, et al. (8 authors) | Position: LLMs Can't Plan, But Can Help Planning in LLM-Modulo Frameworks | ICML 2024, PMLR 235; arXiv 2402.01817 | [abs](https://arxiv.org/abs/2402.01817) | "auto-regressive LLMs cannot, by themselves, do planning or self-verification". Proposes LLM-Modulo: LLMs in a two-way loop with external model-based verifiers. | abstract only |
| S16 | position | 2024 | Y. Zhang, Y. Cai, X. Zuo, et al. (12 authors) | The Fusion of Large Language Models and Formal Methods for Trustworthy AI Agents: A Roadmap | arXiv 2412.06512 | [abs](https://arxiv.org/abs/2412.06512) | Formal methods could make LLM outputs more reliable and certifiable. In the other direction, LLMs could make formal-methods tools easier to use and more scalable. | abstract only |
| S17 | position (debate) | 2022 | J. Browning, Y. LeCun | What AI Can Tell Us About Intelligence | *Noema*, 16 June 2022 | [page](https://www.noemamag.com/what-ai-can-tell-us-about-intelligence/) | Frames the dispute as one question: "Does symbolic manipulation need to be hard-coded, or can it be learned?" The essay leans toward treating deep learning's limits as hurdles rather than walls. | read in part (via fetch summary) |
| S18 | position (debate) | 2022 | G. Marcus | Deep Learning Alone Isn't Getting Us To Human-Like AI | *Noema*, 11 Aug 2022 | [page](https://www.noemamag.com/deep-learning-alone-isnt-getting-us-to-human-like-ai/) | A reply to S17: "Any system that leverages both symbols and neural networks is by any reasonable standard a hybrid." | read in part (via fetch summary) |

### 1.3 Surveys

| # | Kind | Year | Authors | Title | Venue / id | Link | Claim (from abstract or page) | Read status |
|---|---|---|---|---|---|---|---|---|
| S19 | survey | 2017 | T. R. Besold, A. d'Avila Garcez, S. Bader, et al. (14 authors) | Neural-Symbolic Learning and Reasoning: A Survey and Interpretation | arXiv 1711.03902 | [abs](https://arxiv.org/abs/1711.03902) | A joint survey in three parts: scope and theoretical foundations; systems and applications; open challenges and future directions. | abstract only |
| S20 | survey | 2020/2024 | G. Marra, S. Dumančić, R. Manhaeve, L. De Raedt | From Statistical Relational to Neurosymbolic Artificial Intelligence: a Survey | *Artificial Intelligence* 328:104062 (2024); arXiv 2108.11451. A shorter version appeared at the IJCAI 2020 survey track (arXiv 2003.08316). | [abs](https://arxiv.org/abs/2108.11451) | Seven dimensions shared by neurosymbolic and statistical relational AI (logical inference, syntax, semantics, learning tasks, symbolic versus subsymbolic, and others), used to position systems. | abstract only |
| S21 | survey | 2021 | S. Chaudhuri, K. Ellis, O. Polozov, R. Singh, A. Solar-Lezama, Y. Yue | Neurosymbolic Programming | *Foundations and Trends in Programming Languages* 7(3):158–243; doi 10.1561/2500000049 | [publisher](https://nowpublishers.com/article/Details/PGL-049) | Presents neurosymbolic programming as a generalization of classic program synthesis, uniting deep learning and program synthesis. | listing only (the publisher page returned 403; the NSF repository had no abstract; the PDF timed out) |
| S22 | survey (critical) | 2022 | K. Hamilton, A. Nayak, B. Božić, L. Longo | Is Neuro-Symbolic AI Meeting its Promise in Natural Language Processing? A Structured Review | *Semantic Web* (2022), doi 10.3233/SW-223228; arXiv 2202.12205 | [abs](https://arxiv.org/abs/2202.12205) | Checks five goals: reasoning, out-of-distribution generalization, interpretability, learning from small data, transfer. "systems where logic is compiled into the neural network lead to the most NeSy goals being satisfied". "Reasoning" is defined inconsistently across studies. | abstract only |
| S23 | survey (systematic) | 2025 | B. C. Colelough, W. Regli | Neuro-Symbolic AI in 2024: A Systematic Review | arXiv 2501.05435 (9 Jan 2025) | [abs](https://arxiv.org/abs/2501.05435) | PRISMA review of 167 papers from 2020–2024. Learning and inference account for 63%, meta-cognition for 5%. "Significant gaps remain in explainability, trustworthiness, and Meta-Cognition." | abstract only |
| S24 | survey (LLM era) | 2025 | X.-W. Yang, J.-J. Shao, L.-Z. Guo, et al. (8 authors) | Neuro-Symbolic Artificial Intelligence: Towards Improving the Reasoning Abilities of Large Language Models | IJCAI 2025 Survey Track, pp. 10770–10778; arXiv 2508.13678 (19 Aug 2025) | [abs](https://arxiv.org/abs/2508.13678) | Groups methods by three perspectives: Symbolic→LLM, LLM→Symbolic and LLM+Symbolic. Paper list: github.com/LAMDASZ-ML/Awesome-LLM-Reasoning-with-NeSy. | abstract only |
| S25 | survey (LLM era) | 2025 | K. Weng, L. Du, S. Li, et al. (7 authors) | Autoformalization in the Era of Large Language Models: A Survey | arXiv 2505.23486 (29 May 2025) | [abs](https://arxiv.org/abs/2505.23486) | Reviews autoformalization, "transforming informal mathematical propositions into verifiable formal representations", from data to evaluation, and its use to verify LLM outputs. | abstract only |
| S26 | survey | 2025/2026 | G. P. Delvecchio, L. Molfetta, G. Moro | Neuro-Symbolic Artificial Intelligence: A Task-Directed Survey in the Black-Box Models Era | IJCAI 2025 pp. 10418–10426 (per the journal reference); arXiv 2603.03177 (3 Mar 2026) | [abs](https://arxiv.org/abs/2603.03177) | Notes "the limited semantic generalizability" of NeSy methods and the difficulty of defining complex domains with predefined rules. Asks whether NeSy remains competitive with connectionist systems. | abstract only |

### 1.4 Core methods

| # | Kind | Year | Authors | Title | Venue / id | Link | Claim (from abstract or page) | Read status |
|---|---|---|---|---|---|---|---|---|
| S27 | method (probabilistic logic) | 2018 | R. Manhaeve, S. Dumančić, A. Kimmig, T. Demeester, L. De Raedt | DeepProbLog: Neural Probabilistic Logic Programming | NeurIPS 2018; arXiv 1805.10872 | [abs](https://arxiv.org/abs/1805.10872) | A probabilistic logic programming language with neural predicates, trained end to end from examples. | abstract only |
| S28 | method (differentiable logic) | 2018 | J. Xu, Z. Zhang, T. Friedman, Y. Liang, G. Van den Broeck | A Semantic Loss Function for Deep Learning with Symbolic Knowledge | ICML 2018; arXiv 1711.11157 | [abs](https://arxiv.org/abs/1711.11157) | A loss that "bridges between neural output vectors and logical constraints". Helps semi-supervised classification and structured outputs such as rankings and paths. | abstract only |
| S29 | method (differentiable ILP) | 2018 | R. Evans, E. Grefenstette | Learning Explanatory Rules from Noisy Data (∂ILP) | arXiv 1711.04574 (*JAIR*; the page says "to appear") | [abs](https://arxiv.org/abs/1711.04574) | A differentiable inductive logic programming framework trained by backpropagation. It is more robust to label noise than classical ILP and can be combined with neural networks. | abstract only |
| S30 | method (differentiable logic) | 2020/2022 | S. Badreddine, A. d'Avila Garcez, L. Serafini, M. Spranger | Logic Tensor Networks | *Artificial Intelligence* 303:103649 (2022); arXiv 2012.13635 | [abs](https://arxiv.org/abs/2012.13635) | Real Logic, "a many-valued, end-to-end differentiable first-order logic", as one language for many learning tasks. | abstract only |
| S31 | method (Neuro\|Symbolic) | 2019 | J. Mao, C. Gan, P. Kohli, J. B. Tenenbaum, J. Wu | The Neuro-Symbolic Concept Learner | ICLR 2019; arXiv 1904.12584 | [abs](https://arxiv.org/abs/1904.12584) | Learns visual concepts, words and semantic parsing from images paired with questions and answers. Sentences become symbolic programs run on object-based scene representations. | abstract only |
| S32 | method (neurosymbolic programming) | 2020 | K. Ellis, C. Wong, M. Nye, et al. (9 authors) | DreamCoder: Growing generalizable, interpretable knowledge with wake-sleep Bayesian program learning | arXiv 2006.08381 (PLDI 2021, from memory) | [abs](https://arxiv.org/abs/2006.08381) | Learns domain-specific languages and a neural search guide by wake–sleep. "It rediscovers the basics of modern functional programming, vector algebra and classical physics". | abstract only |
| S33 | method (neurosymbolic programming) | 2023 | Z. Li, J. Huang, M. Naik | Scallop: A Language for Neurosymbolic Programming | arXiv 2304.04812 (PLDI 2023, from memory) | [abs](https://arxiv.org/abs/2304.04812) | A Datalog-based language with recursion, aggregation and negation, made differentiable through provenance semirings. Evaluated on eight neurosymbolic applications. | abstract only |
| S34 | method (program-aided) | 2022 | L. Gao, A. Madaan, S. Zhou, et al. (8 authors) | PAL: Program-aided Language Models | arXiv 2211.10435 (ICML 2023, from memory) | [abs](https://arxiv.org/abs/2211.10435) | The LLM writes a program and "offloads the solution step to a runtime such as a Python interpreter". Beats larger models on 13 math, symbolic and algorithmic tasks. | abstract only |
| S35 | method (LLM as translator) | 2022 | Y. Wu, A. Q. Jiang, W. Li, M. N. Rabe, C. Staats, M. Jamnik, C. Szegedy | Autoformalization with Large Language Models | arXiv 2205.12615 (NeurIPS 2022, from memory) | [abs](https://arxiv.org/abs/2205.12615) | LLMs correctly formalize about 25% of competition problems in Isabelle/HOL. Training a prover on autoformalized theorems raises miniF2F from 29.6% to 35.2%. | abstract only |
| S36 | method (LLM + solver) | 2023 | L. Pan, A. Albalak, X. Wang, W. Y. Wang | Logic-LM: Empowering Large Language Models with Symbolic Solvers for Faithful Logical Reasoning | Findings of EMNLP 2023; arXiv 2305.12295 | [abs](https://arxiv.org/abs/2305.12295) | The LLM translates to a symbolic formulation, a deterministic solver reasons over it, and solver error messages drive self-refinement. Gains over standard and chain-of-thought prompting on five datasets. | abstract only |
| S37 | method (LLM + prover) | 2023 | T. X. Olausson, A. Gu, B. Lipkin, et al. (7 authors) | LINC: A Neurosymbolic Approach for Logical Reasoning by Combining Language Models with First-Order Logic Provers | EMNLP 2023, pp. 5153–5176; arXiv 2310.15164 | [abs](https://arxiv.org/abs/2310.15164) | The LM translates to first-order logic and a prover does the deduction. With GPT-4: +26% over chain-of-thought on ProofWriter, comparable on FOLIO. LINC and chain-of-thought fail in different ways. | abstract only |
| S38 | method (LLM + SAT/SMT) | 2023 | X. Ye, Q. Chen, I. Dillig, G. Durrett | SatLM: Satisfiability-Aided Language Models Using Declarative Prompting | NeurIPS 2023 (per the page comments); arXiv 2305.09656 | [abs](https://arxiv.org/abs/2305.09656) | The LLM writes a declarative specification rather than an imperative program, and a theorem prover solves it. Outperforms program-aided models on eight datasets. | abstract only |
| S39 | method (symbolically structured) | 2024 | J. Xu, H. Fei, L. Pan, Q. Liu, M.-L. Lee, W. Hsu | Faithful Logical Reasoning via Symbolic Chain-of-Thought | ACL 2024; arXiv 2405.18357 | [abs](https://arxiv.org/abs/2405.18357) | A "fully LLM-based framework that integrates symbolic expressions and logic rules with CoT prompting", including a verifier. No external solver. | abstract only |
| S40 | method (LLM + prover refinement) | 2024 | X. Quan, M. Valentino, L. A. Dennis, A. Freitas | Verification and Refinement of Natural Language Explanations through LLM-Symbolic Theorem Proving | EMNLP 2024 (per the page comments); arXiv 2405.01379 | [abs](https://arxiv.org/abs/2405.01379) | Explanation-Refiner: LLMs generate and formalize explanatory sentences, and a theorem prover checks validity and returns feedback for refinement. | abstract only |

### 1.5 Systems

| # | Kind | Year | Authors | Title | Venue / id | Link | Claim (from abstract or page) | Read status |
|---|---|---|---|---|---|---|---|---|
| S41 | system (Symbolic[Neuro]) | 2024 | T. H. Trinh, Y. Wu, Q. V. Le, H. He, T. Luong | Solving olympiad geometry without human demonstrations (AlphaGeometry) | *Nature* 625:476–482 | [page](https://research.google/pubs/solving-olympiad-geometry-without-human-demonstrations/) | "a neural language model, trained from scratch on our large-scale synthetic data, to guide a symbolic deduction engine". Solves 25 of 30 olympiad problems; the previous best solved 10. | abstract only (Google Research page; nature.com and PMC refused automated access) |
| S42 | system (RL + formal prover) | 2025 (12 Nov) | T. Hubert, R. Mehta, L. Sartran, et al. (38 authors) | Olympiad-level formal mathematical reasoning with reinforcement learning (AlphaProof) | *Nature* (2025), doi 10.1038/s41586-025-09833-y | [page](https://research.google/pubs/olympiad-level-formal-mathematical-reasoning-with-reinforcement-learning/) | An AlphaZero-style agent finds Lean proofs, trained on millions of autoformalized problems, with test-time RL on hard problems. With AlphaGeometry 2 it reached IMO 2024 silver-medal level. | abstract only |

### 1.6 Benchmarks, evaluations and analyses of limits

| # | Kind | Year | Authors | Title | Venue / id | Link | Claim (from abstract or page) | Read status |
|---|---|---|---|---|---|---|---|---|
| S43 | benchmark | 2022 | S. Han, H. Schoelkopf, Y. Zhao, et al. (35 authors) | FOLIO: Natural Language Reasoning with First-Order Logic | arXiv 2209.00840 (EMNLP 2024, from memory) | [abs](https://arxiv.org/abs/2209.00840) | 1,430 conclusions over 487 premise sets, with first-order logic annotations checked by an inference engine. Also usable as an NL-to-FOL translation set. | abstract only |
| S44 | benchmark / evaluation | 2024 | I. Mirzadeh, K. Alizadeh, H. Shahrokhi, O. Tuzel, S. Bengio, M. Farajtabar | GSM-Symbolic: Understanding the Limitations of Mathematical Reasoning in Large Language Models | arXiv 2410.05229 (ICLR, per the page comments) | [abs](https://arxiv.org/abs/2410.05229) | Changing only the numbers lowers accuracy, and one irrelevant clause lowers it by up to 65%. The authors hypothesize that models replicate reasoning patterns from training data. | abstract only |
| S45 | analysis (limits of NeSy) | 2023 | E. Marconato, S. Teso, A. Vergari, A. Passerini | Not All Neuro-Symbolic Concepts Are Created Equal: Analysis and Mitigation of Reasoning Shortcuts | NeurIPS 2023; arXiv 2305.19951 | [abs](https://arxiv.org/abs/2305.19951) | NeSy models "can attain high accuracy but by leveraging concepts with unintended semantics". Shortcuts are hard to remove, which questions the trustworthiness and interpretability of NeSy models. | abstract only |
| S46 | benchmark | 2024 | S. Bortolotti, E. Marconato, T. Carraro, et al. (8 authors) | A Neuro-Symbolic Benchmark Suite for Concept Quality and Reasoning Shortcuts (rsbench) | arXiv 2406.10368 (NeurIPS 2024 Datasets and Benchmarks, from memory) | [abs](https://arxiv.org/abs/2406.10368) | A benchmark suite and verification procedures for reasoning shortcuts. Learning high-quality concepts is a "far-from-solved problem" for neural and NeSy models alike. | abstract only |
| S47 | analysis (theory) | 2024 | E. van Krieken, P. Minervini, E. M. Ponti, A. Vergari | On the Independence Assumption in Neurosymbolic Learning | ICML 2024; arXiv 2404.08458 | [abs](https://arxiv.org/abs/2404.08458) | Assuming the symbols are conditionally independent yields overconfident models that "are unable to represent uncertainty over multiple valid options", and non-convex losses with disconnected minima. | abstract only |
| S48 | benchmark report | 2024 | F. Chollet, M. Knoop, G. Kamradt, B. Landers | ARC Prize 2024: Technical Report | arXiv 2412.04604 | [abs](https://arxiv.org/abs/2412.04604) | The ARC-AGI private-set best score rose from 33% to 55.5%. The report credits "deep learning-guided program synthesis and test-time training". | abstract only |

### 1.7 Frontier, 2025–2026 (dated)

| # | Kind | Date | Authors | Title | Venue / id | Link | Claim (from abstract or page) | Read status |
|---|---|---|---|---|---|---|---|---|
| S49 | frontier (benchmark) | 2025-02-17 | L. Zhang, M. Valentino, A. Freitas | Autoformalization in the Wild: Assessing LLMs on Real-World Mathematical Definitions | EMNLP 2025; arXiv 2502.12065 | [abs](https://arxiv.org/abs/2502.12065) | Def_Wiki and Def_ArXiv into Isabelle/HOL: "definitions present a greater challenge compared to existing benchmarks, such as miniF2F". Refinement and grounding in formal libraries help. | abstract only |
| S50 | frontier (system) | 2025-04-05 | X. Quan, M. Valentino, D. S. Carvalho, D. Dalal, A. Freitas | PEIRCE: Unifying Material and Formal Reasoning via LLM-Driven Neuro-Symbolic Refinement | ACL 2025 System Demonstrations, pp. 11–21; arXiv 2504.04110 | [abs](https://arxiv.org/abs/2504.04110) | LLMs propose arguments. Symbolic provers judge formal validity, and soft critics judge plausibility, coherence and parsimony, in a conjecture–criticism loop. | abstract only |
| S51 | frontier (method, latent) | 2025-05-18 | M. Valentino, G. Kim, D. Dalal, Z. Zhao, A. Freitas | Mitigating Content Effects on Reasoning in Language Models through Fine-Grained Activation Steering | AAAI 2026 (per the page comments); arXiv 2505.12189 | [abs](https://arxiv.org/abs/2505.12189) | Activation steering reduces the bias in which models conflate plausibility with validity. A conditional variant (K-CAST) gains up to 15% on models that static steering did not fix. | abstract only |
| S52 | frontier (method, latent) | 2024-08 → ACL Findings 2025 | G. Kim, M. Valentino, A. Freitas | Reasoning Circuits in Language Models: A Mechanistic Interpretation of Syllogistic Inference | Findings of ACL 2025; arXiv 2408.08590 | [abs](https://arxiv.org/abs/2408.08590) | Finds a "middle-term suppression" circuit for valid syllogisms. The mechanisms are not abstract logical primitives and are contaminated by world knowledge. | abstract only |
| S53 | frontier (method) | 2025-05-19 | E. van Krieken, P. Minervini, E. Ponti, A. Vergari | Neurosymbolic Diffusion Models | NeurIPS 2025; arXiv 2505.13138 | [abs](https://arxiv.org/abs/2505.13138) | Uses discrete diffusion to model dependencies between symbols while keeping per-step independence for scalability. Reports better accuracy and calibration among NeSy predictors. | abstract only |
| S54 | frontier (evaluation) | 2025-06-07 | P. Shojaee, I. Mirzadeh, K. Alizadeh, M. Horton, S. Bengio, M. Farajtabar | The Illusion of Thinking: Understanding the Strengths and Limitations of Reasoning Models via the Lens of Problem Complexity | NeurIPS 2025 (per the page comments); arXiv 2506.06941 | [abs](https://arxiv.org/abs/2506.06941) | "LRMs face a complete accuracy collapse beyond certain complexities". Reasoning models do not reliably apply explicit algorithms. | abstract only |
| S55 | frontier (debate) | 2025-06-10 | A. Lawsen | Comment on The Illusion of Thinking | arXiv 2506.09250 | [abs](https://arxiv.org/abs/2506.09250) | Attributes S54's collapse mainly to experimental design: output-token limits, scoring that does not separate failure types, and unsolvable instances. Asking for generating functions recovers accuracy. | abstract only |
| S56 | frontier (position) | 2025-06-02 (rev. 2026-01-16) | T. Woydt, M. Willig, A. Wüst, et al. (7 authors) | Fodor and Pylyshyn's Legacy: Still No Human-like Systematic Compositionality in Neural Networks | arXiv 2506.01820 | [abs](https://arxiv.org/abs/2506.01820) | Position: meta-learning succeeds only under a narrow definition, and "there is no human-like systematic compositionality learned in neural networks." | abstract only |
| S57 | frontier (method) | 2025-10-08 | L. Xu, P. Beckmann, M. Valentino, A. Freitas | Adaptive LLM-Symbolic Reasoning via Dynamic Logical Solver Composition | arXiv 2510.06774 (EACL 2026, per a search listing) | [abs](https://arxiv.org/abs/2510.06774) | Infers the needed reasoning type (LP, FOL, CSP, SMT) and routes to a matching solver. "LLMs are effective at predicting the necessary formal reasoning strategies with an accuracy above 90 percent." | abstract only |
| S58 | frontier (position) | 2025-12-19 | A. d'Avila Garcez | Neurosymbolic AI: towards sound reasoning and causal learning and the road to AGI | preprint, City Research Online eprint 36826 | [pdf](https://www.staff.city.ac.uk/~aag/papers/NeSyAIGarcez2025) | Defines neurosymbolic AI through the "neurosymbolic cycle": extract, reason, re-instil. Argues for model compression and knowledge reuse over more compute, and names knowledge extraction as "the main bottleneck". | read in part (abstract, sections 1, 2.1, 4.1, 5, conclusion) |
| S59 | frontier (position) | AAAI-26 (2026) | V. Belle, G. Marcus | The Future Is Neuro-Symbolic: Where Has It Been, and Where Is It Going? | AAAI 2026, Emerging Trends in AI; *Proc. AAAI* 40:40954–40961; doi 10.1609/aaai.v40i48.42130 | [AAAI](https://ojs.aaai.org/index.php/AAAI/article/view/42130) | "We argue against the 'scaling is all you need' hypothesis". Neuro-symbolic methods are presented as the most promising route to pattern recognition with robust reasoning. | abstract only (via the papers.cool mirror; the AAAI site blocked automated access) |
| S60 | frontier (position) | 2026-04-05 | J. Chan, R. Gaizauskas, Z. Zhao | Position: Logical Soundness is not a Reliable Criterion for Neurosymbolic Fact-Checking with LLMs | ICLR 2026 Workshop on Logical Reasoning of LLMs; arXiv 2604.04177 | [abs](https://arxiv.org/abs/2604.04177) | "We argue that such approaches structurally fail to detect misleading claims": logically valid conclusions can invite unsupported human inferences. LLMs should check formal outputs. | abstract only |
| S61 | frontier (position) | 2026-06-12 | M. Goodale, S. Mascarenhas | Fodor and Pylyshyn's Systematicity Challenge Still Stands | *TACL* (accepted); arXiv 2606.14512 | [abs](https://arxiv.org/abs/2606.14512) | The meta-learning model of S64 fails on rules slightly outside its training distribution. "We conclude that Fodor and Pylyshyn's challenge to neural networks remains unmet." | abstract only |
| S62 | frontier (benchmark) | 2026-07 | M. Valentino, L. Ranaldi, G. Pucci, F. Ranaldi, A. Freitas | SemEval-2026 Task 11: Disentangling Content and Formal Reasoning in Large Language Models | SemEval 2026, pp. 3716–3730 | [ACL Anthology](https://aclanthology.org/2026.semeval-1.450/) | A multilingual syllogism task measuring the content effect. "explicit symbolic verification remains the most reliable strategy". Multilingual settings and longer contexts remain open. | abstract only |
| S63 | frontier (position) | NeurIPS 2026 | C. Squires, Y. Xie, S. Stepputtis, K. Sycara, P. Ravikumar | Position: Neurosymbolic AI is a strong technical foundation for trustworthy, deployable AI by design | NeurIPS 2026, Position Paper track | [page](https://neurips.cc/virtual/2026/poster/140018) | Names four capabilities that NeSy supports: knowledge integration, conceptual alignment, direct modifiability, structured generalization. Calls NeSy "one of the most coherent and practical technical foundations". | abstract only |
| S64 | debate (counterpoint) | 2023-10 | B. M. Lake, M. Baroni | Human-like systematic generalization through a meta-learning neural network | *Nature* 623:115–121; doi 10.1038/s41586-023-06668-3 | [listing](https://ideas.repec.org/a/nat/nature/v623y2023i7985d10.1038_s41586-023-06668-3.html) | Meta-learning for compositionality (MLC) reaches or exceeds human-level systematic generalization in an instruction-learning paradigm. | listing only (Nature, PMC and the UPF repository refused automated access) |
| S65 | tutorial | 2025 | A. Freitas, M. Valentino, D. Carvalho | Neuro-Symbolic Natural Language Processing (tutorial, 181 slides) | EMNLP 2025 tutorial (venue per our brief; the extracted text names only ai-reasoning.net) | local text extract | See section 2. | read in full (text extracted from the slides; figures, plots and tables that exist only as images were not seen) |

---

## 2. The EMNLP 2025 tutorial "Neuro-Symbolic Natural Language Processing" (S65)

Source: the text extracted from the 181-slide PDF. We read it as data. The text contains no
instructions that bear on this record. Figures, result tables and plots are not in the extracted
text, so any numbers shown only on slide images were not seen.

### 2.1 Outline

- **Objectives.** A "deep dive on language & reasoning": understanding and qualifying it, and
  deciding "what should be done by LLMs vs symbolic methods"; then how to build neuro-symbolic
  models. Disclaimers: coherence is put before exhaustiveness, and knowledge graphs are not covered.
- **Part 1, about 30%, "heavily conceptual (intentionally)".**
  - *Motivation:* "The movement towards 'making it explicit'". Implicit material inference can be
    turned into explicit and, at the limit, fully formal inference. Two examples: mathematical
    discovery (the Liquid Tensor Experiment in Lean, more than 12 experts over about 18 months,
    and autoformalization by LLMs as the scaling route), and inference control in molecular tumor
    boards (evidence-based clinical reasoning).
  - *What is reasoning:* a working definition, both human and computational. Reasoning is
    elicitation; a move from System 1 to System 2; mediated by language; normative; metacognitive;
    "predominantly material but it can be formal". A spectrum of reasoning types: abductive,
    definitional, argumentative, evidence-based, case-based, counterfactual, deductive, inductive,
    mechanistic, frequentist, Bayesian, causal, arithmetic, equational, automated theorem proving.
  - *Do LLMs reason:* qualitative and task-dataset arguments on both sides, with GSM-Symbolic
    (S44) as the "cons" case.
  - *Reasonable expectations for LLMs:* "non-human reasoners constrained to a linguistic universe";
    effective at material inference and explanation; "good enough formalizers"; "not consistent
    factual memorizers" (System 2a, served by RAG); "not full symbolic/formal reasoners"
    (System 2b).
  - *A map:* analyticity against inference scale, placing System 1, System 2, System 2a (RAG,
    NL2SQL, NL2SPARQL) and System 2b (code generation, autoformalization, agentic), joined by
    "neuro-symbolic feedback (inference time)".
  - *Formal representations of language:* syntax, Montague compositionality, Davidsonian and
    neo-Davidsonian event semantics, AMR, and SRL / argument structure, arranged on a "formality
    spectrum". Less structure is robust and flexible; more structure is expressive and controlled
    but "more brittle".
  - *Formal inference:* propositional logic, FOL, description logics, second-order, modal and
    deontic logics; deduction, abduction and induction.
  - *Material inference:* scientific explanations (EntailmentBank), unification and abstraction,
    logical validity of explanations, and Walton's argumentation schemes.
- **Part 2, about 70%: neuro-symbolic paradigms, "controlling LLM inference".**
  - *Framing:* "A core challenge in Artificial Intelligence (AI) is the integration of material and
    formal inference." LLMs are "biased towards the latter [material], often conflating content
    plausibility with formal validity." Evidence: content effects (S6) and syllogistic reasoning in
    biology (Wysocka et al., NAACL 2025).
  - *Three categories*, the taxonomy below, each with methods and stated limitations.
  - *Neuro-symbolic agentic reasoning*, with the practical definition "Models which coordinate the
    composition of different inference functions". Functions: context control, generative,
    computational/symbolic. The architecture has an orchestrator, a registry, a scratchpad,
    short-term memory, a materialized-inference log and MCP. "Controlled extensional context"
    comes through ontologies, SPARQL, SQL and RAG. Examples are multi-omics evidence-based
    reasoning ("> 2 weeks to 5 mins", "> 100x more evidence", as stated on the slide) and mechanism
    design (Gandarela et al., arXiv 2505.17607; LLM-SR).
  - *Concluding remarks:* trends and challenges (section 2.4).

### 2.2 The tutorial's taxonomy

One vertical axis runs from **formal representation** ("High Verifiability, Formal Guarantees") to
**latent representation** ("High Flexibility, Scalability"). It holds three bands:

1. **Hard neuro-symbolic integration (LLMs + symbolic solvers).** The LLM translates to a formal
   language (Isabelle, Lean, Prolog, SymPy) and the solver derives the answer. Extensions:
   - LLM–symbolic *refinement*: abduction, proof sketches and the solver's error log fed back at
     inference time.
   - Inductive LLM + ILP.
   - Multi-inference / adaptive solver choice.
   - Soft (LLM-judge) and hard (solver) critiques combined.

   Stated limitations of the base pipeline: it assumes complete information; the tasks are pure
   formal logic with the LLM used mainly to formalize; there is "No ways to explicitly correct or
   refine errors". Stated limitations of the band: autoformalization of complex real-world problems,
   scalability with expressive solvers, and weak self-refinement in small models.
2. **Symbolically structured reasoning.** "No need for external symbolic solvers, prioritizing
   flexibility over formal rigour". Examples: symbolic CoT, quasi-symbolic abstractions,
   symbolically guided process supervision. Stated limitations: "Compromises rigour and
   verifiability for flexibility"; "Faithfulness cannot be guaranteed."
3. **Latent inference-time interventions.** "Achieve latent-space disentanglement between material
   and formal inference", for example activation steering and reasoning-circuit analysis. Its
   hypothesis: "symbolic reasoning circuits are learned implicitly by the models, but they get
   contaminated by contextual knowledge". Formally controlled sentence embedding spaces (VAEs with
   formal priors; the LangVAE and LangSpace libraries) also belong here.

Agentic reasoning sits over all three as the orchestration layer.

### 2.3 Key references cited on the slides

We checked those in our table:

- Wu et al. 2022 (S35); Ye et al. 2023 (S38); Olausson et al. 2023 (S37); Pan et al. 2023 (S36)
- Quan et al. 2024 (S40); Xu et al. 2024 (S39); Kim et al. 2025 (S52); Valentino et al. 2025 (S51)
- Xu et al. 2025 (S57); Zhang et al. 2025 (S49); PEIRCE (S50)
- Lampinen et al. 2024 (S6); Mirzadeh et al. 2024 (S44)

Cited on the slides but **not checked** by us, recorded as the slides give them:

- Quan et al. 2025 (refinement interventions)
- Leang et al. 2025; Ranaldi et al. 2025 (quasi-symbolic abstractions); Tan et al. 2025
  (symbolically guided process supervision)
- De Souza et al. 2025 (LLM + ILP; the slide says it is "competitive with specialized ILP solvers
  (i.e. Popper)"); Cropper & Dumančić 2022 (ILP)
- Wysocka et al., NAACL 2025 (syllogisms in biology)
- Dalvi et al., EMNLP 2021 (EntailmentBank); Valentino & Freitas, *Philosophy & Technology* 2021;
  Valentino et al., IWCS 2021
- Zhang, Carvalho & Freitas, ACL 2024; Carvalho et al., EMNLP 2025 (LangVAE)
- Gandarela et al., arXiv 2505.17607
- Turpin et al. 2024; Dziri et al. 2024; Geirhos et al. 2020
- Code: github.com/neuro-symbolic-ai/peirce, github.com/idiap/adaptive_symbolic_reasoning
- Paper list: github.com/LAMDASZ-ML/Awesome-LLM-Reasoning-with-NeSy

### 2.4 Open challenges as the slides state them

- "Seamless integration of material + formal reasoning."
- "Addressing real-world domains (going beyond toy models)."
- "Epistemologically/formally-informed NS architectures."
- "Multi-inference NS architectures", going "beyond formal -> equational, causal, mechanistic,
  simulation".
- "Evaluating complex reasoning": agentic reasoning, and "Evaluation beyond gold standards (soft and
  hard critiques)".
- "Close integration of reasoning inductive biases", including "Formally informed synthetic data
  generation".
- "Mechanistic understanding on reasoning in transformers."
- On autoformalization: "Existing benchmarks for autoformalization focus on relatively simple
  statements". "Real-world definitions define a challenging frontier."
- On steering: "further studies are required to understand the conditions enabling cross-task and
  domain generalization."

---

## 3. Definitions and taxonomies, as the sources state them

- **Kautz's six designs (S7)**, each with its example:
  1. *Symbolic Neuro symbolic*: "the deep learning SOP (standard operating procedure) for natural
     language processing". Symbols in, symbols out, a network in between.
  2. *Symbolic[Neuro]*: "a Neural pattern recognition subroutine within a symbolic problem solver"
     (AlphaGo: MCTS with a neural evaluation function).
  3. *Neuro | Symbolic*: a network turns non-symbolic input into a symbolic structure that a
     symbolic reasoner processes (NS-CL, S31).
  4. *Neuro: Symbolic → Neuro*: the standard architecture "with a special training regime based on
     symbolic rules" (transformers trained on symbolic mathematics).
  5. *Neuro_{Symbolic}*: "transforms symbolic rules into templates for structures within the neural
     network" (tensor product representations, S2; LTN, S30).
  6. *Neuro[Symbolic]*: "embed a symbolic reasoning engine inside a neural engine", modelled on
     System 1 and System 2, with System 1 deciding when to call System 2.

  Kautz adds: "This is only one possible taxonomy of neuro-symbolic system; see Garcez and Lamb
  (2020) for another."
- **Garcez and Lamb's reading (S8).** They read the same designs as Types 1–6, from standard deep
  learning (Type 1) to "true symbolic reasoning inside a neural engine" (Type 6). They place
  DeepProbLog and NS-CL in Type 3, Logical Neural Networks in Type 4, and LTN and TPR in Type 5.
  They state that "a fully-fledged Type 6 system for combinatorial reasoning does not exist yet."
  They name five ingredients: "gradient-based optimization, modularity, symbolic language,
  reasoning and constraint satisfaction."
- **The neurosymbolic cycle (S58).** Neurosymbolic AI is defined "pragmatically as the application
  of the neurosymbolic cycle": translate symbols into networks, and extract symbols from trained
  networks. The paper separates *neurosymbolic integration* (formal reasoning inside networks) from
  *neurosymbolic hybrid systems* (a symbolic component plus a neural one).
- **Design patterns (S13):** more than 15 patterns built from elementary ones, refining Kautz.
- **Seven dimensions (S20)** shared with statistical relational AI, including the type of logical
  inference, syntax, semantics, learning tasks, symbolic versus subsymbolic representation, and
  degree of integration.
- **LLM-era perspectives (S24):** Symbolic→LLM, LLM→Symbolic, LLM+Symbolic.
- **Neurosymbolic programming (S21):** a generalization of program synthesis that unites it with
  deep learning. Examples in the table: DreamCoder (S32), Scallop (S33), PAL (S34).
- **The tutorial's axis (S65):** formal against latent representation, with hard integration,
  symbolically structured reasoning and latent interventions as its three bands.
- **Symbols as convention (S12):** a symbol is defined by participation in a convention, not by a
  mechanism.

---

## 4. What the field knows

These are results the sources report and later work builds on. Each is given as the source states
it.

- **Solvers and interpreters help on problems that are fully specified.**
  - Offloading computation to an interpreter beats chain-of-thought with larger models on 13 math,
    symbolic and algorithmic tasks (S34).
  - LLM-to-FOL translation with a prover gains +26% over chain-of-thought on ProofWriter with GPT-4
    and is comparable on FOLIO (S37).
  - Declarative specifications solved by a prover beat program-aided models on eight datasets (S38).
  - Across the participating systems, the SemEval-2026 task paper reports that "explicit symbolic
    verification remains the most reliable strategy" for formal validity (S62).
- **Solver feedback can drive the LLM's repair of its own formalization** (S36, S40). The tutorial
  states the condition: the problem "has to be completely specified" (S65).
- **Translation is the bottleneck, and it worsens on real text.**
  - About 25% of competition problems were formalized correctly in 2022 (S35).
  - Real-world definitions are harder than miniF2F (S49).
- **A learned model guiding symbolic search reaches olympiad level in formal domains.**
  AlphaGeometry solves 25 of 30 geometry problems (S41). AlphaProof with AlphaGeometry 2 reached
  IMO 2024 silver-medal level (S42).
- **Language models show content effects, as humans do.** Validity judgments follow plausibility
  (S6). The effect is widespread in open models and worse outside English (S62). One circuit-level
  account finds syllogism mechanisms contaminated by world knowledge (S52).
- **LLM reasoning is sensitive to surface changes.** Changing only the numbers lowers accuracy, and
  one irrelevant clause lowers it by up to 65% (S44).
- **Logic can be a training signal.** Constraints enter as a differentiable loss or a many-valued
  logic (S28, S30). Neural predicates sit inside a probabilistic logic program trained end to end
  (S27). Rule induction can be differentiable and tolerant of noise (S29).
- **NeSy learning has known failure modes of its own.**
  - With label-only supervision, models can learn concepts "with unintended semantics" (S45).
    Concept quality stays "far-from-solved" (S46).
  - The independence assumption provably leads to overconfidence and to hard optimization (S47).
- **Program synthesis guided by deep learning, together with test-time training, drove the ARC-AGI
  gains in 2024** (S48).
- **Across NeSy-for-NLP studies, logic compiled into the network met the most stated goals** (S22).

---

## 5. What the field lists as open

Each problem in the field's own words, with its source.

1. **Knowledge extraction at scale.**
   - "First-order logic and higher-order knowledge extraction from very large networks that is
     provably sound and yet efficient" (S8, Challenge 1).
   - Knowledge extraction is "the main bottleneck in the application of the neurosymbolic cycle at
     scale" (S58).
2. **Combinatorial reasoning over what a network has learned.**
   - "Goal-directed commonsense and efficient combinatorial reasoning about what has been learned
     by a complex deep network trained on large amounts of multimodal data" (S8, Challenge 2).
   - "a fully-fledged Type 6 system for combinatorial reasoning does not exist yet" (S8).
3. **Human–system communication.** "Human-network communication as part of a multi-agent system
   that promotes communication and argumentation protocols" (S8, Challenge 3).
4. **Proofs of what each neural architecture can represent.** "Proofs of correspondence ... Similar
   proofs are required for first-order and higher-order logic" (S8). "there are many forms of
   knowledge representation and reasoning to be mapped onto networks (analogy, modal, epistemic and
   higher-order logic, temporal, normative, abductive, abstract reasoning)" (S58).
5. **Benchmarks and a shared definition of reasoning.**
   - "Neurosymbolic AI is in need of standard benchmarks and associated comprehensibility tests"
     (S8).
   - "Reasoning" is defined inconsistently; S22 calls for human reasoning theories and better
     benchmarks.
   - The tutorial calls for "Evaluation beyond gold standards (soft and hard critiques)" (S65).
6. **Autoformalization of real, underspecified text.** "Autoformalization for complex, real-world
   problems is still a major challenge" (S65). Definitions in the wild are harder than miniF2F
   (S49).
7. **Integrating material and formal inference.** "Seamless integration of material + formal
   reasoning" (S65). "A core challenge in Artificial Intelligence (AI) is the integration of
   material and formal inference" (S65, citing S50).
8. **Concept quality and reasoning shortcuts.** Shortcuts are hard to mitigate and cast doubt on
   NeSy's trustworthiness and interpretability (S45). Concept quality is a "far-from-solved problem"
   (S46).
9. **Accumulation of errors.** "Auto-regressive models compound approximation errors as the
   calculations iterate" (S58, section 4.1).
10. **Faithfulness without a solver.** For symbolically structured prompting, "Faithfulness cannot
    be guaranteed" (S65).
11. **Gaps in coverage.** "Significant gaps remain in explainability, trustworthiness, and
    Meta-Cognition" (S23).
12. **Content bias across languages and long contexts.** The SemEval-2026 task paper names
    multilingual settings and longer contexts as open challenges (S62; paraphrased from the
    abstract page).

---

## 6. Debates

1. **Must symbols be built in, or can they be learned?**
   - *Built in, or hybrid:* Marcus (S10, S18); Belle and Marcus (S59); Garcez (S58).
   - *Learned, with limits as "hurdles":* Browning and LeCun (S17). They place Hinton on this side.
   - Kautz describes the two camps as being "in violent agreement" on the need to combine neural
     and symbolic methods (S7).
   - Santoro et al. move the question from mechanism to behaviour (S12).
2. **Scale against structure.**
   - *Scale wins:* Sutton holds that general methods that use more computation win and that
     building in human knowledge "plateaus and even inhibits further progress" (S5).
   - *Structure:* Belle and Marcus argue "against the 'scaling is all you need' hypothesis" (S59).
     Garcez proposes compression and knowledge reuse "instead of ever increasing compute power"
     (S58).
   - S26 asks whether NeSy remains competitive with connectionist systems.
3. **Systematicity, from 1988 to 2026.**
   - *The challenge:* Fodor and Pylyshyn (S1).
   - *Claimed met by meta-learning:* Lake and Baroni (S64).
   - *Claimed unmet:* Woydt et al. (S56); Goodale and Mascarenhas (S61).
4. **Do LLMs and reasoning models reason?**
   - *Pattern replication or collapse:* GSM-Symbolic (S44); Illusion of Thinking (S54).
   - *The collapse is an evaluation artefact:* Lawsen (S55).
   - *Cannot plan or self-verify alone:* Kambhampati et al. (S15).
   - *Content effects resemble human ones:* Dasgupta et al. (S6).
5. **Where should the logic live?**
   - *In an external solver:* LINC, Logic-LM and SatLM (S36–S38), with SemEval's finding (S62).
     LLM-Modulo argues for a two-way loop rather than one-way translation (S15).
   - *Compiled into the network:* S22's finding; LTN and TPR (S30, S2).
   - *Recovered in the activations:* steering and circuits (S51, S52).
   - Kautz favours Neuro[Symbolic], a solver called by the neural system (S7). The tutorial
     presents the choice as a trade between verifiability and flexibility (S65).
6. **Is logical validity the right target?**
   - *Formal verification as the check:* S36–S38, S40.
   - *Soundness is not enough:* Chan et al. argue that soundness "structurally fail[s] to detect
     misleading claims" (S60). PEIRCE pairs hard solvers with soft critics of plausibility (S50).
     The tutorial treats material inference as a first-class partner (S65).
7. **Does NeSy deliver the interpretability it claims?**
   - *For:* S9, S14, S63.
   - *Against:* S45 and S46 show concepts with unintended meaning behind correct answers. S47 shows
     a standard modelling assumption distorts uncertainty, and S53 is proposed in response.

---

## 7. Leads not located, and access notes

- **Neurosymbolic Programming (S21):** the publisher page returned 403, the NSF repository page had
  an empty abstract field, and the author's PDF timed out. The row is listing only.
- **Fodor and Pylyshyn (S1), Smolensky (S2), Lake and Baroni (S64):** we saw abstract text only
  through search listings. PhilArchive, Nature, PMC and a university repository refused automated
  access.
- **AAAI pages (S59), Nature and PMC (S41, S42):** bot protection or a login redirect. We used
  papers.cool and Google Research pages instead.
- **Kautz's lecture slides** (the original 2020 talk) were not fetched. The taxonomy comes from the
  2022 article text.
- **The Marcus–Bengio debate (Montreal, December 2019)** is not in the table. We did not search for
  a primary record of it.
- **Valiant, "Three problems in computer science" (JACM 50, 2003)** is cited by S9 and S58. We saw
  only an index listing (JACM 50:96–99), so it is not tabled.
- **Tutorial references not checked:** listed in section 2.3.
