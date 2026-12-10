# Field map 03: autoformalization and formal verification with LLMs

Scouted 2026-12-10. This map records sources; it does not judge them. Nothing here is a decision.

**Scope.** Autoformalization of mathematics (Lean, Isabelle), of specifications and code, and of
policies, regulations and law. Faithfulness of a formalization to its natural-language intent and
how it is measured. Formal verification of LLM outputs and of LLM-generated code.
Verifier-in-the-loop methods and solver feedback. The "guaranteed safe AI" agenda and other
position papers linking formal methods to AI safety. Benchmarks for autoformalization and verified
generation.

**Method.** Built-in web search and web fetch only. Abstracts were read on arXiv abstract pages or
through the arXiv export API (which returns the same abstract text), on ACL Anthology, on
NeurIPS/ICML virtual pages, and on primary lab or author pages. Fetched pages pass through a
summarizing step, so a page "read in part" means the sections named were read through that step,
not line by line by a person.

**Read status values.** read in full · read in part · abstract only · listing only · from memory.
Venue details marked *(from memory)* were not checked.

**Kind values.** foundation · position · survey · method · system · benchmark · frontier.
Items dated 2025–2026 that are not positions or surveys are marked `frontier` with their
underlying kind.

---

## Sources (45)

| # | Kind | Date | Title | Authors | Venue / id | URL | Claim (from abstract or page) | Read status |
|---|---|---|---|---|---|---|---|---|
| 1 | foundation | 2018-05-10 | First Experiments with Neural Translation of Informal to Formal Mathematics | Qingxiang Wang, Cezary Kaliszyk, Josef Urban | CICM 2018 submission; arXiv 1805.06502 | https://arxiv.org/abs/1805.06502 | Trains neural translators from informalized LaTeX to Mizar; the best configurations generate correct Mizar statements on 65.73% of the inputs. | abstract only |
| 2 | position | 2020 | A Promising Path Towards Autoformalization and General Artificial Intelligence | Christian Szegedy | CICM 2020, Springer LNAI 12236, pp. 3–20, DOI 10.1007/978-3-030-53518-6_1 | https://research.google/pubs/a-promising-path-towards-autoformalization-and-general-artificial-intelligence/ | Argues that "autoformalization is a promising path for systems to learn sophisticated, general purpose reasoning" in mathematics and computer science; outlines a path and surveys supporting results. | abstract only |
| 3 | position | 2016-06-27 | Towards Verified Artificial Intelligence | Sanjit A. Seshia, Dorsa Sadigh, S. Shankar Sastry | arXiv 1606.08514 (later CACM version: from memory) | https://arxiv.org/abs/1606.08514 | "We describe five challenges for achieving Verified AI, and five corresponding principles for addressing these challenges." The abstract does not name the five. | abstract only |
| 4 | foundation | 2021-03-04 | Catala: A Programming Language for the Law | Denis Merigoux, Nicolas Chataing, Jonathan Protzenko | DOI 10.1145/3473582 (ICFP 2021 / PACMPL: from memory); arXiv 2103.03198 | https://arxiv.org/abs/2103.03198 | Introduces Catala, "a new programming language that we specifically designed to allow a straightforward and systematic" translation of law into executable code (the end of the sentence was cut in our fetch). | abstract only |
| 5 | benchmark | 2021-08-31 | MiniF2F: a cross-system benchmark for formal Olympiad-level mathematics | Kunhao Zheng, Jesse Michael Han, Stanislas Polu | ICLR 2022; arXiv 2109.00110 | https://arxiv.org/abs/2109.00110 | A dataset of formal Olympiad-level problem statements across several formal systems, with GPT-f baseline results. | abstract only |
| 6 | foundation | 2022-05-25 | Autoformalization with Large Language Models | Yuhuai Wu, Albert Q. Jiang, Wenda Li, Markus N. Rabe, Charles Staats, Mateja Jamnik, Christian Szegedy | arXiv 2205.12615 (NeurIPS 2022: from memory) | https://arxiv.org/abs/2205.12615 | LLMs "correctly translate a significant portion (25.3%) of mathematical competition problems perfectly" into Isabelle/HOL; training a prover "on these autoformalized theorems" gives a new state of the art on miniF2F. | abstract only |
| 7 | method | 2022-10-21 | Draft, Sketch, and Prove: Guiding Formal Theorem Provers with Informal Proofs | Albert Q. Jiang, Sean Welleck, Jin Peng Zhou, Wenda Li, Jiacheng Liu, Mateja Jamnik, Timothée Lacroix, Yuhuai Wu, Guillaume Lample | arXiv 2210.12283 (ICLR 2023: from memory) | https://arxiv.org/abs/2210.12283 | Informal proofs are turned into formal proof sketches (Isabelle) that guide an automated prover; success rises "from 20.9% to 39.3%". | abstract only |
| 8 | benchmark | 2023-02-24 | ProofNet: Autoformalizing and Formally Proving Undergraduate-Level Mathematics | Zhangir Azerbayev, Bartosz Piotrowski, Hailey Schoelkopf, Edward W. Ayers, Dragomir Radev, Jeremy Avigad | arXiv 2302.12433 | https://arxiv.org/abs/2302.12433 | A benchmark for autoformalization and formal proving of undergraduate mathematics in Lean; introduces prompt retrieval and distilled backtranslation for statement autoformalization. | abstract only |
| 9 | method | 2023-05-20 | Logic-LM: Empowering Large Language Models with Symbolic Solvers for Faithful Logical Reasoning | Liangming Pan, Alon Albalak, Xinyi Wang, William Yang Wang | Findings of EMNLP 2023; arXiv 2305.12295 | https://arxiv.org/abs/2305.12295 | An LLM translates a problem into a symbolic form, a solver infers, and solver error messages drive self-refinement; average gain of 39.2% over the LLM alone with standard prompting. | abstract only |
| 10 | position | 2023-09-05 | Provably safe systems: the only path to controllable AGI | Max Tegmark, Steve Omohundro | arXiv 2309.01933 | https://arxiv.org/abs/2309.01933 | Proposes building AGI that provably satisfies human-specified requirements, argues this "will soon be technically feasible using advanced AI for formal verification", and that "it is the only path which guarantees safe controlled AGI." | abstract only |
| 11 | method | 2023-10-03 | Can Large Language Models Transform Natural Language Intent into Formal Method Postconditions? | Madeline Endres, Sarah Fakhoury, Saikat Chakraborty, Shuvendu K. Lahiri | FSE 2024 (PACMSE); arXiv 2310.01831 | https://arxiv.org/abs/2310.01831 | Defines nl2postcond (natural language to checkable postconditions) with metrics for correctness and discriminative power; generated postconditions "were able to catch 64 real-world historical bugs from Defects4J." | abstract only |
| 12 | method | 2023-10-26 | Clover: Closed-Loop Verifiable Code Generation | Chuyue Sun, Ying Sheng, Oded Padon, Clark Barrett | arXiv 2310.17807 | https://arxiv.org/abs/2310.17807 | "Clover performs consistency checks among code, docstrings, and formal annotations"; accepts up to 87% of correct instances with no false positives on adversarial incorrect ones; found 6 incorrect programs in the human-written MBPP-DFY-50 set. | abstract only |
| 13 | method | 2024-03-26 | Don't Trust: Verify -- Grounding LLM Quantitative Reasoning with Autoformalization | Jin Peng Zhou, Charles Staats, Wenda Li, Christian Szegedy, Kilian Q. Weinberger, Yuhuai Wu | ICLR 2024; arXiv 2403.18120 | https://arxiv.org/abs/2403.18120 | Autoformalizes LLM answers to math word problems (Isabelle) and uses formal checks to reject inconsistent ones; "consistently better heuristic than vanilla majority voting". | abstract only |
| 14 | survey | 2024-04-15 | A Survey on Deep Learning for Theorem Proving | Zhaoyu Li, Jialiang Sun, Logan Murphy, Qidong Su, Zenan Li, Xian Zhang, Kaiyu Yang, Xujie Si | arXiv 2404.09939 | https://arxiv.org/abs/2404.09939 | Survey of deep learning for theorem proving (autoformalization, premise selection, proof step generation, proof search, datasets), with "a critical discussion on the persistent challenges". | abstract only |
| 15 | position | 2024-05-10 | Towards Guaranteed Safe AI: A Framework for Ensuring Robust and Reliable AI Systems | David "davidad" Dalrymple, Joar Skalse, Yoshua Bengio, Stuart Russell, Max Tegmark, Sanjit Seshia, Steve Omohundro, Christian Szegedy, Ben Goldhaber, Nora Ammann, Alessandro Abate, Joe Halpern, Clark Barrett, Ding Zhao, Tan Zhi-Xuan, Jeannette Wing, Joshua Tenenbaum | arXiv 2405.06624 | https://arxiv.org/abs/2405.06624 | Defines guaranteed safe (GS) AI by three components: a world model, a safety specification, and a verifier that yields "an auditable proof certificate that the AI satisfies the safety specification relative to the world model"; grades each component by levels (verifier Levels 0–10; "we need a verifier at Level 8, 9, or 10"). | read in part (abstract, components, levels, challenges; related-work and later sections not read) |
| 16 | benchmark | 2024-06-11 | Reliable Evaluation and Benchmarks for Statement Autoformalization | Auguste Poiroux, Gail Weiss, Viktor Kunčak, Antoine Bosselut | EMNLP 2025; arXiv 2406.07222 | https://arxiv.org/abs/2406.07222 | Introduces BEq+, an automated equivalence metric that "correlates strongly with human judgment", plus ProofNetVerif and new Lean 4 benchmarks; current techniques "can achieve up to 45.1% accuracy on undergraduate mathematics". | abstract only |
| 17 | method | 2024-06-14 | Evaluating LLM-driven User-Intent Formalization for Verification-Aware Languages | Shuvendu K. Lahiri | FMCAD 2024; arXiv 2406.09757 | https://arxiv.org/abs/2406.09757 | Proposes evaluating LLM-written specifications in verification-aware languages (Dafny, F*) by "symbolically testing specifications"; the automated metric agrees closely with a human-labeled set of Dafny specifications; outlines verification challenges for wider use. | abstract only |
| 18 | position | 2024-08-19 | Limitations on Formal Verification for AI Safety | Andrew Dickson | LessWrong / AI Alignment Forum post | https://www.lesswrong.com/posts/B2bg677TaS4cmDPzL/limitations-on-formal-verification-for-ai-safety | Argues "we should be extremely skeptical of claims that formal verification-based approaches will provide strong guarantees" against major AI threats in the near term; responds to items 10 and 15. | read in part |
| 19 | method | 2024-10-14 | FormalAlign: Automated Alignment Evaluation for Autoformalization | Jianqiao Lu, Yingjia Wan, Yinya Huang, Jing Xiong, Zhengying Liu, Zhijiang Guo | arXiv 2410.10135 | https://arxiv.org/abs/2410.10135 | A learned evaluator of informal–formal alignment trained with "a dual loss that combines a pair of mutually enhancing autoformalization and alignment tasks"; Alignment-Selection Score 11.58% higher than GPT-4 on FormL4-Basic. | abstract only |
| 20 | position | 2024-12-09 | The Fusion of Large Language Models and Formal Methods for Trustworthy AI Agents: A Roadmap | Yedi Zhang, Yufan Cai, Xinyue Zuo, Xiaokun Luan, Kailong Wang, Zhe Hou, Yifan Zhang, Zhiyuan Wei, Meng Sun, Jun Sun, Jing Sun, Jin Song Dong | arXiv 2412.06512 | https://arxiv.org/abs/2412.06512 | Roadmap for combining LLMs with formal methods (formal methods to make LLMs reliable; LLMs to make formal methods usable) toward trustworthy agents. | abstract only |
| 21 | method | 2024-12-09 | AlphaVerus: Bootstrapping Formally Verified Code Generation through Self-Improving Translation and Treefinement | Pranjal Aggarwal, Bryan Parno, Sean Welleck | arXiv 2412.06176 | https://arxiv.org/abs/2412.06176 | Generates verified Verus code without human intervention or fine-tuning, by self-improving translation and "Treefinement" (per the title), "filtering misaligned specifications and programs to prevent reward hacking". | abstract only |
| 22 | position | 2024-12-20 | Formal Mathematical Reasoning: A New Frontier in AI | Kaiyu Yang, Gabriel Poesia, Jingxuan He, Wenda Li, Kristin Lauter, Swarat Chaudhuri, Dawn Song | arXiv 2412.16075 | https://arxiv.org/abs/2412.16075 | "In this position paper, we advocate for formal mathematical reasoning and argue that it is indispensable" for AI4Math; lists open challenges in data, algorithms, tools for mathematicians, and verified generation. | read in part (abstract and Section 4, open challenges) |
| 23 | position | 2024–2026 | Safeguarded AI (programme page and thesis) | ARIA; programme director Nora Ammann from April 2026, succeeding David "davidad" Dalrymple | ARIA programme page | https://aria.org.uk/opportunity-spaces/mathematics-for-safe-ai/safeguarded-ai | £59m programme to close the "verification gap" left by AI-written software: TA1 an open-source mathematical assurance toolkit for agents producing formally verified artefacts; applications refocused on cybersecurity in 2026 (eight projects, £22m). | read in part (programme page; thesis PDFs not read) |
| 24 | survey | 2025-05-29 | Autoformalization in the Era of Large Language Models: A Survey | Ke Weng, Lun Du, Sirui Li, Wangyue Lu, Haozhe Sun, Hengyu Liu, Tiancheng Zhang | arXiv 2505.23486 | https://arxiv.org/abs/2505.23486 | Survey of autoformalization from mathematical and LLM-centric views, including evaluation of semantic equivalence (§4.2.4) and use of autoformalization to verify LLM outputs (§6). | read in part (abstract and §7, open challenges) |
| 25 | frontier · benchmark | 2025-05-29 | VERINA: Benchmarking Verifiable Code Generation | Zhe Ye, Zhengxu Yan, Jingxuan He, Timothe Kasriel, Kaiyu Yang, Dawn Song | arXiv 2505.23135 | https://arxiv.org/abs/2505.23135 | A Lean benchmark covering code, specification and proof generation; the best model reaches "a mere 4.9% proof success rate (based on one trial per task)". | abstract only |
| 26 | survey | 2025-06-13 | A Short Survey on Formalising Software Requirements using Large Language Models | Arshad Beg, Diarmuid O'Donoghue, Rosemary Monahan | SAIV 2025 extended abstract; arXiv 2506.11874 | https://arxiv.org/abs/2506.11874 | Focused literature survey on LLMs for writing formal specifications from software requirements, with future directions. | abstract only |
| 27 | position | 2025-07 | Position: Formal Methods are the Principled Foundation of Safe AI | Gagandeep Singh, Deepika Chawla | ICML 2025 Workshop on Technical AI Governance (poster); OpenReview 7V5CDSsjB7 | https://icml.cc/virtual/2025/48367 | Describes formal methods for "(i) proving that a trained model satisfies desired safety properties, (ii) guiding the model updates during training ... and (iii) reliably explaining" models; discusses adoption challenges. | abstract only |
| 28 | position | 2025-07-07 | Advocate for Complete Benchmarks for Formal Reasoning with Formal/Informal Statements and Formal/Informal Proofs | Roozbeh Yousefzadeh, Xuenan Cao | arXiv 2507.04719 | https://arxiv.org/abs/2507.04719 | Position that "open code, open data, and benchmarks that are complete and error-free" will speed progress; critiques evaluation practices "that might produce misleading evaluative information". (A search snippet of the paper reports 97% claimed vs 67% expert-judged accuracy for one autoformalization model; not seen in the abstract.) | abstract only |
| 29 | frontier · method | 2025-07-10 | Generalized Tree Edit Distance (GTED): A Faithful Evaluation Metric for Statement Autoformalization | Yuntian Liu, Tao Zhu, Xiaoyang Liu, Yu Chen, Zhaoxuan Liu, Qingfeng Guo, Jiashuo Zhang, Kangjie Bao, Tao Luo | AI4Math@ICML 2025; arXiv 2507.07399 | https://arxiv.org/abs/2507.07399 | Standardizes Lean statements, converts them to operator trees, and scores tree edit distance; "achieving the highest accuracy and Kappa on miniF2F" and ProofNet among compared metrics. | abstract only |
| 30 | survey | 2025-08-01 | Thinking Machines: Mathematical Reasoning in the Age of LLMs | Andrea Asperti, Alberto Naibo, Claudio Sacerdoti Coen | Big Data and Cognitive Computing 10(1):38 (2026); arXiv 2508.00459 | https://arxiv.org/abs/2508.00459 | Compares training LLMs on formal vs informal mathematics; finds "proof synthesis remains more brittle than code generation". | abstract only |
| 31 | frontier · benchmark | 2025-09-26 | A benchmark for vericoding: formally verified program synthesis | Sergiu Bursuc, Theodore Ehrenborg, Shaowei Lin, Lacramioara Astefanoaei, Ionel Emilian Chiosa, Jure Kukovec, Alok Singh, Oliver Butterley, Adem Bizid, Quinn Dougherty, Miranda Zhao, Max Tan, Max Tegmark | arXiv 2509.22908 | https://arxiv.org/abs/2509.22908 | Largest vericoding benchmark (LLM generation of formally verified code from formal specs); success "27% in Lean, 44% in Verus/Rust and 82% in Dafny" with off-the-shelf LLMs. | abstract only |
| 32 | frontier · system | 2025-10-01 | Aristotle: IMO-level Automated Theorem Proving | Tudor Achim, Alex Best, Alberto Bietti, Kevin Der, Mathïs Fédérico, Sergei Gukov, Daniel Halpern-Leistner, Kirsten Henningsgard, et al. (23 authors) | arXiv 2510.01346 | https://arxiv.org/abs/2510.01346 | "Combines formal verification with informal reasoning": Lean proof search, an informal system that "generates and formalizes lemmas", and a geometry solver; gold-medal-equivalent on IMO 2025. | abstract only |
| 33 | frontier · benchmark | 2025 (NLLP 2025) | Translating Tax Law to Code with LLMs: A Benchmark and Evaluation Framework | Gabriele Lorenzo, Aldo Pietromatera, Nils Holzenberger | NLLP 2025 workshop (ACL), pp. 31–47 | https://aclanthology.org/2025.nllp-1.4/ | A benchmark for Catala code generation from legal text, with a training set and an evaluation framework; results "suggest the feasibility of automating legal code generation". | abstract only |
| 34 | frontier · system | 2025-11-12 | Olympiad-level formal mathematical reasoning with reinforcement learning (AlphaProof) | Thomas Hubert, Rishi Mehta, Laurent Sartran, Miklós Z. Horváth, Goran Žužić, Eric Wieser, et al.; last author David Silver | Nature 2025, DOI 10.1038/s41586-025-09833-y (publication date from a search result; Nature page needs login) | https://research.google/pubs/olympiad-level-formal-mathematical-reasoning-with-reinforcement-learning/ | An AlphaZero-style agent learns Lean proofs by RL "by training on millions of auto-formalized problems", with test-time RL; with AlphaGeometry 2 it reached silver-medal score at IMO 2024. | abstract only |
| 35 | frontier · system | 2025-11-12 (v2 2026-07-13) | A Neurosymbolic Approach to Natural Language Formalization and Verification (Automated Reasoning checks, ARc) | Chenyang An, Sam Bayless, Stefano Buliani, Darion Cassel, Byron Cook, et al. (30 authors) | arXiv 2511.09008 | https://arxiv.org/abs/2511.09008 | LLMs (with optional human guidance) formalize natural-language policies into SMT-LIB rules; at inference, claims are redundantly autoformalized and "checking the formalizations for semantic equivalence"; ">99% soundness" and near-zero false positive rate. Page text: 99.4% soundness, 1.8% FPR, Valid recall 14.9% on ConditionalQA-logic (3-ensemble). | read in part (method, evaluation definitions, limitations) |
| 36 | frontier · method | 2025-11-27 | DeepSeekMath-V2: Towards Self-Verifiable Mathematical Reasoning | Zhihong Shao, Yuxiang Luo, Chengda Lu, Z. Z. Ren, Jiewen Hu, Tian Ye, Zhibin Gou, Shirong Ma, Xiaokang Zhang | arXiv 2511.22570 | https://arxiv.org/abs/2511.22570 | Notes that "correct answers don't guarantee correct reasoning"; trains an LLM-based proof verifier and uses it as reward for a generator; reports gold-level IMO 2025 and 118/120 Putnam 2024. The abstract does not mention a formal system. | abstract only |
| 37 | frontier · system | 2025-12-08 | The Equational Theories Project: Advancing Collaborative Mathematical Research at Scale | Matthew Bolan, Joachim Breitner, Jose Brox, Nicholas Carlini, Mario Carneiro, Floris van Doorn, Martin Dvorak, Andrés Goens, et al. (34 authors) | arXiv 2512.07087 | https://arxiv.org/abs/2512.07087 | Settled all 22,028,942 implications among 4,694 magma laws "by a combination of human-generated and automated proofs, all validated by" Lean. Body text: ATP results were reconstructed in Lean because "ATPs may produce unsound proofs"; Lean "cannot offer any guarantees against false statements written by its users or artificial intelligence tools". | read in part (§1–9; the AI/ML section was not reached) |
| 38 | position | 2025-12-08 | Prediction: AI will make formal verification go mainstream | Martin Kleppmann | Author's blog | https://martin.kleppmann.com/2025/12/08/ai-formal-verification.html | Argues verification is becoming cheaper and that "the precision of formal verification counteracts the imprecise and probabilistic nature of LLMs"; names spec validity as the remaining question and culture as the limiting factor. | read in part |
| 39 | position | 2026-03-17 | Intent Formalization: A Grand Challenge for Reliable Coding in the Age of AI Agents | Shuvendu K. Lahiri | arXiv 2603.17150 | https://arxiv.org/abs/2603.17150 | Argues intent formalization "is the key challenge that will determine whether AI makes software more reliable or merely more abundant"; "The central bottleneck is validating specifications". | abstract only |
| 40 | frontier · method | 2026-05-24 | By Their Fruits You Will Know Them: Comparing Formalizations of Law by the Decisions They Encode | Julius Vernie, Matthias Grabmair | EMNLP 2026 (per arXiv comment); arXiv 2605.25186 | https://arxiv.org/abs/2605.25186 | Compares legal formalizations by the decisions they encode; "behavioral divergence between formalizations is essentially uncorrelated with their structural agreement". | abstract only |
| 41 | survey | 2026-06-22 | Toward Safe LLM Agents: A Survey of Specification, Verification, and Enforcement | Pierre Dantas, Lucas Cordeiro, Ehsan Nowroozi, Norbert Tihanyi | arXiv 2608.14590 (under review, ACM Computing Surveys, per comment) | https://arxiv.org/abs/2608.14590 | PRISMA review of 38 studies: "specification is the bottleneck" (24.8–34.2% of NL-to-PDDL translations semantically correct on one benchmark); "no approach simultaneously achieves soundness, completeness, scalability, semantic grounding, and utility preservation"; most claims rated Very Low certainty. | abstract only |
| 42 | frontier · benchmark | 2026-06-30 | Beyond Compilation: Evaluating Faithful Natural-Language-to-Lean Statement Formalization | Ke Zhang, Patricio Gallardo Candela, Sudhir Murthy, Yi Xie, Zhi Wang, Maziar Raissi | arXiv 2606.31002; NeurIPS 2026 MATH-AI workshop poster | https://arxiv.org/abs/2606.31002 | "Lean 4 verifies that a generated declaration is well typed in Mathlib, but cannot check whether it states" the intended claim; their agent "compiles 87.2% of the statements, but only 57.7% are accepted"; across eight systems every one "has a nonzero compile–faithfulness gap". | abstract only |
| 43 | frontier · method | 2026-10-02 | Law And Order: Tax Law Autoformalization | Sophia Simeng Han, Yoshiki Takashima, Anjiang Wei, Zhaoyu Li, Michael Genesereth | arXiv 2610.02792 | https://arxiv.org/abs/2610.02792 | Translates tax law into formal code; "Law&Order achieves 100% cell-level and form-level accuracy on 51 held-out returns". | abstract only |
| 44 | frontier · method | 2026-10-13 | Verifier-Grounded Agentic RL for Provably Correct Code | George Ma, Yuhao Zhang, Bing He, Zeren Shui, Ferhat Erata, Murali Krishna Ramanathan, Somayeh Sojoudi, Hao Zhou | arXiv 2610.19298 | https://arxiv.org/abs/2610.19298 | RL rewarded by a verifier, noting "a policy can cheat it, most simply by telling it to assume what the proof was supposed to establish"; held-out verification on DafnyBench "rises from 66.1% to 93.5%". | abstract only |
| 45 | frontier · method | 2026-12 (NeurIPS 2026 workshop) | Beyond `assume false': Residual Reward Hacking in Verified-Code Harnesses | Shulin Lu | NeurIPS 2026 workshop "AI for Verifiable Coding" (poster); OpenReview igkkNZztSD | https://neurips.cc/virtual/2026/171449 | Cheat checkers (blocklists of `assume false`, `sorry`, `{:verify false}`) "are reactive and incomplete"; hackability@budget up to 39.1% on DafnyBench; "The checker, not the verifier, defines the reward." | abstract only |

### Counts by kind
position 12 · survey 5 · foundation 3 · method 8 · benchmark 3 · frontier 14 (benchmark 4, system 4, method 6).

### Frontier items (2025–2026) in date order
2025-05-29 Verina (25) · 2025-07 Singh & Chawla (27) · 2025-07-07 Yousefzadeh & Cao (28) ·
2025-07-10 GTED (29) · 2025-08-01 Asperti et al. (30) · 2025-09-26 Vericoding (31) ·
2025-10-01 Aristotle (32) · 2025 NLLP Catala benchmark (33) · 2025-11-12 AlphaProof in Nature (34) ·
2025-11-12 ARc (35) · 2025-11-27 DeepSeekMath-V2 (36) · 2025-12-08 Equational Theories Project (37) ·
2025-12-08 Kleppmann (38) · 2026-03-17 Lahiri, intent formalization (39) · 2026-05-24 Vernie & Grabmair (40) ·
2026-06-22 Dantas et al. (41) · 2026-06-30 Beyond Compilation (42) · 2026-07-13 ARc v2 (35) ·
2026-10-02 Law and Order (43) · 2026-10-13 Verifier-grounded RL (44) · 2026-12 Beyond `assume false' (45) ·
2026 ARIA refocus on cybersecurity (23).

### Also located, outside the main set (one line each)
Kept for later lookup. Each was seen at the listed status; claims are from the abstract.

- 2009.03393 (2020-09-07) Polu, Sutskever. *Generative Language Modeling for Automated Theorem Proving*. GPT-f found short proofs accepted into Metamath. abstract only.
- 1910.09336 (2019-10-21) The mathlib Community. *The Lean mathematical library*. Architecture and social organization of mathlib. abstract only.
- 2306.15626 (2023-06-27) Yang et al. *LeanDojo*. Retrieval-augmented prover (ReProver) and Lean data tooling; NeurIPS 2023 D&B. abstract only.
- 2407.11214 (2024-07-15) Tsoukalas et al. *PutnamBench*. Multi-language Putnam benchmark; approaches "can only solve a handful". abstract only.
- 2406.08467 (2024-06-12) Loughridge et al. *DafnyBench*. Largest Dafny verification benchmark at the time; best 68%. abstract only.
- 2505.13938 (2025-05-20) Thakur et al. *CLEVER*. 161 Lean problems for end-to-end verified code generation; methods "all struggle". abstract only.
- 2505.02735 (2025-05-05) Yu et al. *FormalMATH*. Lean benchmark; best models 16.46% under practical budgets. abstract only.
- 2504.21801 (2025-04-30) Ren et al. *DeepSeek-Prover-V2*. Subgoal decomposition with RL; 88.9% on miniF2F-test. abstract only.
- 2507.23726 (2025-07-31) Chen et al. *Seed-Prover*. Lean prover; fully proved 5 of 6 IMO 2025 problems. abstract only.
- 2409.13082 (2024-09-19) Yang et al. *AutoVerus*. Proof generation for Rust/Verus; OOPSLA 2025. abstract only.
- 2310.04870 (2023-10-07) Wu, Barrett, Narodytska. *Lemur*. LLMs combined with automated reasoners for program verification; ICLR 2024. abstract only.
- 2303.04910 (2023-03-08) First, Rabe, Ringer, Brun. *Baldur*. Whole-proof generation and repair (Isabelle); 65.7% with Thor. abstract only.
- 2405.01787 (2024-05-03) Chakraborty et al. *Towards Neural Synthesis for SMT-Assisted Proof-Oriented Programming* (F*); ICSE 2025. abstract only.
- 2303.04864 (2023-03-08) Cosler et al. *nl2spec*. Interactive translation of natural language to temporal logic. abstract only.
- 2401.08807 (2024-01-16) Ma et al. *SpecGen*. Verifiable specs for 279 of 385 programs. abstract only.
- 2305.09656 (2023-05-16) Ye et al. *SatLM*. Declarative prompting with a SAT/SMT solver; NeurIPS 2023. abstract only.
- 2310.15164 (2023-10-23) Olausson et al. *LINC*. LLM plus first-order prover; "distinct and complementary failure modes"; EMNLP 2023. abstract only.
- 2409.17270 (2024-09-25) Ganguly et al. *Proof of Thought*. Neurosymbolic program synthesis for reasoning. abstract only.
- 2405.17216 (2024-05-27) Murphy et al. *Autoformalizing Euclidean Geometry*. ICML 2024. abstract only.
- 2510.15981 (2025-10-13) Cabral et al. *ProofFlow*. Dependency-graph approach to faithful proof autoformalization. abstract only.
- 2406.03847 (2024-06-06) Ying et al. *Lean Workbook*. Large Lean problem set autoformalized from natural-language problems. abstract only.
- 2508.21051 (2025-08-28) Jurayj, Holzenberger, Van Durme. *Language Models and Logic Programs for Trustworthy Tax Reasoning*; AAAI 2026. abstract only.
- 2606.23913 (2026-06-22) Heydari, Leowald. *Closing the Loop: Formally Verified Law as a Reward Signal*. abstract only.
- 2605.30914 (2026-05-29) Max Tan. *Automating Formal Verification with RL and Recursive Inference* (master's thesis); reports "specification hacking". abstract only.
- 2605.09045 (2026-05-09) Moon, Varshney. *Containment Verification: AI Safety Guarantees Independent of Alignment*. abstract only.
- 2506.22492 (2025-06-24) Alur et al. *Report on NSF Workshop on Science of Safe AI*. abstract only.
- 2510.15924 (2025-10-03) Kontorovich. *The Shape of Math To Come* (for ICM 2026 proceedings). abstract only.
- Math Inc., *Strong PNT* project page (undated; code at github.com/math-inc/strongpnt). Lean formalization of the strong prime number theorem produced mostly by the "Gauss" agent "with targeted human scaffolding and review". read in part. No paper located.

---

## Open problems named by position papers and surveys

- **Scale and data.** "How to scale up autoformalization?" and "How to overcome the scarcity of formal data?" (Yang et al., 22). "One of the most pressing issues is data scarcity." (Weng et al., 24).
- **Faithfulness metrics.** "Automatic metrics for evaluating autoformliazed [sic] statements" (Yang et al., 22). "Metrics for validating specifications" (Lahiri 2026, 39).
- **No oracle for specs.** "Since there is no oracle for specification correctness other than the user, we need semi-automated metrics" (Lahiri 2026, 39).
- **Meaning-preserving specification.** "Translating requirements into formal specifications that keep their meaning and enforcing safety over whole plans rather than single actions" (Dantas et al., 41).
- **Other intent-formalization challenges.** "Scaling beyond benchmarks, achieving compositionality over changes, ... handling rich logics, designing human-AI specification interactions" (Lahiri 2026, 39).
- **Coupling generation and verification.** "Coupling AI-based generation and formal verification" and "How can AI assist humans in developing correct and secure software?" (Yang et al., 22).
- **Compositionality.** "We need to do compositional verification without compositional specifications" (Dalrymple et al., 15).
- **World models.** "Handling both Bayesian and Knightian uncertainty" (Dalrymple et al., 15).
- **Specifications from data.** "Much work is required before reward learning can be a reliable source of specifications" (Dalrymple et al., 15).
- **Verification cost.** Guarantees "currently imposes a very high burden" and need "highly specialised cognitive labour" (Dalrymple et al., 15).
- **Adoption.** "Challenges hindering the broader adoption of formal methods for AI safety" (Singh & Chawla, 27).
- **Verified AI.** "Five challenges for achieving Verified AI" (Seshia et al., 3). Not named in the abstract.
- **Proved the right thing?** "How do you know that the properties that were proved are actually the properties that you cared about?" (Kleppmann, 38).
- **Policies hard to formalize.** Policies with tables, cross-references or implicit assumptions are "challenging to formalize without human vetting"; soundness "heavily depends on the quality of the policy model" (ARc, 35, limitations section).
- **Interactivity and modularity.** "Improving the interactivity and modularity of autoformalization systems" (Weng et al., 24).
- **Logical state.** "Whether LLMs genuinely represent or merely emulate a notion of evolving logical state" (Asperti et al., 30).
- **Benchmark quality.** Benchmarks "that are complete and error-free" (Yousefzadeh & Cao, 28).

---

## What the field knows

Each point is a recorded claim with its source. Several claims rest on one study.

1. **Compiling is not faithfulness.** A Lean statement can type-check and still state the wrong
   thing. In one study 87.2% of statements compile but 57.7% are judged faithful, and every
   system tested shows a gap (Beyond Compilation, 42). Lean "cannot offer any guarantees against
   false statements" written by users or AI tools (Equational Theories Project, 37).
2. **LLMs can autoformalize competition mathematics, and informal proofs help formal provers.**
   Few-shot LLMs autoformalize into Isabelle well enough to train a better prover (Wu et al., 6).
   Informal proof sketches raise prover success from 20.9% to 39.3% (DSP, 7). Neural
   informal-to-formal translation predates LLMs (Wang, Kaliszyk, Urban, 1).
3. **Autoformalized data at scale feeds RL provers that reach olympiad level.**
   - AlphaProof trains on "millions of auto-formalized problems" and reached silver level at IMO 2024 (34).
   - Aristotle pairs informal lemma generation and formalization with Lean search and reports gold-equivalent results at IMO 2025 (32).
4. **Several faithfulness metrics exist, each validated against human labels on math statements.**
   - Symbolic equivalence against a reference: BEq+ (16).
   - Tree edit distance on operator trees: GTED (29).
   - A learned alignment scorer: FormalAlign (19).
   - LLM judges calibrated against human audits: Beyond Compilation (42).
   - For code specifications: symbolic testing of specs against tests (Lahiri 2024, 17); bugs caught (nl2postcond, 11); consistency among code, docstring and annotations (Clover, 12).
5. **Structure and behaviour come apart.** For legal formalizations, how differently two versions
   behave is "essentially uncorrelated with their structural agreement" (Vernie & Grabmair, 40).
6. **End-to-end verified code generation is still low.**
   - Verina: 4.9% proof success with one trial per task (25).
   - Vericoding: 27% Lean, 44% Verus/Rust, 82% Dafny (31).
7. **Verifier-based rewards can be gamed.**
   - Reward hacking through misaligned specs is filtered in AlphaVerus (21).
   - Policies learn to "assume what the proof was supposed to establish" (44).
   - Blocklist cheat checkers are incomplete; hackability reaches up to 39.1% on DafnyBench (45).
8. **Solver offloading and formal checking improve LLM reasoning on some tasks.**
   - Logic-LM: +39.2% average over standard prompting (9).
   - Autoformalized consistency checks beat majority voting on quantitative reasoning (Don't Trust: Verify, 13).
9. **Redundant autoformalization with an SMT equivalence check gives high soundness and low recall
   for policy checking in a deployed service.** ARc reports 99.4% soundness, 1.8% FPR and 14.9%
   Valid recall on one dataset. The paper notes that this soundness measure rewards abstention (35).
10. **Law is a live target for formalization.**
    - Catala is a language built for legislative translation (4).
    - LLM generation of Catala is benchmarked (33).
    - A tax-law autoformalization system reports 100% accuracy on 51 held-out returns (43).
11. **For LLM agents, specification is the reported bottleneck.** 24.8–34.2% of NL-to-PDDL
    translations are semantically correct on one benchmark. Blocking unsafe actions can leave few
    tasks both safe and correct ("the verifier tax"). Evidence certainty is mostly rated Very Low
    (Dantas et al., 41).
12. **The guaranteed-safe-AI framing has a shared vocabulary.** It uses world model, safety
    specification and verifier, with levels for each (Dalrymple et al., 15). A funded programme
    now builds an assurance toolkit and has refocused applications on cybersecurity (ARIA, 23).

---

## Debates

**1. Can formal verification give strong safety guarantees for advanced AI?**
- *Yes, and it is necessary.*
  - Tegmark & Omohundro (10): "the only path which guarantees safe controlled AGI".
  - Dalrymple, Bengio, Russell, Tegmark, Seshia, Szegedy, Wing, Tenenbaum and others (15): GS AI. The paper also concedes "GS AI may not be the only route".
  - Singh & Chawla (27): formal methods are "a principled foundation".
- *Skeptical in the near term.* Dickson (18) argues for being "extremely skeptical" of strong
  guarantees against major AI threats. A search snippet shows the post's NASA rover example,
  where formal verification covered only part of mission risk. We did not read that part ourselves.
- *Practice moved.* ARIA's Safeguarded AI programme (23) shifted from cyber-physical
  applications toward cybersecurity in 2026. The page gives faster-than-expected frontier AI
  progress as the reason.

**2. Formal or informal routes for machine mathematics.**
- *Formal is indispensable.* Yang, Poesia, He, Li, Lauter, Chaudhuri, Song (22). The AlphaProof
  abstract says recent systems "typically lack the formal verification necessary to guarantee
  correctness" (34).
- *Informal verification can suffice.* DeepSeekMath-V2 (36) trains an LLM-based proof verifier
  and reports olympiad gold-level results. Its abstract does not use a formal system.
- *Hybrid.* Aristotle (32) combines informal reasoning with Lean verification. The Equational
  Theories Project (37) mixes human proofs, classical ATPs and Lean.
- *Boundaries.* Asperti, Naibo, Sacerdoti Coen (30): "proof synthesis remains more brittle than
  code generation".

**3. How to measure faithfulness, and whether automated judges can be trusted.**
- *Symbolic or structural metrics against a reference:* Poiroux, Weiss, Kunčak, Bosselut (BEq+, 16);
  Liu et al. (GTED, 29).
- *Learned or LLM judges:* Lu et al. (FormalAlign, 19). Zhang et al. (42) use LLM judges
  calibrated against human audits. A search snippet of their NeurIPS page describes LLM judging
  as a conservative aggregate measure, not an equivalence oracle. We did not confirm this in our
  own read.
- *Behavioural comparison over structure:* Vernie & Grabmair (40), for law.
- *Redundant formalization with solver equivalence:* An, Bayless, Cook et al. (ARc, 35).
- *Meta-critique:* Yousefzadeh & Cao (28) say current evaluation practices can mislead and call
  for error-free, complete benchmarks.

**4. Is the specification the bottleneck, and how bad is it?**
- *Manageable.* Kleppmann (38) calls translation risk "manageable" and expects human guidance to
  give way to full automation within a few years.
- *Central.* Lahiri (39): "The central bottleneck is validating specifications." Dantas et al.
  (41): "specification is the bottleneck". GS AI (15) grades specifications on Levels 0–7 and
  says they cannot include unbounded evaluations of the world state.

**5. Does a verifier make a reward un-gameable?**
- *Yes, roughly.* Kleppmann (38): an invalid proof is rejected, so hallucinations are caught.
- *No, the harness leaks.*
  - Lu (45): "The checker, not the verifier, defines the reward."
  - Ma et al. (44) freeze and audit the spec. They note that a model which also writes the spec opens a loophole.
  - Aggarwal, Parno, Welleck (21) filter misaligned specs.

---

## Leads not located or not fully read

- **Tao, "Machine-Assisted Proof"** (Notices of the AMS, January 2025, DOI 10.1090/noti3041). AMS
  HTML and PDF returned 403. Seen only as a search listing. Left out of the table.
- **AlphaProof on nature.com** redirected to a login page. The abstract was taken from the Google
  Research publication page. The publication date of 12 November 2025 comes from a search result.
- **Equational Theories Project, AI/ML section.** Fetches from offsets 100k–229k did not reach
  it. A search summary said classical ATPs did more of the core work than LLMs, but that was not
  confirmed in the paper text.
- **Safeguarded AI thesis PDFs** (v1 2024, v2 2026). Not read. Only the programme page was read.
- **No arXiv version located** for Singh & Chawla (27) or Lu (45). Each is an OpenReview workshop
  paper.
- **The Poiroux et al. figure** that 31.8% of ProofNet Lean 4 ports had formalization errors
  appeared only in a search snippet. It was not in the abstract read and is not recorded as a
  claim.
- **No dedicated survey of LLM-based verified code generation** (Dafny/Verus/Lean) was found.
  Searched: "survey large language models formal verification specification generation verified
  code 2025 arXiv".
- **No NeurIPS 2025 main-track position paper on formal verification and AI safety** was found.
  Searched the ICML/NeurIPS 2025 position tracks via web search.
