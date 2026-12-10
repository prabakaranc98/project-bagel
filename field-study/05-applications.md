# Field study 05: where hybrid neural-symbolic and agentic systems are applied and evaluated

Scouted 2026-12-10. This is a map of the field as it stands, by domain. It records what we found; it does not
judge it. Nothing here is checked by the citation verifier yet: every item is a candidate.

## How this was gathered

- Tools: the built-in web search and web fetch only. No Firecrawl in any form.
- Abstracts were read from arXiv (the abstract page, or arXiv's export API for batches of ids), from the
  proceedings page (ICLR via mlanthology), or from Europe PMC (FunSearch). The fetch tool returns a summary of the
  page written by a small model, so claims below are close paraphrases of the abstract, with numbers kept as the
  tool returned them. Short quotations are marked with quotation marks.
- No paper was read in full.
- **Read status:** *read in full* · *read in part* · *abstract only* · *listing only* (search result or catalogue
  record, abstract not seen) · *from memory*. Where a detail comes from a search listing rather than the abstract,
  the cell says "(listing)".
- **Kind:** foundation · position · survey · method · system · benchmark · frontier. No frontier window was given,
  so we tag items dated 2025-12-10 to 2026-12-10 as "frontier" in addition to their main kind.
- Ground-truth types used below: **executable** (code, query or answer checked automatically against a reference or
  by running it), **rule-based** (checked against a formal rule, state or specification), **simulated** (an
  environment or simulated user produces the outcome), **expert-judged** (humans with domain expertise grade),
  **model-judged** (an LLM grades against a rubric).

---

## 1. Autonomous data science and analytics agents

| ID | Kind | Year | Authors | Title | Venue / id | Link | Claim (from abstract) | Read |
|---|---|---|---|---|---|---|---|---|
| DS1 | survey | 2025 | Ke Chen, Peiran Wang, Yaoning Yu, Xianyang Zhan, Haohan Wang | Large Language Model-based Data Science Agent: A Survey | arXiv 2508.02744 | https://arxiv.org/abs/2508.02744 | Reviews LLM-based data science agents, linking agent design principles to data science workflow stages. (A search listing gave a different author order; the arXiv page lists Ke Chen first.) | abstract only |
| DS2 | survey | 2025 | Mizanur Rahman, Amran Bhuiyan, Mohammed Saidul Islam, Md Tahmid Rahman Laskar, et al. (8) | LLM-Based Data Science Agents: A Survey of Capabilities, Challenges, and Future Directions | arXiv 2510.04023 | https://arxiv.org/abs/2510.04023 | Maps 45 systems onto six lifecycle stages; "most systems emphasize exploratory analysis, visualization, and modeling" while neglecting business understanding, deployment and monitoring; "over 90% lack explicit trust and safety mechanisms". | abstract only |
| DS3 | survey | 2024 | Maojun Sun, Ruijian Han, Binyan Jiang, Houduo Qi, et al. (7) | A Survey on Large Language Model-based Agents for Statistics and Data Science | arXiv 2412.14222; The American Statistician (2025) | https://arxiv.org/abs/2412.14222 | Overview of the evolution, capabilities and applications of LLM-based "data agents". | abstract only |
| DS4 | position | 2023 | Alexander Tornede, Difan Deng, Theresa Eimer, Joseph Giovanelli, et al. (11) | AutoML in the Age of Large Language Models: Current Challenges, Future Opportunities and Risks | arXiv 2306.08107; TMLR | https://arxiv.org/abs/2306.08107 | Examines how AutoML and LLMs can benefit each other in both directions, with the challenges and risks of each. | abstract only |
| DS5 | benchmark | 2024 | Liqiang Jing, Zhehui Huang, Xiaoyang Wang, Wenlin Yao, et al. (9) | DSBench: How Far Are Data Science Agents from Becoming Data Science Experts? | arXiv 2409.07703 | https://arxiv.org/abs/2409.07703 | 466 data analysis and 74 data modeling tasks; the best agent solves 34.12% of analysis tasks and reaches a 34.74% relative performance gap on modeling. | abstract only |
| DS6 | benchmark | 2025 | Alex Egg, Martin Iglesias Goyanes, Friso Kingma, Andreu Mora, et al. (6) | DABstep: Data Agent Benchmark for Multi-step Reasoning | arXiv 2506.23719 | https://arxiv.org/abs/2506.23719 | Over 450 tasks from a financial analytics platform; "a factoid-style answer format with automatic correctness checks"; the best agent reaches 14.55% on the hardest tasks. | abstract only |
| DS7 | benchmark | 2024 | Fangyu Lei, Jixuan Chen, Yuxiao Ye, Ruisheng Cao, et al. (16) | Spider 2.0: Evaluating Language Models on Real-World Enterprise Text-to-SQL Workflows | arXiv 2411.07763; ICLR 2025 Oral | https://arxiv.org/abs/2411.07763 | 632 enterprise text-to-SQL workflow problems on databases "often containing over 1,000 columns" in BigQuery, Snowflake and others; an o1-preview agent solves 21.3%, against 91.2% on Spider 1.0 and 73.0% on BIRD. The grading method is not stated in the abstract. | abstract only |
| DS8 | benchmark | 2025 | Eugenie Lai, Gerardo Vitagliano, Ziyu Zhang, Om Chabra, et al. (19) | KramaBench: A Benchmark for AI Systems on Data-to-Insight Pipelines over Data Lakes | arXiv 2506.06541 | https://arxiv.org/abs/2506.06541 | 104 challenges over 1,700 files from 24 sources in 6 domains; the best system reaches 55% end-to-end accuracy in the full data-lake setting. | abstract only |
| DS9 | benchmark | 2024 | Xueyu Hu, Ziyu Zhao, Shuang Wei, Ziwei Chai, et al. (17) | InfiAgent-DABench: Evaluating Agents on Data Analysis Tasks | arXiv 2401.05507 | https://arxiv.org/abs/2401.05507 | 257 questions over 52 CSV files, 34 LLMs evaluated; a specialised agent (DAAgent) surpasses GPT-3.5 by 3.9%. | abstract only |
| DS10 | benchmark | 2024 | Yiming Huang, Jianwen Luo, Yan Yu, Yitong Zhang, et al. (11) | DA-Code: Agent Data Science Code Generation Benchmark for Large Language Models | arXiv 2410.07331; EMNLP 2024 | https://arxiv.org/abs/2410.07331 | Agent-based data science code generation benchmark; the best LLMs reach 30.5% accuracy. | abstract only |
| DS11 | system | 2024 | Sirui Hong, Yizhang Lin, Bang Liu, Bangbang Liu, et al. (27) | Data Interpreter: An LLM Agent For Data Science | arXiv 2402.18679 | https://arxiv.org/abs/2402.18679 | Raises InfiAgent-DABench accuracy from 75.9% to 94.9%; ML tasks 88% to 95%, open-ended tasks 60% to 97%. | abstract only |
| DS12 | benchmark | 2023 | Juan Sequeda, Dean Allemang, Bryon Jacob | A Benchmark to Understand the Role of Knowledge Graphs on Large Language Model's Accuracy for Question Answering on Enterprise SQL Databases | arXiv 2311.07509 | https://arxiv.org/abs/2311.07509 | GPT-4 zero-shot question answering over an enterprise SQL database reaches 16% accuracy, rising to 54% when the questions are posed over a knowledge-graph representation. | abstract only |
| DS13 | method | 2024 | Dean Allemang, Juan Sequeda | Increasing the LLM Accuracy for Question Answering: Ontologies to the Rescue! | arXiv 2405.11706 | https://arxiv.org/abs/2405.11706 | An ontology-based query check plus LLM repair raises accuracy to 72%, with a further 8% "I don't know", for an error rate of 20%. | abstract only |

- **Deployed or published systems.** Agent systems such as Data Interpreter (DS11); DS2 maps 45 systems. Deployment
  reports were not found in this pass; DS2 records that deployment and monitoring are the least covered stages.
- **Benchmarks and ground truth.** Mostly **executable**: factoid answers checked automatically (DS6), reference
  answers and accuracy (DS5, DS8, DS9, DS10), a computed metric for modeling tasks (DS5). Spider 2.0's checking
  method is not in its abstract (DS7).
- **Formal structure and reported effect.** Knowledge graph over an enterprise SQL schema: 16% to 54% (DS12);
  ontology-based query checking and repair: 72% with 8% abstentions (DS13). DS1 lists "knowledge" as one design
  dimension of agents.
- **Open, as the domain lists it.** Business understanding, deployment and monitoring stages; multimodal reasoning and
  tool orchestration "remain unresolved challenges"; "alignment stability, explainability, governance, and robust
  evaluation frameworks" (DS2). AutoML-LLM risks (DS4).
- **Surveys or positions.** Three agent surveys (DS1 to DS3) and one AutoML position (DS4). No survey on
  neuro-symbolic data agents was found.

---

## 2. Cloud and software operations (AIOps, SRE, incident agents)

| ID | Kind | Year | Authors | Title | Venue / id | Link | Claim (from abstract) | Read |
|---|---|---|---|---|---|---|---|---|
| OPS1 | position | 2024 | Manish Shetty, Yinfang Chen, Gagan Somashekar, Minghua Ma, et al. (13) | Building AI Agents for Autonomous Clouds: Challenges and Design Principles | arXiv 2407.12165 (SoCC 2024 per listing) | https://arxiv.org/abs/2407.12165 | Self-healing clouds through AIOps are "hampered by the lack of standardized frameworks for building, evaluating, and improving AIOps agents"; frames requirements, then design decisions. | abstract only |
| OPS2 | survey | 2025 | Lingzhe Zhang, Tong Jia, Mengxi Jia, Yifan Wu, et al. (10) | A Survey of AIOps in the Era of Large Language Models | arXiv 2507.12472; accepted by ACM CSUR | https://arxiv.org/abs/2507.12472 | Understanding of the impact, potential and limitations of LLMs in AIOps "remains in its infancy"; extended version of OPS3. (183 papers, 2020 to 2024: listing.) | abstract only |
| OPS3 | survey | 2024 | Lingzhe Zhang, Tong Jia, Mengxi Jia, Yifan Wu, et al. (10) | A Survey of AIOps for Failure Management in the Era of Large Language Models | arXiv 2406.11213 | https://arxiv.org/abs/2406.11213 | Earlier AIOps methods lack "cross-platform generality and cross-task flexibility"; taxonomy covers preprocessing, failure perception, root cause analysis and remediation (listing). | abstract only |
| OPS4 | benchmark | 2025 | Yinfang Chen, Manish Shetty, Gagan Somashekar, Minghua Ma, et al. (9) | AIOpsLab: A Holistic Framework to Evaluate AI Agents for Enabling Autonomous Clouds | arXiv 2501.06706 | https://arxiv.org/abs/2501.06706 | "deploys microservice cloud environments, injects faults, generates workloads, and exports telemetry data"; evaluates agents across the incident lifecycle; no scores in the abstract. | abstract only |
| OPS5 | benchmark | 2025 | Saurabh Jha, Rohan Arora, Yuji Watanabe, Takumi Yanagawa, et al. (43) | ITBench: Evaluating AI Agents across Diverse Real-World IT Automation Tasks | arXiv 2502.05352 | https://arxiv.org/abs/2502.05352 | 94 real-world scenarios; agents resolve 13.8% of SRE, 25.2% of CISO and 0% of FinOps scenarios. | abstract only |
| OPS6 | benchmark | 2025 | Junjielong Xu, Qinan Zhang, Zhiqing Zhong, Shilin He, et al. (10) | OpenRCA: Can Large Language Models Locate the Root Cause of Software Failures? | ICLR 2025 | https://mlanthology.org/iclr/2025/xu2025iclr-openrca | 335 failures from three enterprise systems with over 68 GB of logs, metrics and traces; with an RCA agent the best model "solved only 11.34% failure cases". | abstract only |
| OPS7 | benchmark | 2024 | Luan Pham, Hongyu Zhang, Huong Ha, Flora Salim, et al. (5) | RCAEval: A Benchmark for Root Cause Analysis of Microservice Systems with Telemetry Data | arXiv 2412.17015 | https://arxiv.org/abs/2412.17015 | 735 failure cases from three microservice systems and fifteen reproducible baselines. | abstract only |
| OPS8 | system | 2023 | Yinfang Chen, Huaibing Xie, Minghua Ma, Yu Kang, et al. (18) | Automatic Root Cause Analysis via Large Language Models for Cloud Incidents | arXiv 2305.15778 | https://arxiv.org/abs/2305.15778 | RCACopilot reaches RCA accuracy up to 0.766 on a year of Microsoft incidents. | abstract only |
| OPS9 | system | 2023 | Zefan Wang, Zichuan Liu, Yingying Zhang, Aoxiao Zhong, et al. (9) | RCAgent: Cloud Root Cause Analysis by Autonomous Agents with Tool-Augmented Large Language Models | arXiv 2310.16340; CIKM 2024 | https://arxiv.org/abs/2310.16340 | Tool-augmented agent outperforms ReAct on RCA aspects; integrated into Alibaba Cloud's Flink platform. | abstract only |
| OPS10 | method | 2025 | Shengkun Cui, Rahul Krishna, Saurabh Jha, Ravishankar K. Iyer | PRAXIS: Integrating Program Analysis with Observability for Root-Cause Analysis | arXiv 2512.22113; DSN 2026 | https://arxiv.org/abs/2512.22113 | LLM orchestrator traversing a service dependency graph and a program dependence graph improves RCA accuracy by up to 6.3x and cuts tokens by 5.3x against ReAct baselines, on 30 incidents. | abstract only |
| OPS11 | method | 2025 | Yifang Tian, Yaming Liu, Zichun Chong, Zihang Huang, Hans-Arno Jacobsen | GALA: Can Graph-Augmented Large Language Model Agentic Workflows Elevate Root Cause Analysis? | arXiv 2508.12472 | https://arxiv.org/abs/2508.12472 | Combines statistical causal inference with iterative LLM reasoning; up to 42.22% accuracy gains over state-of-the-art methods. | abstract only |

- **Deployed or published systems.** RCACopilot evaluated on a year of Microsoft incidents (OPS8); RCAgent integrated
  in Alibaba Cloud Flink (OPS9). Open frameworks: AIOpsLab (OPS4), ITBench (OPS5).
- **Benchmarks and ground truth.** **Simulated with injected faults**, so the root cause is known by construction
  (OPS4; OPS7 failure cases); labelled real failures with time, component and reason (OPS6). Live environments make
  remediation checkable by running the system (OPS4, OPS5).
- **Formal structure and reported effect.** Service and program dependence graphs: up to 6.3x RCA accuracy and 5.3x
  fewer tokens (OPS10); causal graphs plus LLM: up to 42.22% gains (OPS11).
- **Open, as the domain lists it.** Standard frameworks for building and evaluating agents (OPS1); cross-platform
  generality and cross-task flexibility (OPS3); low solve rates on real telemetry (OPS6, 11.34%) and on FinOps (OPS5, 0%).
- **Surveys or positions.** One position (OPS1) and two surveys from one group (OPS2, OPS3). No neuro-symbolic AIOps
  survey was found.

---

## 3. Agentic enterprises (agents running business processes)

| ID | Kind | Year | Authors | Title | Venue / id | Link | Claim (from abstract) | Read |
|---|---|---|---|---|---|---|---|---|
| ENT1 | position | 2026 | Diego Calvanese, Angelo Casciani, Giuseppe De Giacomo, Marlon Dumas, et al. (18) | Agentic Business Process Management: A Research Manifesto | arXiv 2603.18916 (Information Systems 140, 2026, 102738 per listing) | https://arxiv.org/abs/2603.18916 | APM agents need "framed autonomy, explainability, conversational actionability, and self-modification"; introduces core abstractions and names research challenges across BPM, AI and multi-agent systems. | abstract only |
| ENT2 | position | 2026 | Marlon Dumas, Fredrik Milani, David Chapela-Campa | Agentic Business Process Management Systems | arXiv 2601.18833; AI4BPM at BPM 2025 | https://arxiv.org/abs/2601.18833 | Places agentic BPM systems in the history of BPM technologies, some automating single tasks and others orchestrating processes; architectural vision (listing). | abstract only |
| ENT3 | position | 2022 | Marlon Dumas, Fabiana Fournier, Lior Limonad, Andrea Marrella, et al. (15) | AI-Augmented Business Process Management Systems: A Research Manifesto | arXiv 2201.12855; ACM TMIS 14(1), 2023 | https://arxiv.org/abs/2201.12855 | AI-augmented BPM systems aim to make process execution more adaptable; sets out a vision and research challenges. | abstract only |
| ENT4 | position | 2023 | Maxim Vidgof, Stefan Bachhofner, Jan Mendling | Large Language Models for Business Process Management: Opportunities and Challenges | arXiv 2304.04309 | https://arxiv.org/abs/2304.04309 | LLM opportunities across BPM lifecycle tasks; six research directions with challenges. | abstract only |
| ENT5 | method | 2023 | Yining Ye, Xin Cong, Shizuo Tian, Jiannan Cao, et al. (12) | ProAgent: From Robotic Process Automation to Agentic Process Automation | arXiv 2311.10751 | https://arxiv.org/abs/2311.10751 | Proposes Agentic Process Automation: workflows built from human instructions, executed by coordinated specialised agents. | abstract only |
| ENT6 | benchmark | 2024 | Shunyu Yao, Noah Shinn, Pedram Razavi, Karthik Narasimhan | τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains | arXiv 2406.12045 | https://arxiv.org/abs/2406.12045 | Simulated users, domain API tools and "policy guidelines"; evaluation "compares the database state at the end of a conversation with the annotated goal state"; gpt-4o succeeds on under 50% of tasks, pass^8 under 25% in retail. | abstract only |
| ENT7 | benchmark | 2024 | Alexandre Drouin, Maxime Gasse, Massimo Caccia, Issam H. Laradji, et al. (12) | WorkArena: How Capable Are Web Agents at Solving Common Knowledge Work Tasks? | arXiv 2403.07718 | https://arxiv.org/abs/2403.07718 | 33 tasks on the ServiceNow platform; web agents show a considerable gap to full task automation. | abstract only |
| ENT8 | benchmark | 2024 | Frank F. Xu, Yufan Song, Boxuan Li, Yuxuan Tang, et al. (21) | TheAgentCompany: Benchmarking LLM Agents on Consequential Real World Tasks | arXiv 2412.14161 | https://arxiv.org/abs/2412.14161 | A self-contained environment that "mimics a small software company"; the most competitive agent completes 30% of tasks autonomously. The checking method is not in the abstract. | abstract only |
| ENT9 | benchmark | 2025 | Kung-Hsiang Huang, Akshara Prabhakar, Onkar Thorat, Divyansh Agarwal, et al. (9) | CRMArena-Pro: Holistic Assessment of LLM Agents Across Diverse Business Scenarios and Interactions | arXiv 2505.18878 | https://arxiv.org/abs/2505.18878 | Nineteen expert-validated tasks; about 58% single-turn success, about 35% multi-turn, near-zero inherent confidentiality awareness. | abstract only |
| ENT10 | benchmark | 2024 | Ruixuan Xiao, Wentao Ma, Ke Wang, Yuchuan Wu, et al. (8) | FlowBench: Revisiting and Benchmarking Workflow-Guided Planning for LLM-based Agents | arXiv 2406.14884 | https://arxiv.org/abs/2406.14884 | Formalises workflow knowledge in diverse formats over 51 scenarios in 6 domains; "current LLM agents need considerable improvements for satisfactory planning". No format comparison result is given in the abstract. | abstract only |
| ENT11 | survey | 2025 | Mahmoud Mohammadi, Yipeng Li, Jane Lo, Wendy Yip | Evaluation and Benchmarking of LLM Agents: A Survey | arXiv 2507.21504; DOI 10.1145/3711896.3736570 | https://arxiv.org/abs/2507.21504 | Two-dimensional taxonomy of agent evaluation; names enterprise challenges: role-based data access, reliability guarantees, compliance. | abstract only |
| ENT12 | benchmark · frontier | 2026 | Pengrui Lu, Bingyu Xu, Wenjun Zhang, Shengjia Hua, et al. (27) | AlphaEval: Evaluating Agents in Production | arXiv 2604.12162 | https://arxiv.org/abs/2604.12162 | 94 tasks from seven companies across six O*NET domains; evaluates complete agent products rather than only models. | abstract only |
| ENT13 | method | 2025 | Sushant Mehta | Beyond Accuracy: A Multi-Dimensional Framework for Evaluating Enterprise Agentic AI Systems | arXiv 2511.14136 | https://arxiv.org/abs/2511.14136 | CLEAR (cost, latency, efficacy, assurance, reliability): accuracy-only optimisation yields agents 4.4 to 10.8x more expensive than cost-aware alternatives of comparable performance; CLEAR predicts production success better (ρ=0.83) than accuracy alone (ρ=0.41). | abstract only |

- **Deployed or published systems.** Agentic process automation (ENT5); manifestos for agentic BPM (ENT1 to ENT3).
  ENT12 draws tasks from seven companies that deploy agents. No deployment case study was read.
- **Benchmarks and ground truth.** **Rule-based state checks with simulated users**: final database state against
  an annotated goal state (ENT6). Expert-validated tasks (ENT9). Simulated workplaces on real platforms (ENT7, ENT8).
- **Formal structure and reported effect.** Policies given to the agent (ENT6) and workflow knowledge in formal
  formats (ENT10) are used, but no effect size for the formal structure was in the abstracts read. Process models
  and "framed autonomy" are the manifesto's proposal (ENT1), not a measured result.
- **Open, as the domain lists it.** Framed autonomy, explainability, conversational actionability, self-modification
  (ENT1); multi-turn reliability and confidentiality (ENT9); role-based access, reliability, compliance (ENT11); cost
  and reliability beyond accuracy (ENT13).
- **Surveys or positions.** Strong position literature from BPM (ENT1 to ENT4); one evaluation survey with an
  enterprise section (ENT11).

---

## 4a. Law

| ID | Kind | Year | Authors | Title | Venue / id | Link | Claim (from abstract) | Read |
|---|---|---|---|---|---|---|---|---|
| LAW1 | survey · frontier | 2026 | Shuang Liu, Ruijia Zhang, Ruoyun Ma, Yujia Deng, et al. (9) | LLM Agents in Law: Taxonomy, Applications, and Challenges | arXiv 2601.06216 (ACL 2026 per listing) | https://arxiv.org/abs/2601.06216 | Standalone LLMs face "significant limitations regarding hallucination, outdated information, and verifiability"; surveys agent architectures, applications and evaluation of agentic performance in law. | abstract only |
| LAW2 | position | 2025 | Eljas Linna, Tuula Linna | Challenges for Generative AI in Legal Reasoning | arXiv 2508.18880 | https://arxiv.org/abs/2508.18880 | RAG, multi-agent systems and neuro-symbolic AI each address only narrow parts of legal reasoning; recommends staged adoption. | abstract only |
| LAW3 | benchmark | 2023 | Neel Guha, Julian Nyarko, Daniel E. Ho, Christopher Ré, et al. (40) | LegalBench: A Collaboratively Built Benchmark for Measuring Legal Reasoning in Large Language Models | arXiv 2308.11462 | https://arxiv.org/abs/2308.11462 | 162 legal reasoning tasks built with legal professionals; 20 LLMs evaluated. | abstract only |
| LAW4 | benchmark | 2024 | Haitao Li, Junjie Chen, Jingli Yang, Qingyao Ai, et al. (13) | LegalAgentBench: Evaluating LLM Agents in Legal Domain | arXiv 2412.17259; ACL 2025 | https://arxiv.org/abs/2412.17259 | Chinese legal agent benchmark: 17 corpora, 37 tools, 300 annotated tasks, eight LLMs; adds progress rates from keyword analysis of intermediate steps. | abstract only |
| LAW5 | benchmark | 2024 | Varun Magesh, Faiz Surani, Matthew Dahl, Mirac Suzgun, et al. (6) | Hallucination-Free? Assessing the Reliability of Leading AI Legal Research Tools | arXiv 2405.20362 | https://arxiv.org/abs/2405.20362 | Preregistered study: commercial legal research tools from LexisNexis and Thomson Reuters hallucinate 17% to 33% of the time, less than GPT-4 but short of vendor claims. | abstract only |
| LAW6 | method | 2025 | William Jurayj, Nils Holzenberger, Benjamin Van Durme | Language Models and Logic Programs for Trustworthy Tax Reasoning | arXiv 2508.21051; AAAI 2026 | https://arxiv.org/abs/2508.21051 | An LLM with a symbolic solver, up-front translation of rules into logic programs and retrieved exemplars, on SARA, "can dramatically improve performance on this task and reduce costs to well below real-world averages". | abstract only |
| LAW7 | method · frontier | 2026 | Parisa Kordjamshidi, Samer Aslan, Madhavan Seshadri, Leslie Barrett, Enrico Santus | Reasoners or Translators? Contamination-aware Evaluation and Neuro-Symbolic Robustness in Tax Law | arXiv 2605.16052 | https://arxiv.org/abs/2605.16052 | Data contamination can inflate LLM tax-law scores; neuro-symbolic hybrids give more reliable and robust reasoning than monolithic LLMs. | abstract only |
| LAW8 | foundation | 2021 | Denis Merigoux, Nicolas Chataing, Jonathan Protzenko | Catala: A Programming Language for the Law | arXiv 2103.03198; DOI 10.1145/3473582 | https://arxiv.org/abs/2103.03198 | A language for turning statutes into executable code; evaluated on US federal income tax section 121 and French family benefits, where "we uncover a bug in the official implementation". | abstract only |

- **Deployed or published systems.** Commercial legal research tools, evaluated in LAW5. Catala's compiler (LAW8).
  Agent architectures surveyed in LAW1.
- **Benchmarks and ground truth.** **Rule-based or executable** for statutory computation: SARA cases checked by a
  logic engine (LAW6, LAW7). Labelled tasks built with lawyers (LAW3). **Expert-judged** hallucination rates (LAW5).
  Keyword-based progress rates (LAW4).
- **Formal structure and reported effect.** Logic programs plus solver improve tax reasoning and cost (LAW6, no number
  in the abstract); hybrids more robust under contamination-aware evaluation (LAW7); statute-as-code found a bug in an
  official implementation (LAW8).
- **Open, as the domain lists it.** Hallucination, outdated information, verifiability (LAW1); narrowness of each
  technique and staged adoption (LAW2); contamination in evaluation (LAW7); gap between vendor claims and measured
  hallucination (LAW5).
- **Surveys or positions.** Agent survey (LAW1) and a position that weighs neuro-symbolic AI explicitly (LAW2).

## 4b. Healthcare

| ID | Kind | Year | Authors | Title | Venue / id | Link | Claim (from abstract) | Read |
|---|---|---|---|---|---|---|---|---|
| MED1 | survey | 2025 | Wenxuan Wang, Zizhan Ma, Zheng Wang, Chenghan Wu, et al. (8) | A Survey of LLM-based Agents in Medicine: How far are we from Baymax? | arXiv 2502.11211; ACL 2025 Findings | https://arxiv.org/abs/2502.11211 | Reviews architectures, applications and evaluation of medical agents; names hallucination, multimodal integration, implementation barriers and ethics as open. (60 studies, 2022 to 2024: listing.) | abstract only |
| MED2 | survey · frontier | 2026 | Shubham Vatsal, Harsh Dubey, Aditi Singh | Agentic AI in Healthcare & Medicine: A Seven-Dimensional Taxonomy for Empirical Evaluation of LLM-based Agents | arXiv 2602.04813; IEEE Access 14 (2026) | https://arxiv.org/abs/2602.04813 | 49 studies; uneven coverage, e.g. External Knowledge Integration about 76% fully implemented, Treatment Planning and Prescription about 59% not implemented. | abstract only |
| MED3 | benchmark | 2025 | Yixing Jiang, Kameron C. Black, Gloria Geng, Danny Park, et al. (7) | MedAgentBench: A Realistic Virtual EHR Environment to Benchmark Medical LLM Agents | arXiv 2501.14654 | https://arxiv.org/abs/2501.14654 | FHIR-compliant environment, 100 patient profiles with over 700,000 data elements, 300 physician-written tasks; best model (Claude 3.5 Sonnet v2) 69.67% success. | abstract only |
| MED4 | benchmark | 2024 | Samuel Schmidgall, Rojin Ziaei, Carl Harris, Eduardo Reis, et al. (6) | AgentClinic: a multimodal agent benchmark to evaluate AI in simulated clinical environments | arXiv 2405.07960 | https://arxiv.org/abs/2405.07960 | Sequential clinical simulation drops MedQA diagnostic accuracy to below a tenth of the original; a notebook tool gives Llama-3 up to 92% relative gains. | abstract only |
| MED5 | benchmark | 2025 | Rahul K. Arora, Jason Wei, Rebecca Soskin Hicks, Preston Bowman, et al. (12) | HealthBench: Evaluating Large Language Models Towards Improved Human Health | arXiv 2505.08775 | https://arxiv.org/abs/2505.08775 | 5,000 multi-turn health conversations with rubrics written by 262 physicians; o3 scores 60%. | abstract only |
| MED6 | system | 2024 | Tao Tu, Anil Palepu, Mike Schaekermann, Khaled Saab, et al. (25) | Towards Conversational Diagnostic AI | arXiv 2401.05654 | https://arxiv.org/abs/2401.05654 | AMIE showed higher diagnostic accuracy than primary care physicians and was rated better on 28 of 32 axes by specialists and 24 of 26 by patient actors. | abstract only |
| MED7 | method | 2023 | Yanjun Gao, Ruizhe Li, Emma Croxford, John Caskey, et al. (9) | Leveraging Medical Knowledge Graphs Into Large Language Models for Diagnosis Prediction: Design and Application Study | arXiv 2308.14321; JMIR AI | https://arxiv.org/abs/2308.14321 | Pairs LLMs with a UMLS-derived knowledge graph (DR.KNOWS) to improve diagnosis and explain the reasoning; no figures came through in the abstract we saw. | abstract only |
| MED8 | method | 2025 | Xuejiao Zhao, Siyan Liu, Su-Yin Yang, Chunyan Miao | MedRAG: Enhancing Retrieval-augmented Generation with Knowledge Graph-Elicited Reasoning for Healthcare Copilot | arXiv 2502.04413 | https://arxiv.org/abs/2502.04413 | A "four-tier hierarchical diagnostic KG" in RAG; "outperforms state-of-the-art models in reducing misdiagnosis rates" on DDXPlus and a private chronic pain dataset. | abstract only |
| MED9 | method | 2024 | Mingyi Jia, Junwen Duan, Yan Song, Jianxin Wang | medIKAL: Integrating Knowledge Graphs as Assistants of LLMs for Enhanced Clinical Diagnosis on EMRs | arXiv 2406.14326 | https://arxiv.org/abs/2406.14326 | Knowledge graphs assist LLM diagnosis from electronic medical records, validated on a new open Chinese EMR dataset. | abstract only |

- **Deployed or published systems.** AMIE (MED6) as a research system; KG-assisted diagnosis methods (MED7 to MED9).
  No clinical deployment report was read.
- **Benchmarks and ground truth.** **Simulated** EHR and patients (MED3, MED4); **expert-judged** via physician
  rubrics (MED5) and specialist and patient-actor ratings (MED6). Whether MED3 success is checked by executable rules
  is not stated in the abstract.
- **Formal structure and reported effect.** UMLS and diagnostic knowledge graphs (MED7 to MED9) are reported to help;
  only directional claims ("reducing misdiagnosis rates") were in the abstracts read, no effect sizes.
- **Open, as the domain lists it.** Hallucination, multimodal integration, implementation barriers, ethics (MED1);
  treatment planning and prescription largely not implemented (MED2); reliability as agents (MED3).
- **Surveys or positions.** Two agent surveys (MED1, MED2). No position paper on neuro-symbolic medicine was found
  in this pass.

## 4c. Education

| ID | Kind | Year | Authors | Title | Venue / id | Link | Claim (from abstract) | Read |
|---|---|---|---|---|---|---|---|---|
| EDU1 | survey | 2025 | Zhendong Chu, Shen Wang, Jian Xie, Tinghui Zhu, et al. (11) | LLM Agents for Education: Advances and Applications | arXiv 2503.11733; EMNLP 2025 Findings | https://arxiv.org/abs/2503.11733 | Reviews LLM agents for educational tasks, the technologies behind them and deployment challenges; pedagogical and domain-specific agents (listing). | abstract only |
| EDU2 | survey | 2024 | Shen Wang, Tianlong Xu, Hang Li, Chaoli Zhang, et al. (8) | Large Language Models for Education: A Survey and Outlook | arXiv 2403.18105 | https://arxiv.org/abs/2403.18105 | Surveys LLMs for student and teacher assistance, adaptive learning and commercial tools; organises datasets and benchmarks; names risks and directions. | abstract only |
| EDU3 | position | 2024 | Chris Davis Jaldi, Eleni Ilkou, Noah Schroeder, Cogan Shimizu | Education in the Era of Neurosymbolic AI | arXiv 2411.12763 | https://arxiv.org/abs/2411.12763 | Proposes a hybrid neurosymbolic architecture with pedagogical agents for personalised learning; preliminary findings. | abstract only |
| EDU4 | benchmark | 2024 | Kaushal Kumar Maurya, KV Aditya Srivatsa, Kseniia Petukhova, Ekaterina Kochmar | Unifying AI Tutor Evaluation: An Evaluation Taxonomy for Pedagogical Ability Assessment of LLM-Powered AI Tutors | arXiv 2412.09416; NAACL 2025 | https://arxiv.org/abs/2412.09416 | Eight-dimension pedagogical taxonomy and MRBench: 192 conversations and 1,596 responses with gold annotations. | abstract only |
| EDU5 | system | 2024 | LearnLM Team, Abhinit Modi, Aditya Srikanth Veerubhotla, Aliya Rysbek, et al. (46) | LearnLM: Improving Gemini for Learning | arXiv 2412.16429 | https://arxiv.org/abs/2412.16429 | Pedagogical instruction-following training; expert raters prefer LearnLM by +31% over GPT-4o, +11% over Claude 3.5 Sonnet, +13% over Gemini 1.5 Pro. | abstract only |
| EDU6 | method · frontier | 2026 | Danial Hooshyar, Gustav Šír, Yeongwook Yang, Tommi Kärkkäinen, et al. (9) | Neural-Symbolic Knowledge Tracing: Injecting Educational Knowledge into Deep Learning for Responsible Learner Modelling | arXiv 2604.08263 | https://arxiv.org/abs/2604.08263 | Responsible-DKT injects mastery rules into deep knowledge tracing: over 0.80 AUC with 10% of training data, up to 0.90 AUC, up to 13% improvement. | abstract only |

- **Deployed or published systems.** LearnLM in Gemini (EDU5). Classic intelligent tutoring systems were not scouted
  in this pass.
- **Benchmarks and ground truth.** **Expert-judged**: gold human annotations on eight pedagogical dimensions (EDU4);
  expert preference (EDU5). Knowledge tracing uses held-out learner responses (EDU6), which is a predictive metric,
  not a learning-gain measure.
- **Formal structure and reported effect.** Rules injected into knowledge tracing: up to 13% improvement and data
  efficiency (EDU6). Neurosymbolic tutoring architecture proposed with preliminary findings (EDU3).
- **Open, as the domain lists it.** Ethics, hallucination and overreliance, integration with existing education
  systems (EDU1, listing); risks and future directions (EDU2).
- **Surveys or positions.** Two surveys (EDU1, EDU2) and one neurosymbolic position (EDU3).

## 4d. Manufacturing

| ID | Kind | Year | Authors | Title | Venue / id | Link | Claim (from abstract) | Read |
|---|---|---|---|---|---|---|---|---|
| MFG1 | survey | 2024 | Yiwei Li, Huaqin Zhao, Hanqi Jiang, Yi Pan, et al. (24) | Large Language Models for Manufacturing | arXiv 2410.21418 | https://arxiv.org/abs/2410.21418 | Surveys how LLMs such as GPT-4V could automate and improve manufacturing tasks, with evaluations across several tasks. | abstract only |
| MFG2 | survey | 2025 | Yinwang Ren, Yangyang Liu, Tang Ji, Xun Xu | AI Agents and Agentic AI-Navigating a Plethora of Concepts for Future Manufacturing | arXiv 2507.01376 | https://arxiv.org/abs/2507.01376 | Reviews LLM agents, multimodal agents and agentic AI, and their applications and challenges in manufacturing. | abstract only |
| MFG3 | survey · frontier | 2026 | Lei Ren, Haiteng Wang, Shixiang Li, Jing Zhang, et al. (10) | Industrial Agentic AI: LLM-Driven New-Generation Agents for Smart Manufacturing | arXiv 2610.26941 | https://arxiv.org/abs/2610.26941 | Five key challenges, a taxonomy of five capability levels and a four-layer architecture; names "dynamic environments, complex physical constraints, and stringent reliability requirements". | abstract only |
| MFG4 | benchmark | 2025 | Dhaval Patel, Shuxin Lin, James Rayfield, Nianjun Zhou, et al. (10) | AssetOpsBench: Benchmarking AI Agents for Task Automation in Industrial Asset Operations and Maintenance | arXiv 2506.03828 | https://arxiv.org/abs/2506.03828 | Four domain agents, 140+ queries, an automated evaluation framework; 250+ users and over 500 agents submitted. (Simulated IoT environment: listing.) | abstract only |
| MFG5 | benchmark | 2025 | Christodoulos Constantinides, Dhaval Patel, Shuxin Lin, Claudio Guerrero, et al. (6) | FailureSensorIQ: A Multi-Choice QA Dataset for Understanding Sensor Relationships and Failure Modes | arXiv 2506.03278; NeurIPS 2025 Datasets and Benchmarks | https://arxiv.org/abs/2506.03278 | Multiple-choice benchmark on failure modes and sensor relationships; top closed models approach expert level but degrade under perturbations. | abstract only |
| MFG6 | method | 2025 | Danny Hoang, David Gorsich, Matthew P. Castanier, Farhad Imani | Knowledge Graph Fusion with Large Language Models for Accurate, Explainable Manufacturing Process Planning | arXiv 2506.13026 | https://arxiv.org/abs/2506.13026 | ARKNESS builds knowledge graphs for RAG; on 155 questions a 3B Llama-3 with it matches GPT-4o, with +25 pp multiple-choice accuracy, +22.4 pp F1 and 8.1x ROUGE-L. | abstract only |

- **Deployed or published systems.** AssetOpsBench's agent catalogue and public platform (MFG4). No plant deployment
  report was read.
- **Benchmarks and ground truth.** **Simulated** IoT environment with automated evaluation (MFG4); **rule-based**
  multiple-choice keys built from failure-mode knowledge (MFG5); QA accuracy (MFG6).
- **Formal structure and reported effect.** Knowledge graphs for process planning: +25 pp accuracy, +22.4 pp F1
  (MFG6).
- **Open, as the domain lists it.** Dynamic environments, physical constraints, reliability (MFG3); robustness to
  perturbation (MFG5); interpretability and reliability (MFG1, listing).
- **Surveys or positions.** Three surveys (MFG1 to MFG3). No neuro-symbolic manufacturing position was read; a
  systematic review of neuro-symbolic KG construction in manufacturing appeared only as a listing (see leads).

## 4e. Robotics

| ID | Kind | Year | Authors | Title | Venue / id | Link | Claim (from abstract) | Read |
|---|---|---|---|---|---|---|---|---|
| ROB1 | survey | 2023 | Roya Firoozi, Johnathan Tucker, Stephen Tian, Anirudha Majumdar, et al. (15) | Foundation Models in Robotics: Applications, Challenges, and the Future | arXiv 2312.07843 (IJRR 44(5), 2025 per listing) | https://arxiv.org/abs/2312.07843 | Surveys foundation models in robot perception, decision-making and control; open challenges include scarce robot data and safety guarantees. | abstract only |
| ROB2 | survey | 2024 | Vanya Cohen, Jason Xinyu Liu, Raymond Mooney, Stefanie Tellex, David Watkins | A Survey of Robotic Language Grounding: Tradeoffs between Symbols and Embeddings | arXiv 2405.13245; IJCAI 2024 Survey Track | https://arxiv.org/abs/2405.13245 | Places grounding methods on a spectrum from formal symbolic representations to high-dimensional embeddings and weighs the trade-offs. | abstract only |
| ROB3 | survey | 2025 | Marcus Tantakoun, Xiaodan Zhu, Christian Muise | LLMs as Planning Formalizers: A Survey for Leveraging Large Language Models to Construct Automated Planning Models | arXiv 2503.18971 | https://arxiv.org/abs/2503.18971 | Surveys LLMs that formalise and refine planning specifications so off-the-shelf planners can be used reliably. | abstract only |
| ROB4 | method | 2023 | Bo Liu, Yuqian Jiang, Xiaohan Zhang, Qiang Liu, et al. (7) | LLM+P: Empowering Large Language Models with Optimal Planning Proficiency | arXiv 2304.11477 | https://arxiv.org/abs/2304.11477 | Translates problems into PDDL for classical planners; finds optimal solutions for most benchmark problems, where LLMs alone fail to give even feasible plans for most. | abstract only |
| ROB5 | system | 2022 | Michael Ahn, Anthony Brohan, Noah Brown, Yevgen Chebotar, et al. (45) | Do As I Can, Not As I Say: Grounding Language in Robotic Affordances | arXiv 2204.01691 | https://arxiv.org/abs/2204.01691 | Grounds LLM plans in pretrained skills and value functions so a mobile manipulator completes long-horizon instructions. | abstract only |
| ROB6 | benchmark | 2024 | Manling Li, Shiyu Zhao, Qineng Wang, Kangrui Wang, et al. (15) | Embodied Agent Interface: Benchmarking LLMs for Embodied Decision Making | arXiv 2410.07166; NeurIPS 2024 Datasets and Benchmarks (oral) | https://arxiv.org/abs/2410.07166 | Unified interface with fine-grained error metrics beyond final success rate. (LTL goal specification, BEHAVIOR and VirtualHome: listing.) | abstract only |
| ROB7 | method | 2024 | Yi Wu, Zikang Xiong, Yiran Hu, Shreyash S. Iyengar, et al. (8) | SELP: Generating Safe and Efficient Task Plans for Robot Agents with Large Language Models | arXiv 2409.19471; ICRA 2025 | https://arxiv.org/abs/2409.19471 | Equivalence voting, constrained decoding and fine-tuning: +10.8% drone-navigation safety rate, +19.8% plan efficiency, +20.4% manipulation safety rate. | abstract only |

- **Deployed or published systems.** SayCan on a mobile manipulator (ROB5).
- **Benchmarks and ground truth.** **Rule-based and simulated**: plans checked against symbolic goals and simulators
  (ROB6); planner validity and optimality on PDDL domains (ROB4). Real-robot trials are costly and were not counted
  as a benchmark here.
- **Formal structure and reported effect.** PDDL plus classical planner: optimal plans for most problems against
  infeasible LLM plans (ROB4); temporal-logic constraints: +10.8% and +20.4% safety rates (ROB7). Cross-cutting X2
  reports that only 24.8 to 34.2% of natural-language-to-PDDL translations are semantically correct.
- **Open, as the domain lists it.** Scarce robot data, safety guarantees and uncertainty quantification, real-time
  execution (ROB1); symbols versus embeddings trade-off (ROB2); reliable formalisation (ROB3).
- **Surveys or positions.** Three surveys (ROB1 to ROB3), one of which is explicitly about symbols against
  embeddings (ROB2).

## 4f. Scientific discovery

| ID | Kind | Year | Authors | Title | Venue / id | Link | Claim (from abstract) | Read |
|---|---|---|---|---|---|---|---|---|
| SCI1 | position | 2024 | Chandan K. Reddy, Parshin Shojaee | Towards Scientific Discovery with Generative AI: Progress, Opportunities, and Challenges | arXiv 2412.11427; AAAI 2025 | https://arxiv.org/abs/2412.11427 | Integrated systems for autonomous long-term research are still lacking; calls for science-focused agents, better benchmarks and frameworks joining reasoning, theorem proving and data-driven modeling (listing). | abstract only |
| SCI2 | position · frontier | 2026 | Harshit Bisht, Vinay Kumar, Kevin Maik Jablonka, Mausam, et al. (5) | Agentic AI Scientists Are Not Built For Autonomous Scientific Discovery | arXiv 2605.08956; NeurIPS 2026 Position Paper Track | https://arxiv.org/abs/2605.08956 | Four challenges: "the McNamara fallacy" in problem selection; corpora "omit tacit procedural and failure knowledge"; post-training "compresses output diversity toward consensus"; benchmarks test "single-turn prediction accuracy" without feedback from "physical experiments". | abstract only |
| SCI3 | survey | 2025 | Tianshi Zheng, Zheye Deng, Hong Ting Tsang, Weiqi Wang, et al. (7) | From Automation to Autonomy: A Survey on Large Language Models in Scientific Discovery | arXiv 2505.13259; EMNLP 2025 Main | https://arxiv.org/abs/2505.13259 | Three-level taxonomy (Tool, Analyst, Scientist) of growing LLM autonomy in research. | abstract only |
| SCI4 | benchmark | 2024 | Ziru Chen, Shijie Chen, Yuting Ning, Qianheng Zhang, et al. (20) | ScienceAgentBench: Toward Rigorous Assessment of Language Agents for Data-Driven Scientific Discovery | arXiv 2410.05080; ICLR 2025 | https://arxiv.org/abs/2410.05080 | 102 tasks from 44 publications; best agent solves 32.4% independently, 34.3% with expert knowledge; o1-preview reaches 42.2%. (Each output a self-contained Python program: listing.) | abstract only |
| SCI5 | benchmark | 2024 | Bodhisattwa Prasad Majumder, Harshit Surana, Dhruv Agarwal, Bhavana Dalvi Mishra, et al. (10) | DiscoveryBench: Towards Data-Driven Discovery with Large Language Models | arXiv 2407.01725 | https://arxiv.org/abs/2407.01725 | 264 tasks in 6 domains plus 903 synthetic tasks; the best system scores 25%. | abstract only |
| SCI6 | benchmark | 2025 | Parshin Shojaee, Ngoc-Hieu Nguyen, Kazem Meidani, Amir Barati Farimani, et al. (6) | LLM-SRBench: A New Benchmark for Scientific Equation Discovery with Large Language Models | arXiv 2504.10415; ICML 2025 Oral | https://arxiv.org/abs/2504.10415 | 239 equation-discovery problems in four domains; the best system reaches 31.5% symbolic accuracy. (LLM-based symbolic-accuracy check with 94.6% human agreement: listing.) | abstract only |
| SCI7 | system | 2024 | Bernardino Romera-Paredes, Mohammadamin Barekatain, Alexander Novikov, Matej Balog, et al. (12) | Mathematical discoveries from program search with large language models | Nature 625 (2024) 468-475 | https://doi.org/10.1038/s41586-023-06924-6 | FunSearch pairs a pretrained LLM with a systematic evaluator; new large cap set constructions and online bin-packing heuristics that improve on widely used baselines; it searches for programs, not solutions. | abstract only |
| SCI8 | system | 2024 | Chris Lu, Cong Lu, Robert Tjarko Lange, Jakob Foerster, et al. (6) | The AI Scientist: Towards Fully Automated Open-Ended Scientific Discovery | arXiv 2408.06292 | https://arxiv.org/abs/2408.06292 | Generates ideas, code, experiments and papers for "less than $15 per paper", with an automated reviewer reported as near-human. | abstract only |

- **Deployed or published systems.** FunSearch (SCI7); The AI Scientist (SCI8).
- **Benchmarks and ground truth.** **Executable** where the output is a program or an equation: programs run against
  references (SCI4, listing), evaluator scores candidate programs (SCI7). **Model-judged** for symbolic equivalence
  (SCI6, listing) and paper review (SCI8). Hypothesis-level discovery is scored per facet (SCI5).
- **Formal structure and reported effect.** A systematic evaluator over generated programs produced results beyond
  best-known constructions (SCI7). SCI1 calls for joining theorem proving and data-driven modeling.
- **Open, as the domain lists it.** All four SCI2 challenges, with its recommendations: "scientific simulations as
  verifiers for training", "a persistent, mutable epistemic state", "a centralized preregistration repository for
  all AI-generated hypotheses", and applications driven "by scientific need rather than tool affordance". SCI1:
  benchmarks, multimodal representations, unified frameworks.
- **Surveys or positions.** Two positions (SCI1, SCI2) and one survey (SCI3); others appeared only as listings.

## 4g. Digital economy (markets, commerce, finance)

| ID | Kind | Year | Authors | Title | Venue / id | Link | Claim (from abstract) | Read |
|---|---|---|---|---|---|---|---|---|
| ECO1 | position | 2025 | David M. Rothschild, Markus Mobius, Jake M. Hofman, Eleanor W. Dillon, et al. (10) | The Agentic Economy | arXiv 2505.15799 | https://arxiv.org/abs/2505.15799 | Agents that cut communication friction between consumers and businesses could reorganise markets; the architecture of agent communication decides whether access to economic opportunity widens. | abstract only |
| ECO2 | position | 2025 | Nenad Tomasev, Matija Franklin, Joel Z. Leibo, Julian Jacobs, et al. (7) | Virtual Agent Economies | arXiv 2509.10147 | https://arxiv.org/abs/2509.10147 | "Sandbox economy" framework by origin (emergent or intentional) and separateness (permeable or impermeable); argues for deliberately designed, steerable agent markets. | abstract only |
| ECO3 | benchmark | 2025 | Gagan Bansal, Wenyue Hua, Zezhou Huang, Adam Fourney, et al. (24) | Magentic Marketplace: An Open-Source Environment for Studying Agentic Markets | arXiv 2510.25779 | https://arxiv.org/abs/2510.25779 | Simulated two-sided market: frontier models approach optimal welfare only under ideal search; first-proposal bias gives response speed a 10 to 30x advantage over quality. | abstract only |
| ECO4 | benchmark · frontier | 2026 | Seth Karten, Cameron Crow, Chi Jin | Agent Bazaar: Enabling Economic Alignment in Multi-Agent Marketplaces | arXiv 2605.17698 | https://arxiv.org/abs/2605.17698 | Models largely fail to self-regulate in a simulated marketplace; a 9B model trained with REINFORCE++ outperforms all evaluated frontier and open-weight models. | abstract only |
| ECO5 | benchmark | 2022 | Shunyu Yao, Howard Chen, John Yang, Karthik Narasimhan | WebShop: Towards Scalable Real-World Web Interaction with Grounded Language Agents | arXiv 2207.01206 | https://arxiv.org/abs/2207.01206 | Simulated e-commerce site with 1.18 million products; best agent 29% task success, against 9.6% for rule-based heuristics and 59% for human experts. | abstract only |
| ECO6 | benchmark | 2025 | Antoine Bigeard, Langston Nashold, Rayan Krishnan, Shirley Wu | Finance Agent Benchmark: Benchmarking LLMs on Real-world Financial Research Tasks | arXiv 2508.00828 | https://arxiv.org/abs/2508.00828 | 537 expert-written questions over SEC filings; best model (o3) 46.8% at $3.79 per query. (Graded by an LLM judge with rubrics: secondary listing.) | abstract only |
| ECO7 | survey | 2024 | Yuqi Nie, Yaxuan Kong, Xiaowen Dong, John M. Mulvey, et al. (7) | A Survey of Large Language Models for Financial Applications: Progress, Prospects and Challenges | arXiv 2406.11903 | https://arxiv.org/abs/2406.11903 | Organises LLM applications across financial tasks and outlines challenges and opportunities. | abstract only |
| ECO8 | method | 2024 | Ye Liu, Yue Xue, Daoyuan Wu, Yuqiang Sun, et al. (7) | PropertyGPT: LLM-driven Formal Verification of Smart Contracts through Retrieval-Augmented Property Generation | arXiv 2405.02580; NDSS 2025 | https://arxiv.org/abs/2405.02580 | Retrieved human-written properties guide an LLM to write new ones that a prover checks: 80% recall against ground truth, 26 of 37 CVEs or attacks detected, 12 zero-days, $8,256 in bug bounties. | abstract only |

- **Deployed or published systems.** Open simulators (ECO3); PropertyGPT applied to live contracts with bug bounties
  (ECO8).
- **Benchmarks and ground truth.** **Simulated** markets scored by welfare (ECO3, ECO4) and a simulated shop scored by
  task success (ECO5); **model-judged** rubric grading for finance research (ECO6, secondary listing); **rule-based**
  prover checks for smart contracts (ECO8).
- **Formal structure and reported effect.** Formal properties plus a prover: 80% recall and 12 zero-days (ECO8). No
  ontology or rule result for market agents was found.
- **Open, as the domain lists it.** Who controls agent communication and access (ECO1); permeability and steerability
  of agent economies (ECO2); manipulation, speed bias and scale effects (ECO3); economic alignment (ECO4); finance
  accuracy and cost (ECO6).
- **Surveys or positions.** Two positions (ECO1, ECO2) and a finance survey (ECO7). No survey on neuro-symbolic
  methods in the digital economy was found.

## 4h. Computational humour

| ID | Kind | Year | Authors | Title | Venue / id | Link | Claim (from abstract) | Read |
|---|---|---|---|---|---|---|---|---|
| HUM1 | survey | 2025 | Tyler Loakman, William Thorne, Chenghua Lin | Who's Laughing Now? An Overview of Computational Humour Generation and Explanation | arXiv 2509.21175; INLG 2025 | https://arxiv.org/abs/2509.21175 | Humour generation and explanation beyond puns "remains sparse"; models "continue to fall short of human capabilities"; future directions account for "the subjective and ethically ambiguous nature of humour". | abstract only |
| HUM2 | survey · frontier | 2026 | Tuo Liang, Zhe Hu, Disheng Liu, Jing Li, Yu Yin | Computational Humor with Multimodal LLMs: Methods, Datasets, Evaluation, and Challenges | arXiv 2607.19011 | https://arxiv.org/abs/2607.19011 | Covers visual humour in memes, cartoons and comics; names evaluation shortcuts and limited cultural coverage as barriers. | abstract only |
| HUM3 | benchmark | 2022 | Jack Hessel, Ana Marasović, Jena D. Hwang, Lillian Lee, et al. (8) | Do Androids Laugh at Electric Sheep? Humor "Understanding" Benchmarks from The New Yorker Caption Contest | arXiv 2209.06293; ACL 2023 | https://arxiv.org/abs/2209.06293 | Three tasks (matching, quality ranking, explanation); the best multimodal models trail humans by 30 accuracy points on matching. | abstract only |
| HUM4 | benchmark | 2024 | Jifan Zhang, Lalit Jain, Yang Guo, Jiayi Chen, et al. (12) | Humor in AI: Massive Scale Crowd-Sourced Preferences and Benchmarks for Cartoon Captioning | arXiv 2406.10522 | https://arxiv.org/abs/2406.10522 | "over 250 million human ratings on more than 2.2 million captions"; GPT-4 and Claude underperform top human contestants. | abstract only |
| HUM5 | benchmark | 2023 | Sophie Jentzsch, Kristian Kersting | ChatGPT is fun, but it is not funny! Humor is still challenging Large Language Models | arXiv 2306.04563; WASSA 2023 | https://arxiv.org/abs/2306.04563 | Over 90% of 1,008 generated jokes were the same 25 jokes; the model explains valid jokes but also invents explanations for invalid ones. | abstract only |
| HUM6 | method | 2024 | Zachary Horvitz, Jingru Chen, Rahul Aditya, Harshvardhan Srivastava, et al. (7) | Getting Serious about Humor: Crafting Humor Datasets with Unfunny Large Language Models | arXiv 2403.00794 | https://arxiv.org/abs/2403.00794 | LLMs edit jokes into unfunny versions to build humour-detection data. | abstract only |
| HUM7 | foundation | 1994 | Kim Binsted, Graeme Ritchie | An implemented model of punning riddles | arXiv cmp-lg/9406022; AAAI-94 | https://arxiv.org/abs/cmp-lg/9406022 | JAPE generates punning riddles from lexical entries; output is recognisably joke-like, some jokes weak. | abstract only |
| HUM8 | system | 2008 | Ruli Manurung, Graeme Ritchie, Helen Pain, Annalu Waller, Dave O'Mara, Rolf Black | The construction of a pun generator for language skills development | Applied Artificial Intelligence 22(9); DOI 10.1080/08839510802295962 | https://doi.org/10.1080/08839510802295962 | STANDUP, a pun-riddle generator for children with complex communication needs, built on JAPE's mechanisms and tested with real users (listing). | listing only |
| HUM9 | method | 2019 | He He, Nanyun Peng, Percy Liang | Pun Generation with Surprise | arXiv 1904.06828; NAACL 2019 | https://arxiv.org/abs/1904.06828 | A local-global surprisal principle yields a retrieve-and-edit generator with 31% successful puns, triple a neural baseline. | abstract only |

- **Deployed or published systems.** STANDUP for children with communication disabilities (HUM8, listing).
- **Benchmarks and ground truth.** **Expert- or crowd-judged**: human ratings at scale (HUM4); contest-derived labels
  for matching and ranking (HUM3); manual analysis of generated jokes (HUM5).
- **Formal structure and reported effect.** Symbolic lexicon-driven riddle generation (HUM7, HUM8); a formal
  surprisal principle triples a neural baseline's pun success (HUM9).
- **Open, as the domain lists it.** Humour beyond puns, the human gap, subjectivity and ethics (HUM1); evaluation
  shortcuts and cultural coverage (HUM2).
- **Surveys or positions.** Two surveys (HUM1, HUM2). No position paper on neuro-symbolic or agentic humour was found.

---

## Cross-cutting sources

| ID | Kind | Year | Authors | Title | Venue / id | Link | Claim (from abstract) | Read |
|---|---|---|---|---|---|---|---|---|
| X1 | survey | 2025 | Brandon C. Colelough, William Regli | Neuro-Symbolic AI in 2024: A Systematic Review | arXiv 2501.05435 | https://arxiv.org/abs/2501.05435 | 167 of 1,428 papers (2020 to 2024, codebase required): learning and inference 63%, knowledge representation 44%, logic and reasoning 35%, explainability and trustworthiness 28%, meta-cognition 5%. | abstract only |
| X2 | survey · frontier | 2026 | Pierre Dantas, Lucas Cordeiro, Ehsan Nowroozi, Norbert Tihanyi | Toward Safe LLM Agents: A Survey of Specification, Verification, and Enforcement | arXiv 2608.14590 (under review at ACM CSUR) | https://arxiv.org/abs/2608.14590 | PRISMA review of 38 studies: specification is the bottleneck; only 24.8 to 34.2% of natural-language-to-PDDL translations are semantically correct; runtime monitoring cut unsafe actions by 65.37% in one household-agent study. | abstract only |

---

## Ranking: how cheaply an answer can be verified

From executable to soft. Each line cites the source that shows it.

| Rank | Domain | Dominant ground truth | Evidence (one line) |
|---|---|---|---|
| 1 | Data science and analytics | Executable | DABstep uses "a factoid-style answer format with automatic correctness checks" (DS6). |
| 2 | Cloud and software operations | Simulated with known injected faults; executable environments | AIOpsLab "deploys microservice cloud environments, injects faults" (OPS4); OpenRCA labels 335 failures (OPS6). |
| 3 | Scientific discovery (programs, equations) | Executable evaluator; model-judged for equivalence | FunSearch pairs the LLM with a systematic evaluator (SCI7); open hypotheses are scored per facet (SCI5), so this rank holds only for program or equation outputs. |
| 4 | Robotics (task planning) | Rule-based planners and simulators | PDDL plans solved and checked by classical planners (ROB4); real-robot outcomes are not cheap (ROB1). |
| 5 | Agentic enterprises | Rule-based state checks with simulated users | τ-bench "compares the database state at the end of a conversation with the annotated goal state" (ENT6). |
| 6 | Law | Rule-based for statutory computation; expert-judged for research | SARA cases computed by a logic engine (LAW6); hallucination rates graded by people (LAW5). |
| 7 | Manufacturing | Simulated environment; multiple-choice keys | AssetOpsBench's automated evaluation (MFG4); FailureSensorIQ multiple choice (MFG5); plant outcomes unchecked. |
| 8 | Digital economy | Mixed: prover, simulated welfare, model-judged | Prover-checked properties (ECO8); market welfare in simulation (ECO3); finance answers graded by rubric (ECO6, secondary listing). |
| 9 | Healthcare | Simulated EHR; physician rubrics and ratings | MedAgentBench in a FHIR environment (MED3); HealthBench rubrics from 262 physicians (MED5). |
| 10 | Education | Expert-judged | MRBench gold annotations on eight pedagogical dimensions (EDU4); learning gains not measured in the sources read. |
| 11 | Computational humour | Crowd- and expert-judged preference | 250 million human ratings (HUM4); HUM1 stresses "the subjective and ethically ambiguous nature of humour". |

## Domains that share structure

We record the overlaps the sources show; we have not tested any of them.

- **Natural language translated into a formal object that a symbolic engine checks or solves.** SQL or a knowledge
  graph query (DS7, DS12, DS13), Prolog for statutes (LAW6, LAW7), statute-as-code (LAW8), PDDL (ROB3, ROB4),
  temporal logic (ROB6, ROB7), smart-contract properties (ECO8), programs scored by an evaluator (SCI7). X2 names the
  translation step as the bottleneck (24.8 to 34.2% semantic correctness for PDDL).
- **Rule-governed decisions.** Tax statutes (LAW6 to LAW8), enterprise policies and process models (ENT1, ENT6,
  ENT10), safety constraints on robot plans (ROB7), contract properties (ECO8), pedagogical mastery rules (EDU6).
- **Entity-heavy relational data with a schema.** Enterprise databases and data lakes (DS7, DS8, DS12), service and
  program dependency graphs (OPS10, OPS11), EHR resources and medical ontologies (MED3, MED7 to MED9), assets,
  sensors and failure modes (MFG4 to MFG6), SEC filings (ECO6).
- **Executable or simulated worlds that create ground truth by construction.** Fault injection (OPS4, OPS7),
  simulated companies and platforms (ENT7, ENT8), simulated users (ENT6), patients and EHRs (MED3, MED4), IoT
  (MFG4), markets and shops (ECO3 to ECO5), embodied simulators (ROB6).
- **Outcomes that only people can judge.** Clinical dialogue (MED5, MED6), tutoring quality (EDU4, EDU5), humour
  (HUM3 to HUM5).
- **Where a formal-structure effect was reported with a number** in the abstracts read: data analytics (DS12, DS13),
  operations (OPS10, OPS11), education (EDU6), manufacturing (MFG6), robotics (ROB4, ROB7, X2), digital economy
  (ECO8), humour (HUM9). Directional only, no number: law (LAW6, LAW7), healthcare (MED8). Not found: enterprise
  processes beyond the SQL and knowledge-graph results.

---

## Open problems named by position papers and surveys (one line each)

- OPS1: "the lack of standardized frameworks for building, evaluating, and improving AIOps agents".
- ENT1: agents need "framed autonomy, explainability, conversational actionability, and self-modification".
- DS2: "business understanding, deployment, and monitoring" neglected; "over 90% lack explicit trust and safety mechanisms".
- LAW1: "hallucination, outdated information, and verifiability".
- LAW2: each technique (RAG, multi-agent, neuro-symbolic) covers a narrow part of legal reasoning.
- MED1: hallucination, multimodal integration, implementation barriers, ethics.
- MFG3: "dynamic environments, complex physical constraints, and stringent reliability requirements".
- ROB1: scarce robot data, safety guarantees, real-time execution.
- SCI2: "the McNamara fallacy"; missing "tacit procedural and failure knowledge"; diversity compressed "toward consensus"; benchmarks of "single-turn prediction accuracy".
- ECO2: the risk of an accidental, permeable "sandbox economy".
- HUM1: generation and explanation beyond puns "remains sparse".
- X1: explainability, trustworthiness and meta-cognition (5%) under-explored in neuro-symbolic AI.

## Leads not located or not accessed

- **Full texts.** None was read. Details that live only in full texts were not checked: Spider 2.0's grading method,
  TheAgentCompany's checkpoints, AIOpsLab's fault types, MFG3's five challenges and five levels, MedAgentBench's
  success checks, DR.KNOWS's effect sizes.
- **Pages that refused the fetch.** Nature's FunSearch page redirected to a login (we used the Europe PMC record);
  PubMed Central served a browser check; the Dundee STANDUP pages returned 403, so HUM8 is a Crossref listing; JMIR AI
  returned an empty page for DR.KNOWS; the Semantic Scholar API returned 429.
- **Seen only as listings, not recorded as items.** A systematic review of neuro-symbolic AI and LLMs for knowledge
  graph construction in manufacturing (Schmidt, Rincon-Yanez, Kharlamov, Paschke, 2026); a CEUR-WS paper on
  neuro-symbolic agents for industrial recipe synthesis; ORNL survey ORNL/TM-2025/4188 on RAG and knowledge graphs in
  manufacturing; the scientific-agent surveys arXiv 2503.24047, 2508.14111, 2503.08979, 2510.09901; enterprise
  benchmarks arXiv 2609.37658 (EnterpriseBench; abstract seen but not tabled), 2610.02122, 2610.32004, 2611.22262;
  finance benchmarks arXiv 2508.14052, 2603.04403, 2512.02230; RCA papers arXiv 2605.15611, 2608.08968, 2506.02490;
  the automatic humour detection survey by Ajayi and Mitra.
- **Not found in this pass.** A survey or position on neuro-symbolic methods specifically for data science agents,
  AIOps, the digital economy or computational humour; deployment case studies with measured outcomes for enterprise,
  clinical, manufacturing or educational agents; classic intelligent tutoring systems (not searched).
