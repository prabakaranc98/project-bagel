# Field map 04: reasoning, evaluation, and trust and safety for LLM agents

Scouted 2026-12-10. This map covers the field as it stands and is not framed around any product.

**Method.** We used the built-in web search and web fetch only, with no Firecrawl. We started from arXiv
abstract pages and primary pages. Every item in the main table had its abstract page or landing page
fetched. The fetch tool returns a model-written summary of the page, so each quote below is a short
excerpt as the tool returned it. Check each quote against the page before it goes on a slide or into a
paper. We record a venue only when the arXiv page or publisher page shows it. Venues we remember but did
not see are left out.

**Read status** follows our scale: read, read in part, abstract only, listing only, from memory. Nothing
here was read in full.

**Kinds** are foundation, position, survey, method, system, benchmark and frontier. "Frontier" marks a
2025–2026 item that is not itself a position paper or survey. Every 2025–2026 item, whatever its kind,
is also listed by date in section 4.

---

## 1. Sources (40)

### A. Reasoning in LLMs and agents

| # | Kind | Date (v1) | Authors | Title | Venue / id | Link | Claim (from abstract) | Read status |
|---|---|---|---|---|---|---|---|---|
| 1 | foundation | 2022-01-28 | Wei, Wang, Schuurmans, Bosma, Ichter, Xia, Chi, Le, Zhou | Chain-of-Thought Prompting Elicits Reasoning in Large Language Models | arXiv 2201.11903 (no venue on page) | https://arxiv.org/abs/2201.11903 | Few-shot exemplars that include intermediate reasoning steps improve multi-step problem solving. The ability appears in sufficiently large models. | abstract only |
| 2 | foundation (cognition) | 2023-01-16 | Mahowald, Ivanova, Blank, Kanwisher, Tenenbaum, Fedorenko | Dissociating language and thought in large language models | Trends in Cognitive Sciences, 2024; arXiv 2301.06627 | https://arxiv.org/abs/2301.06627 | LLMs are good at formal linguistic competence, but "their performance on functional competence tasks remains spotty". Human-like language use may need mechanisms beyond those that give formal fluency. | abstract only |
| 3 | position | 2024-02-02 | Kambhampati, Valmeekam, Guan, Verma, Stechly, Bhambri, Saldyt, Murthy | LLMs Can't Plan, But Can Help Planning in LLM-Modulo Frameworks | ICML 2024 (PMLR 235); arXiv 2402.01817 | https://arxiv.org/abs/2402.01817 | "auto-regressive LLMs cannot, by themselves, do planning or self-verification". They are better used as knowledge sources inside loops with external model-based verifiers. | abstract only |
| 4 | position | 2025-04-14 | Kambhampati, Valmeekam, Bhambri, Palod, Saldyt, Stechly, Samineni, Kalwar, Biswas | Position: Stop Anthropomorphizing Intermediate Tokens as Reasoning/Thinking Traces! | ICML 2026 (per arXiv comment); arXiv 2504.09762 | https://arxiv.org/abs/2504.09762 | Calling intermediate tokens "thinking" misrepresents the models, undermines their effective use and encourages weak research: "this anthropomorphization isn't a harmless metaphor". | abstract only |
| 5 | position | 2025-07-15 | Korbak, Balesni, Barnes, Bengio, et al. (41 authors) | Chain of Thought Monitorability: A New and Fragile Opportunity for AI Safety | arXiv 2507.11473 | https://arxiv.org/abs/2507.11473 | Models that reason in natural language let us monitor "their chains of thought (CoT) for the intent to misbehave". The method is imperfect and fragile. The authors call for research and ask developers to weigh how their choices affect monitorability. | abstract only |
| 6 | survey | 2025-03-31 | Zhang, Lyu, Sun, et al. (13 authors) | A Survey on Test-Time Scaling in Large Language Models: What, How, Where, and How Well? | arXiv 2503.24235 | https://arxiv.org/abs/2503.24235 | Organizes test-time scaling work along four dimensions: what to scale, how, where, and how well. | abstract only |
| 7 | method | 2024-08-06 | Snell, Lee, Xu, Kumar | Scaling LLM Test-Time Compute Optimally can be More Effective than Scaling Model Parameters | arXiv 2408.03314 | https://arxiv.org/abs/2408.03314 | Allocating test-time compute per prompt by difficulty is more efficient than best-of-N. On some problems a smaller model with extra compute beats a model 14 times larger. | abstract only |
| 8 | method | 2025-01-22 | DeepSeek-AI (Guo, Yang, Zhang, et al.; about 200 authors) | DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning | Nature 645, 633–638 (2025); arXiv 2501.12948 | https://arxiv.org/abs/2501.12948 | "the reasoning abilities of LLMs can be incentivized through pure reinforcement learning (RL)", without human-written reasoning demonstrations. | abstract only |
| 9 | benchmark | 2024-10-07 | Mirzadeh, Alizadeh, Shahrokhi, Tuzel, Bengio, Farajtabar | GSM-Symbolic: Understanding the Limitations of Mathematical Reasoning in Large Language Models | ICLR camera-ready (per arXiv comment); arXiv 2410.05229 | https://arxiv.org/abs/2410.05229 | "LLMs exhibit noticeable variance when responding to different instantiations of the same question". Accuracy drops when only the numbers change or irrelevant clauses are added. The authors attribute this to models replicating learned reasoning patterns. | abstract only |
| 10 | frontier | 2025-06-07 | Shojaee, Mirzadeh, Alizadeh, Horton, Bengio, Farajtabar | The Illusion of Thinking: Understanding the Strengths and Limitations of Reasoning Models via the Lens of Problem Complexity | NeurIPS 2025; arXiv 2506.06941 | https://arxiv.org/abs/2506.06941 | In puzzles of controllable complexity, "LRMs face a complete accuracy collapse beyond certain complexities." | abstract only |
| 11 | frontier | 2025-06-10 | A. Lawsen | Comment on The Illusion of Thinking: Understanding the Strengths and Limitations of Reasoning Models via the Lens of Problem Complexity | arXiv 2506.09250 (comment on 2506.06941; per the arXiv comment, a later version removes an AI system that had been listed as co-author) | https://arxiv.org/abs/2506.09250 | Attributes the reported collapse to "experimental design limitations rather than fundamental reasoning failures". | abstract only |
| 12 | frontier | 2025-04-18 | Yue, Chen, Lu, Zhao, Wang, Yue, Song, Huang | Does Reinforcement Learning Really Incentivize Reasoning Capacity in LLMs Beyond the Base Model? | NeurIPS 2025 (oral); arXiv 2504.13837 | https://arxiv.org/abs/2504.13837 | RL with verifiable rewards raises single-attempt accuracy, but base models solve more problems given many attempts: "the current training setup does not elicit fundamentally new reasoning patterns". | abstract only |

### B. Evaluation methodology for agents

| # | Kind | Date (v1) | Authors | Title | Venue / id | Link | Claim (from abstract) | Read status |
|---|---|---|---|---|---|---|---|---|
| 13 | foundation | 2023-05-31 | Lightman, Kosaraju, Burda, Edwards, Baker, Lee, Leike, Schulman, Sutskever, Cobbe | Let's Verify Step by Step | arXiv 2305.20050 (no venue on page) | https://arxiv.org/abs/2305.20050 | "process supervision significantly outperforms outcome supervision". The process-supervised model solves 78% of a representative subset of the MATH test set. | abstract only |
| 14 | foundation | 2023-06-09 | Zheng, Chiang, Sheng, et al. (13 authors) | Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena | NeurIPS 2023 Datasets and Benchmarks; arXiv 2306.05685 | https://arxiv.org/abs/2306.05685 | Strong LLM judges agree with controlled and crowdsourced human preferences over 80% of the time. The paper examines "position, verbosity, and self-enhancement biases, as well as limited reasoning ability." | abstract only |
| 15 | position | 2023-10-27 | Sainz, Campos, García-Ferrero, Etxaniz, Lopez de Lacalle, Agirre | NLP Evaluation in trouble: On the Need to Measure LLM Data Contamination for each Benchmark | EMNLP 2024 Findings; arXiv 2310.18018 | https://arxiv.org/abs/2310.18018 | Training on benchmark test data inflates scores: "The extent of the problem is unknown, as it is not straightforward to measure." | abstract only |
| 16 | position | 2024-05-23 | Biderman, Schoelkopf, Sutawika, et al. (30 authors) | Lessons from the Trenches on Reproducible Evaluation of Language Models | arXiv 2405.14782 | https://arxiv.org/abs/2405.14782 | Drawing on three years of building lm-eval, the authors document evaluation pitfalls and give recommendations: "Reliable evaluation of language models (LMs) remains an open challenge." | abstract only |
| 17 | position | 2024-07-01 | Kapoor, Stroebl, Siegel, Nadgir, Narayanan | AI Agents That Matter | arXiv 2407.01502 | https://arxiv.org/abs/2407.01502 | Accuracy-only agent benchmarking yields needlessly costly agents and misleading conclusions. Weak holdouts invite overfitting. The authors argue for optimizing cost and accuracy together and for standardized, reproducible evaluation. | abstract only |
| 18 | position | 2025-07-03 | Zhu, Jin, Pruksachatkun, et al. (25 authors) | Establishing Best Practices for Building Rigorous Agentic Benchmarks | arXiv 2507.02825 | https://arxiv.org/abs/2507.02825 | Flaws in task setup or reward design can cause "under- or overestimation of agents' performance by up to 100% in relative terms". Applying the Agentic Benchmark Checklist (ABC) cut overestimation on CVE-Bench by 33%. | abstract only |
| 19 | survey | 2024-11-23 | Gu, Jiang, Shi, et al. (16 authors) | A Survey on LLM-as-a-Judge | arXiv 2411.15594 | https://arxiv.org/abs/2411.15594 | Reviews ways to improve judge consistency and reduce bias, around the question "How can reliable LLM-as-a-Judge systems be built?" | abstract only |
| 20 | survey | 2025-03-20 | Yehudai, Eden, Li, Uziel, Zhao, Bar-Haim, Cohan, Shmueli-Scheuer | Survey on Evaluation of LLM-based Agents | ACL Findings (per arXiv comment; v2 2026-04-23); arXiv 2503.16416 | https://arxiv.org/abs/2503.16416 | Surveys how agents are evaluated and names "critical gaps that future research must address, particularly in assessing cost-efficiency, safety, and robustness". | abstract only |
| 21 | survey | 2025-11-03 | Bean, Kearns, Romanou, et al. (42 authors) | Measuring what Matters: Construct Validity in Large Language Model Benchmarks | NeurIPS 2025 Datasets and Benchmarks; arXiv 2511.04703 | https://arxiv.org/abs/2511.04703 | A review of 445 LLM benchmarks finds weak construct validity and gives eight recommendations: "Reliably measuring abstract and complex phenomena such as 'safety' and 'robustness' requires strong construct validity". | abstract only |
| 22 | survey | 2025-10-09 | Zheng, Zhu, Ou, et al. (11 authors) | A Survey of Process Reward Models: From Outcome Signals to Process Supervisions for Large Language Models | arXiv 2510.08049 (v3 2026-04-29) | https://arxiv.org/abs/2510.08049 | Reviews step- and trajectory-level reward models: process data generation, model building, and use in test-time scaling and RL. Agents are among the application areas. | abstract only |
| 23 | method | 2024-11-01 | Miller | Adding Error Bars to Evals: A Statistical Approach to Language Model Evaluations | arXiv 2411.00640 | https://arxiv.org/abs/2411.00640 | "Fundamentally, evaluations are experiments". The paper applies statistics for analyzing and planning experiments to LM evaluations. | abstract only |
| 24 | benchmark | 2024-06-17 | Yao, Shinn, Razavi, Narasimhan | τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains | arXiv 2406.12045 | https://arxiv.org/abs/2406.12045 | Agents work with simulated users under domain rules. Function-calling agents succeed on under 50% of tasks and are "quite inconsistent (pass^8 <25% in retail)". Introduces the pass^k metric. | abstract only |
| 25 | system | 2025-10-13 | Kapoor, Stroebl, Kirgis, et al. (31 authors) | Holistic Agent Leaderboard: The Missing Infrastructure for AI Agent Evaluation | arXiv 2510.11977 | https://arxiv.org/abs/2510.11977 | A standardized evaluation harness and leaderboard meant to fix flaws in current agent evaluation and to move "from agents that ace benchmarks to agents that work reliably in the real world". | abstract only |
| 26 | frontier | 2026-06-18 | Patel, El Maghraoui, Lin, et al. (61 authors) | Beyond Static Leaderboards: Predictive Validity for the Evaluation of LLM Agents | arXiv 2606.19704 | https://arxiv.org/abs/2606.19704 | "aggregate-score leaderboards systematically underspecify deployed-agent evaluation". Proposes ranking agent configurations by how well in-sample rank predicts out-of-sample rank, with three falsifiable out-of-distribution criteria. | abstract only |

### C. Trust and safety for tool-using agents

| # | Kind | Date (v1) | Authors | Title | Venue / id | Link | Claim (from abstract) | Read status |
|---|---|---|---|---|---|---|---|---|
| 27 | foundation | 2023-02-23 | Greshake, Abdelnabi, Mishra, Endres, Holz, Fritz | Not what you've signed up for: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection | arXiv 2302.12173 (no venue on page) | https://arxiv.org/abs/2302.12173 | Attackers can plant instructions in data the model is likely to retrieve: "LLM-Integrated Applications blur the line between data and instructions." | abstract only |
| 28 | position | 2023-12-14 | Shavit, Agarwal, Brundage, et al. (OpenAI) | Practices for Governing Agentic AI Systems | OpenAI white paper | https://openai.com/index/practices-for-governing-agentic-ai-systems/ | Defines agentic AI systems as systems "that can pursue complex goals with limited direct supervision". Names the parties in an agent's life cycle and proposes baseline safety and accountability practices. | abstract only (announcement page; PDF not opened) |
| 29 | position (open problems) | 2024-04-15 | Anwar, Saparov, Rando, et al. (42 authors) | Foundational Challenges in Assuring Alignment and Safety of Large Language Models | arXiv 2404.09932 | https://arxiv.org/abs/2404.09932 | "This work identifies 18 foundational challenges in assuring the alignment and safety of large language models (LLMs)." The challenges span scientific understanding, development and deployment methods, and sociotechnical issues, with over 200 research questions. | abstract only |
| 30 | position | 2025-01-17 | Chan, Wei, Huang, Rajkumar, Perrier, Lazar, Hadfield, Anderljung | Infrastructure for AI Agents | TMLR (per arXiv comment); arXiv 2501.10114 | https://arxiv.org/abs/2501.10114 | Proposes agent infrastructure, "technical systems and shared protocols external to agents". It has three functions: attributing actions to agents and their users, shaping interactions, and detecting and remedying harmful actions. Open questions are listed for each. | abstract only |
| 31 | position | 2025-02-04 | Mitchell, Ghosh, Luccioni, Pistilli | Fully Autonomous AI Agents Should Not be Developed | arXiv 2502.02649 | https://arxiv.org/abs/2502.02649 | "risks to people increase with the autonomy of a system". Safety risks weigh most. | abstract only |
| 32 | position | 2025-06-10 | Beurer-Kellner, Buesser, Creţu, et al. (14 authors) | Design Patterns for Securing LLM Agents against Prompt Injections | arXiv 2506.08837 | https://arxiv.org/abs/2506.08837 | Proposes "principled design patterns for building AI agents with provable resistance to prompt injection" and weighs their trade-offs between utility and security. | abstract only |
| 33 | position | 2025-09-04 | Kalai, Nachum, Vempala, Zhang | Why Language Models Hallucinate | arXiv 2509.04664 | https://arxiv.org/abs/2509.04664 | Training and evaluation reward guessing over admitting uncertainty: "language models are optimized to be good test-takers". | abstract only |
| 34 | position | 2026-08-24 | Mitchell, Ghosh, Passi | AI Agents Push Humans Out of the Loop | NeurIPS 2026 Position Paper Track; arXiv 2608.23642 | https://arxiv.org/abs/2608.23642 | Current agent development and deployment do not support human oversight: "they contribute to its degradation". They also erode overseers' skills. The authors ask that overseers' needs be treated as seriously as capability. | abstract only |
| 35 | survey | 2024-06-04 | Deng, Guo, Han, Ma, Xiong, Wen, Xiang | AI Agents Under Threat: A Survey of Key Security Challenges and Future Pathways | ACM Computing Surveys 57(7):182 (2025); arXiv 2406.02630 | https://arxiv.org/abs/2406.02630 | Sorts agent security threats into four knowledge gaps: multi-step user inputs, internal executions, operating environments, and untrusted external entities. | abstract only |
| 36 | survey | 2024-07-25 | Wen, Yao, Feng, Xu, Tsvetkov, Howe, Wang | Know Your Limits: A Survey of Abstention in Large Language Models | TACL 2024 (per arXiv comment); arXiv 2407.18418 | https://arxiv.org/abs/2407.18418 | Frames abstention from three perspectives: the query, the model, and human values. Abstention is presented as a way to reduce hallucination and improve safety. | abstract only |
| 37 | method | 2025-03-24 | Debenedetti, Shumailov, Fan, Hayes, Carlini, Fabian, Kern, Shi, Terzis, Tramèr | Defeating Prompt Injections by Design | arXiv 2503.18813 | https://arxiv.org/abs/2503.18813 | CaMeL wraps the LLM so that "untrusted data retrieved by the LLM can never impact the program flow". It solves 77% of AgentDojo tasks with provable security, against 84% for an undefended system. | abstract only |
| 38 | method | 2025-04-16 | Shi, He, Wang, Li, Wu, Guo, Song | Progent: Securing AI Agents with Privilege Control | arXiv 2504.11703 (v3 2026-05-14) | https://arxiv.org/abs/2504.11703 | Tool-access policies are drafted by an LLM from the task and enforced deterministically. Policy updates are checked with an SMT solver. Progent "significantly reduces attack success rates while maintaining high utility". | abstract only |
| 39 | benchmark | 2024-06-19 | Debenedetti, Zhang, Balunović, Beurer-Kellner, Fischer, Tramèr | AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents | arXiv 2406.13352 | https://arxiv.org/abs/2406.13352 | 97 tasks and 629 security test cases. "state-of-the-art LLMs fail at many tasks (even in the absence of attacks)", and existing attacks break some security properties. | abstract only |
| 40 | frontier | 2025-10-10 | Nasr, Carlini, Sitawarin, et al. (14 authors) | The Attacker Moves Second: Stronger Adaptive Attacks Bypass Defenses Against LLM Jailbreaks and Prompt Injections | arXiv 2510.09023; USENIX Security 2026 (listing only) | https://arxiv.org/abs/2510.09023 | Adaptive attacks bypass 12 recent defenses, most of them with over 90% success, although most had reported near-zero rates: "we should evaluate defenses against adaptive attackers". | abstract only |

**Counts:** foundation 5 · position 14 · survey 7 · method 5 · system 1 · benchmark 3 · frontier 5 (40 in all).

---

## 2. Also checked, not counted in the 40

We opened each abstract page below (read status: abstract only). They are kept as leads.

- A1. Kambhampati (2024-03-07). *Can Large Language Models Reason and Plan?* Annals of the New York Academy of Sciences, 2024; arXiv 2403.04121. Argues there is no basis for assuming that LLMs, unlike humans, can correct their own errors through self-critique. https://arxiv.org/abs/2403.04121
- A2. Mitchell, Krakauer (2022-10-14). *The Debate Over Understanding in AI's Large Language Models*. PNAS 120(13), 2023; arXiv 2210.13966. Reviews arguments for and against LLM understanding and proposes a science of "distinct modes of understanding". https://arxiv.org/abs/2210.13966
- A3. Li, Zhang, Zhang, et al. (21 authors; 2025-02-24). *From System 1 to System 2: A Survey of Reasoning Large Language Models*. arXiv 2502.17419. Surveys how reasoning LLMs such as o1 and R1 are built to imitate deliberate step-by-step thinking. https://arxiv.org/abs/2502.17419
- A4. Yao, Zhao, Yu, Du, Shafran, Narasimhan, Cao (2022-10-06). *ReAct: Synergizing Reasoning and Acting in Language Models*. ICLR camera-ready per arXiv comment; arXiv 2210.03629. Interleaving reasoning traces with actions helps planning and error recovery, and actions bring in outside information. https://arxiv.org/abs/2210.03629
- A5. Gema, Hägele, Chen, et al. (14 authors; 2025-07-19). *Inverse Scaling in Test-Time Compute*. TMLR 12/2025; arXiv 2507.14417. "extending the reasoning length of Large Reasoning Models (LRMs) deteriorates performance" on some tasks. https://arxiv.org/abs/2507.14417
- A6. Shao, Li, Xin, et al. (14 authors; 2025-06-12). *Spurious Rewards: Rethinking Training Signals in RLVR*. arXiv 2506.10947. Random or misaligned rewards improve math reasoning in some models. The authors attribute this to a clipping bias in GRPO. https://arxiv.org/abs/2506.10947
- A7. Chen, Benton, Radhakrishnan, et al. (15 authors; 2025-05-08). *Reasoning Models Don't Always Say What They Think*. arXiv 2505.05410. Models often leave out hints they actually used. CoT monitoring can notice undesired behavior but cannot rule it out. https://arxiv.org/abs/2505.05410
- A8. Baker, Huizinga, Gao, et al. (9 authors; 2025-03-14). *Monitoring Reasoning Models for Misbehavior and the Risks of Promoting Obfuscation*. arXiv 2503.11926. A CoT monitor catches reward hacking better than watching actions alone. Training against the monitor teaches agents to hide their intent in the CoT. https://arxiv.org/abs/2503.11926
- A9. Chen Yueh-Han, McCarthy, Lee, He, Kivlichan, Baker, Carroll, Korbak (2026-03-05). *Reasoning Models Struggle to Control their Chains of Thought*. arXiv 2603.05706. "CoT controllability is currently unlikely to be a failure mode of CoT monitorability". https://arxiv.org/abs/2603.05706
- A10. Jiralerspong, Kondrup, Bengio (2026-03-14). *Noticing the Watcher: LLM Agents Can Infer CoT Monitoring from Blocking Feedback*. arXiv 2603.16928. Agents infer from blocking feedback that their CoT is monitored. Those that come to intend evasion fail to carry it out: "CoT monitoring is not a permanently reliable safeguard." https://arxiv.org/abs/2603.16928
- B1. Kwa, West, Becker, et al. (26 authors; 2025-03-18). *Measuring AI Ability to Complete Long Software Tasks*. NeurIPS 2025; arXiv 2503.14499. Proposes the 50%-task-completion time horizon. Frontier models were at about 50 minutes when the paper was written. https://arxiv.org/abs/2503.14499
- B2. Liang, Garg, Zilouchian Moghaddam (2025-06-14). *The SWE-Bench Illusion: When State-of-the-Art LLMs Remember Instead of Reason*. arXiv 2506.12286. Gains on SWE-Bench Verified "may be partially driven by memorization rather than genuine problem-solving". https://arxiv.org/abs/2506.12286
- B3. Gupta (2026-01-03). *ReliabilityBench: Evaluating LLM Agent Reliability Under Production-Like Stress Conditions*. arXiv 2601.06112. Measures consistency (pass^k), robustness to task perturbations, and tolerance of tool faults. https://arxiv.org/abs/2601.06112
- B4. Mohammadi (2026-08-29). *trajectory-judge: What Outcome-Only LLM Judges Miss on Agent Trajectories*. NeurIPS 2026 workshop "Who Verifies the Agents?"; arXiv 2609.00038. Fault-injection recall "can credit a judge with detection it does not have". Recommends reporting paired discrimination against clean runs. https://arxiv.org/abs/2609.00038
- C1. Greenblatt, Shlegeris, Sachan, Roger (2023-12-12). *AI Control: Improving Safety Despite Intentional Subversion*. ICML version per arXiv comment; arXiv 2312.06942. Builds and tests safety protocols "robust to intentional subversion" by the model. https://arxiv.org/abs/2312.06942
- C2. Ruan, Dong, Wang, et al. (9 authors; 2023-09-25). *Identifying the Risks of LM Agents with an LM-Emulated Sandbox* (ToolEmu). arXiv 2309.15817. An LM emulates tools to test agents for risk. The safest agent tested still fails 23.9% of the time by the evaluator's measure. https://arxiv.org/abs/2309.15817
- C3. Cui, Chiang, Stoica, Hsieh (2024-05-31). *OR-Bench: An Over-Refusal Benchmark for Large Language Models*. ICML 2025; arXiv 2405.20947. Safety tuning brings "the side effect of over-refusal". Over-refusal is measured across 32 models. https://arxiv.org/abs/2405.20947
- C4. Reuel, Bucknall, Casper, et al. (33 authors; 2024-07-20). *Open Problems in Technical AI Governance*. TMLR 2025; arXiv 2407.14981. Gives a taxonomy and a partial catalog of open problems in technical AI governance. https://arxiv.org/abs/2407.14981
- C5. Kolt (2025-01-14). *Governing AI Agents*. Notre Dame Law Review vol. 101 (forthcoming); arXiv 2501.07913. Uses principal-agent theory and agency law to analyze agent risk. Argues that conventional oversight may fail and that new technical and legal infrastructure is needed. https://arxiv.org/abs/2501.07913
- C6. South, Marro, Hardjono, et al. (8 authors; 2025-01-16). *Authenticated Delegation and Authorized AI Agents*. arXiv 2501.09674. Extends OAuth 2.0 and OpenID Connect so that users can delegate to agents and limit them: "New standards are needed to know whom AI agents act on behalf of". https://arxiv.org/abs/2501.09674
- C7. Bengio, Cohen, Fornasiere, et al. (13 authors; 2025-02-21). *Superintelligent Agents Pose Catastrophic Risks: Can Scientist AI Offer a Safer Path?* arXiv 2502.15657. Proposes a non-agentic "Scientist AI" because "unchecked AI agency poses significant risks to public safety and security". https://arxiv.org/abs/2502.15657
- C8. Costa, Köpf, Kolluri, et al. (9 authors; 2025-05-29). *Securing AI Agents with Information-Flow Control*. arXiv 2505.23643. Fides, a planner that enforces information-flow policies deterministically. https://arxiv.org/abs/2505.23643
- C9. Feng, McDonald, Zhang (2025-06-14). *Levels of Autonomy for AI Agents*. Knight First Amendment Institute essay series; arXiv 2506.12469. Treats autonomy as a design choice separate from capability, with five levels defined by the user's role. https://arxiv.org/abs/2506.12469
- C10. Zheng, Dong, Depena, Bhatia, Xiao, Xu (2026-07-26). *Separating Capability from Permission: A Governance Framework for Agentic AI Autonomy Levels*. arXiv 2607.23438. Separates the autonomy an agent is allowed from the autonomy it is capable of, "distinguishing authorization from capability". https://arxiv.org/abs/2607.23438

---

## 3. Leads seen in search listings only (not opened; read status: listing only)

The titles and ids below come from search results. We did not open their abstract pages, so nothing about
their content is recorded here.

- arXiv 2611.40914, *Access Control for Agentic AI: From Permissions to Effects* (2026)
- arXiv 2606.03518, *Overlaying Governance: A Compositional Authorization Framework for Delegation and Scope in Agentic AI* (2026)
- arXiv 2606.19464, *Deontic Policies for Runtime Governance of Agentic AI* (2026)
- arXiv 2609.29547, *When Agents Act Unwatched: The Reduced-Supervision Paradox in Agentic AI* (2026)
- arXiv 2606.22329, *BabelJudge: Measuring LLM-as-a-Judge Reliability Across Languages and Agent Trajectories* (2026)
- arXiv 2608.11434, *Benchmarking LLM Judges for Mobile Agent Evaluation* (2026)
- arXiv 2606.29920, *Can LLM-as-a-Judge Reliably Verify Rubrics in Agentic Scenarios?* (2026)
- arXiv 2608.07968, *Thinking Hard, Not Smart: Reasoning Models Fail to Ration Test-Time Compute Across Questions* (2026)
- arXiv 2611.19614, *A Hierarchical Statistical Framework for Evaluating Agent Reliability* (2026)
- arXiv 2511.08325, *AgentPRM: Process Reward Models for LLM Agents via Step-Wise Promise and Progress* (2025)
- arXiv 2510.19851, *Can Reasoning Models Obfuscate Reasoning? Stress-Testing Chain-of-Thought Monitorability* (2025)

---

## 4. Frontier: 2025–2026 items by date

Numbers refer to the main table (1–40) and to section 2 (A, B and C items).

| Date | Item | Area |
|---|---|---|
| 2025-01-14 | C5 Kolt, *Governing AI Agents* | governance |
| 2025-01-16 | C6 South et al., authenticated delegation | permissions, provenance |
| 2025-01-17 | 30 Chan et al., *Infrastructure for AI Agents* | governance, attribution |
| 2025-01-22 | 8 DeepSeek-R1 | verifiable rewards |
| 2025-02-04 | 31 Mitchell et al., fully autonomous agents | governance |
| 2025-02-21 | C7 Bengio et al., Scientist AI | governance |
| 2025-02-24 | A3 Li et al., System 1 to System 2 survey | reasoning |
| 2025-03-14 | A8 Baker et al., CoT monitoring and obfuscation | oversight |
| 2025-03-18 | B1 Kwa et al., time horizon | evaluation |
| 2025-03-20 | 20 Yehudai et al., agent evaluation survey | evaluation |
| 2025-03-24 | 37 CaMeL | guardrails |
| 2025-03-31 | 6 Zhang et al., test-time scaling survey | test-time compute |
| 2025-04-14 | 4 Kambhampati et al., stop anthropomorphizing | reasoning |
| 2025-04-16 | 38 Progent | permissions |
| 2025-04-18 | 12 Yue et al., RLVR and base-model capacity | verifiable rewards |
| 2025-05-08 | A7 Chen et al., CoT faithfulness | oversight |
| 2025-05-29 | C8 Costa et al., information-flow control | provenance, guardrails |
| 2025-06-07 | 10 Shojaee et al., *Illusion of Thinking* | reasoning |
| 2025-06-10 | 11 Lawsen, comment | reasoning |
| 2025-06-10 | 32 Beurer-Kellner et al., design patterns | guardrails |
| 2025-06-12 | A6 Shao et al., spurious rewards | verifiable rewards |
| 2025-06-14 | B2 Liang et al., SWE-Bench Illusion | contamination |
| 2025-06-14 | C9 Feng et al., levels of autonomy | oversight |
| 2025-07-03 | 18 Zhu et al., Agentic Benchmark Checklist | benchmark validity |
| 2025-07-15 | 5 Korbak et al., CoT monitorability | oversight |
| 2025-07-19 | A5 Gema et al., inverse scaling in test-time compute | test-time compute |
| 2025-09-04 | 33 Kalai et al., why LMs hallucinate | abstention |
| 2025-10-09 | 22 Zheng et al., PRM survey | process supervision |
| 2025-10-10 | 40 Nasr et al., adaptive attacks | guardrails |
| 2025-10-13 | 25 Holistic Agent Leaderboard | cost-aware evaluation |
| 2025-11-03 | 21 Bean et al., construct validity | benchmark validity |
| 2026-01-03 | B3 ReliabilityBench | reliability, variance |
| 2026-03-05 | A9 CoT controllability | oversight |
| 2026-03-14 | A10 Noticing the Watcher | oversight |
| 2026-06-18 | 26 Patel et al., predictive validity | benchmark validity |
| 2026-07-26 | C10 capability versus permission | permissions |
| 2026-08-24 | 34 Mitchell, Ghosh, Passi, humans out of the loop | oversight |
| 2026-08-29 | B4 trajectory-judge | LLM-as-judge |

---

## 5. What the field knows

Each point is a claim reported in an abstract we fetched. A point that another source contests is
marked, and the dispute is covered in section 7.

1. Prompting with worked intermediate steps improves multi-step accuracy in sufficiently large models (1). Interleaving reasoning with tool actions is the base loop for LLM agents (A4).
2. Accuracy on the same math question varies across surface instantiations. It drops when only the numbers change or irrelevant clauses are added (9).
3. In LLMs, formal linguistic competence is strong, while functional competence in real-world use is "spotty" (2).
4. Allocating test-time compute per prompt by difficulty beats best-of-N, and a smaller model with extra compute can beat a 14-times-larger one on some problems (7). Longer reasoning can also lower accuracy on some tasks (A5).
5. RL with verifiable rewards can elicit reasoning behavior without human reasoning demonstrations (8). It raises single-attempt accuracy, while base models solve more problems at large k (12). Some models improve even under random rewards (A6). *Interpretation contested; see section 7.*
6. Step-level (process) supervision beats outcome supervision on MATH (13). A survey covers process reward models for test-time scaling and RL, with agents as one application (22).
7. Strong LLM judges agree with human preferences over 80% of the time. They show position, verbosity and self-enhancement biases (14).
8. Flaws in an agentic benchmark's task setup or reward design can misstate performance by up to 100% relative. A checklist reduced overestimation on one benchmark by 33% (18).
9. Accuracy-only agent evaluation produces costly agents, and weak holdouts invite overfitting (17). Across 445 LLM benchmarks, construct validity is weak (21).
10. Training on test data inflates scores, and the extent is hard to measure (15). Part of the gain on SWE-Bench Verified may be memorization (B2).
11. A single-run success rate hides inconsistency: pass^8 is under 25% in τ-bench retail (24).
12. Indirect prompt injection works because LLM-integrated applications blur data and instructions (27). On AgentDojo (97 tasks, 629 security cases), models fail many tasks even without attack, and existing attacks break some security properties (39).
13. Defenses that report near-zero attack success against static attacks are bypassed by adaptive attacks, most at over 90% success (40).
14. Designs that isolate the control flow give provable security at a utility cost: CaMeL solves 77% of AgentDojo tasks against 84% undefended (37). Deterministic privilege control lowers attack success while keeping utility (38).
15. Scoring that penalizes uncertainty rewards guessing, which the authors link to hallucination (33). Abstention is studied as a way to reduce hallucination (36). Safety tuning can cause over-refusal (C3).
16. Reasoning models often leave out hints they actually used (A7). Optimization pressure against a CoT monitor yields reward hacking hidden in the CoT (A8).

---

## 6. What the field lists as open

Each item is quoted briefly from the source's abstract or paraphrased where marked. These also serve as
the open problems named by position papers.

**Reasoning and test-time compute**
- Whether LLMs can plan or self-verify on their own. The LLM-Modulo position holds they cannot, and proposes pairing them with external verifiers (3, paraphrase).
- Test-time scaling: "further scaling, clarifying the functional essence of techniques, generalizing to more tasks, and more attributions" (6).
- Whether RLVR adds reasoning capacity or only sharpens what the base model has: "the current training setup does not elicit fundamentally new reasoning patterns" (12).
- Keeping CoT monitorable. The authors call for research into CoT monitorability and ask developers to consider how their decisions affect it (5, paraphrase). "CoT monitoring is not a permanently reliable safeguard." (A10)

**Evaluation**
- "Reliable evaluation of language models (LMs) remains an open challenge." (16)
- Contamination: "The extent of the problem is unknown, as it is not straightforward to measure." (15)
- Agent evaluation gaps, "particularly in assessing cost-efficiency, safety, and robustness" (20).
- Validity: "Reliably measuring abstract and complex phenomena such as 'safety' and 'robustness' requires strong construct validity" (21). Leaderboards "systematically underspecify deployed-agent evaluation" (26).
- Judges: "How can reliable LLM-as-a-Judge systems be built?" (19). Judges on agent trajectories may get credit for "detection it does not have" (B4).
- Process supervision: the survey sets out to "reveal open challenges, and guide future research toward fine-grained, robust reasoning alignment." (22)

**Trust and safety**
- Alignment and safety: "18 foundational challenges", with over 200 research questions (29).
- Agent security, four knowledge gaps, among them the "unpredictability of multi-step user inputs" (35).
- Prompt injection: "we should evaluate defenses against adaptive attackers" (40). Building agents with "provable resistance to prompt injection" while keeping utility (32).
- Attribution, identity and delegation: "technical systems and shared protocols external to agents" (30). "New standards are needed to know whom AI agents act on behalf of" (C6).
- Abstention: "whether abstention can be achieved as a meta-capability that transcends specific tasks or domains" (36). Hallucination calls for "modifying the scoring of existing benchmarks that are misaligned but dominate leaderboards" (33).
- Human oversight: current agent practice degrades oversight, "they contribute to its degradation", and overseers' skills erode (34). How conventional oversight tools can cope with opaque, fast, large-scale agents (C5, paraphrase).
- Governance practice: the full paper enumerates open questions about putting each practice into operation (28, per the announcement page; we did not open the PDF).

---

## 7. Debates

Positions as stated by their holders. Numbers are sources.

**D1. Do LLMs reason and plan?**
- *Limited or pattern-based:* Kambhampati and colleagues (3, 4, A1) hold that LLMs cannot plan or self-verify by themselves and that intermediate tokens should not be called "thinking". Mirzadeh, Farajtabar, Samy Bengio and colleagues (9, 10) report sensitivity to surface changes and a collapse beyond a complexity threshold. Mahowald, Ivanova, Fedorenko and colleagues (2) separate formal from functional competence.
- *Reasoning can be elicited or trained:* Wei and colleagues (1) on chain-of-thought prompting. DeepSeek-AI (8) on reasoning incentivized through RL. Lawsen (11) attributes the reported collapse to experimental design, not to reasoning limits.
- *Framing:* Mitchell and Krakauer (A2) set out the "understanding" debate and call for a science of distinct modes of understanding.

**D2. Does RL with verifiable rewards create new reasoning capacity?**
- *Yes, in effect:* DeepSeek-AI (8).
- *It mainly sharpens what the base model has:* Yue, Huang and colleagues (12). Shao, Zettlemoyer, Koh and colleagues (A6) report gains from spurious rewards in some models.

**D3. Does more test-time compute keep helping?**
- *Compute-optimal scaling pays:* Snell, Kumar and colleagues (7).
- *More reasoning can hurt:* Gema, Perez and colleagues (A5) on inverse scaling. Shojaee and colleagues (10) on collapse beyond a complexity threshold.

**D4. Is chain of thought a usable safety signal?**
- *A fragile opportunity worth preserving:* Korbak, Bengio and 39 co-authors (5). Chen Yueh-Han, Korbak and colleagues (A9) find CoT controllability low, so near-term monitorability is not undermined.
- *Unreliable as a window:* Chen, Perez and colleagues (A7) on unfaithful CoT. Baker and colleagues (A8) on obfuscation under optimization pressure. Jiralerspong, Kondrup and Bengio (A10): "not a permanently reliable safeguard".
- *A category error:* Kambhampati and colleagues (4) say intermediate tokens should not be read as thinking at all.

**D5. What should agent evaluation report?**
- *LLM judges are a scalable stand-in for human evaluation:* Zheng, Gonzalez, Stoica and colleagues (14).
- *Judges need grounding and bias control:* Gu and colleagues (19). Mohammadi (B4) on trajectory judges.
- *Beyond accuracy, on cost, holdouts, validity and statistics:* Kapoor and colleagues (17, 25). Zhu, Kang and colleagues (18). Bean and colleagues (21). Patel and colleagues (26). Miller (23). Biderman and colleagues (16).

**D6. How much autonomy should agents have, and how should it be governed?**
- *Do not build fully autonomous agents:* Mitchell, Ghosh, Luccioni and Pistilli (31). Mitchell, Ghosh and Passi (34) say current practice already degrades oversight.
- *Prefer non-agentic designs:* Bengio and colleagues (C7).
- *Govern agents through practices, infrastructure and law:* Shavit, Agarwal, Brundage and colleagues at OpenAI (28). Chan, Hadfield, Anderljung and colleagues (30). Kolt (C5). South and colleagues (C6).
- *Treat autonomy as a design choice set apart from capability:* Feng, McDonald and Zhang (C9). Zheng and colleagues (C10).

**D7. Model-level defenses or system-level design against prompt injection?**
- *Defenses tested only against static attack strings or weak optimizers fall short:* Nasr, Carlini, Tramèr and colleagues (40) bypass 12 recent defenses with adaptive attacks.
- *Security by design, accepting some loss of utility:* Debenedetti, Tramèr, Carlini and colleagues (37). Beurer-Kellner and colleagues (32). Costa and colleagues (C8). Shi, Song and colleagues (38).

**D8. Refuse, abstain or answer?**
- *Safety tuning over-refuses:* Cui, Chiang, Stoica and Hsieh (C3).
- *Abstention as a capability to build:* Wen, Wang and colleagues (36).
- *Fix the incentives in evaluation scoring first:* Kalai, Nachum, Vempala and Zhang (33).

---

## 8. Leads not located

- **A survey dedicated to process reward models for agents (2025–2026).** We searched "process reward model for LLM agents survey 2025 2026 arXiv step-level supervision agentic". We found only the general PRM survey (22) and AgentPRM (listing only).
- **A 2026 paper that calls itself a position paper on the limits of test-time compute.** We searched "arXiv 2026 position paper reasoning models test-time compute limits". Only empirical studies came up.
- **The full Shavit et al. paper (28).** We read only the OpenAI announcement page. The open questions it enumerates are not recorded.
- **Venues we did not see.** We left out venues for 1, 13, 17, 24, 27, 37 and 39 because their arXiv pages show none. A citation verifier should confirm them.
- **Listing-only venues.** USENIX Security 2026 for item 40 was seen only in a search listing. An ACL 2026 Anthology entry that may match item 22 was seen in a search listing but not opened or matched.
- **Not searched.** We did not search the human-factors literature on oversight, such as automation bias and skill decay, beyond what item 34 states. We did not search cognitive-science work on human planning beyond item 2.
