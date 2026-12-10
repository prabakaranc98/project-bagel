# Field study 02: ontologies, knowledge graphs and knowledge representation in the LLM era

Scouted 2026-12-10 with the built-in web search and web fetch only. This is a map of the field as it
stands. It is not framed around any product of ours.

**How to read this record**

- **Read status** uses our five levels: read in full, read in part, abstract only, listing only, from
  memory. "Abstract only" means we opened the abstract page (arXiv, publisher, proceedings or the
  authors' page). "Listing only" means we saw a search listing or a catalogue record, not the abstract.
- **Claims** come from the abstract or the page itself. Text in quotation marks came back through a
  fetch tool that summarises pages, so every quote should be checked against the source by the
  citation verifier before it goes on a slide or in a paper.
- **Kind:** foundation, position, survey, method, system, benchmark. Items dated 2025 or 2026 are also
  marked *frontier*.
- **Size:** 45 sources. That is above the 25–40 we aimed for, because the brief covers seven
  subtopics. Another 20 sources we saw but left out are listed at the end.
- Nothing here has been checked by a person yet. Every item is *unverified* until it has been read.

## Sources

| # | Kind | Date | Authors | Title | Venue or ID | Link | Claim (from abstract or page) | Read status |
|---|---|---|---|---|---|---|---|---|
| 1 | foundation | 2001-05 | T. Berners-Lee, J. Hendler, O. Lassila | The Semantic Web | Scientific American, May 2001 | [hosted copy](https://www.cs.cmu.edu/~fgandon/lecture/licence_travaux_etude2002/TheSemanticWeb/) | The Semantic Web is "an extension of the current one, in which information is given well-defined meaning". It describes ontologies, inference rules and software agents that act for users. | read in part (a university-hosted copy, not the publisher's) |
| 2 | foundation | 1993 | T. R. Gruber | A Translation Approach to Portable Ontology Specifications | Knowledge Acquisition 5(2):199–220 | [author page](https://tomgruber.org/writing/ontolingua-kaj-1993/) | Defines an ontology as "a specification of a representational vocabulary for a shared domain of discourse", and presents Ontolingua for writing definitions that carry across representation systems. | abstract only |
| 3 | foundation | 1989 | S. Ceri, G. Gottlob, L. Tanca | What You Always Wanted to Know About Datalog (And Never Dared to Ask) | IEEE TKDE 1(1):146–166, DOI 10.1109/69.43410 | [Oxford record](https://www.cs.ox.ac.uk/publications/publication302-abstract.html) | According to the search listing, the paper covers the syntax and semantics of Datalog, its use to query relational databases, and optimisation methods for evaluating it. | listing only |
| 4 | foundation | 2012-12-11 | W3C OWL Working Group | OWL 2 Web Ontology Language Document Overview (Second Edition) | W3C Recommendation | [w3.org](https://www.w3.org/TR/owl2-overview/) | OWL 2 has two semantics, Direct and RDF-Based, and three profiles. EL allows "polynomial time algorithms for all the standard reasoning tasks". QL answers conjunctive queries "in LogSpace". RL allows "polynomial time reasoning algorithms". | read in part |
| 5 | foundation | 2017-07-20 | H. Knublauch, D. Kontokostas (eds.) | Shapes Constraint Language (SHACL) | W3C Recommendation | [w3.org](https://www.w3.org/TR/shacl/) | SHACL is "a language for validating RDF graphs" against conditions expressed as shapes. "SHACL uses the RDF and RDFS vocabularies, but full RDFS inferencing is not required." A SHACL 1.2 Core Working Draft dated 2026-12-04 also exists ([w3.org](https://www.w3.org/TR/shacl12-core/)); we saw only its status. | read in part (the first ~100k characters) |
| 6 | foundation | 2013-04-30 | T. Lebo, S. Sahoo, D. McGuinness (eds.) | PROV-O: The PROV Ontology | W3C Recommendation | [w3.org](https://www.w3.org/TR/prov-o/) | PROV-O "expresses the PROV Data Model using the OWL2 Web Ontology Language". It gives classes, properties and restrictions for exchanging provenance between systems. | abstract only |
| 7 | foundation | 2010-11 | H. Halpin, P. J. Hayes, J. P. McCusker, D. L. McGuinness, H. S. Thompson | When owl:sameAs isn't the Same: An Analysis of Identity in Linked Data | ISWC 2010, LNCS 6496:305–320 | [ISWC archive](https://files.ifi.uzh.ch/ddis/iswc_archive/iswc/ab/2010/iswc2010.semanticweb.org/accepted-papers/261.html) | owl:sameAs "can be viewed as encoding only one point on a scale of similarity", a point that is often too strong for how it is used. The paper proposes alternatives and tests a sample of sameAs links. | abstract only |
| 8 | foundation | 2015-01 | P. F. Patel-Schneider | Using Description Logics for RDF Constraint Checking and Closed-World Recognition | AAAI 2015; arXiv 1411.4156 | [arXiv](https://arxiv.org/abs/1411.4156) | "RDF and Description Logics work in an open-world setting where absence of information is not information about absence." Read under a closed-world interpretation, DL axioms support constraint checking, and that checking can be done as SPARQL querying. | abstract only |
| 9 | system | 2018-07-23 | L. Bellomarini, G. Gottlob, E. Sallinger | The Vadalog System: Datalog-based Reasoning for Knowledge Graphs | PVLDB 11(9):975–987; arXiv 1807.08709 | [arXiv](https://arxiv.org/abs/1807.08709) | Warded Datalog+/- "captures PTIME complexity while allowing ontological reasoning". Vadalog is the first implementation of it. | abstract only |
| 10 | foundation | 2019-09-03 | F. Petroni, T. Rocktäschel, P. Lewis, A. Bakhtin, Y. Wu, A. H. Miller, S. Riedel | Language Models as Knowledge Bases? | EMNLP 2019; arXiv 1909.01066 | [arXiv](https://arxiv.org/abs/1909.01066) | Without fine-tuning, BERT holds relational knowledge that competes with traditional NLP methods. "Certain types of factual knowledge are learned much more readily than others." | abstract only |
| 11 | position | 2020 (accepted 2019) | A. Hogan | The Semantic Web: Two Decades On | Semantic Web 11(1):169–185, DOI 10.3233/SW-190387 | [SWJ](https://semantic-web-journal.net/content/semantic-web-two-decades-0) | Weighs ten outside criticisms and reports a community questionnaire. The success stories respondents named are schema.org, knowledge graphs, Wikidata, DBpedia and biomedical ontologies. The criticisms judged valid are a lack of usable tools, a lack of incentives, poor robustness to unreliable publishers, and verbose standards. | read in part (the criticism headings and the Discussion section) |
| 12 | position | 2021-02 | P. Hitzler | A Review of the Semantic Web Field | CACM 64(2):76–83, DOI 10.1145/3397512 | [author version](https://par.nsf.gov/servlets/purl/10292869) | Divides the field into three phases: ontologies, Linked Data, then knowledge graphs. Shallow schemas held back reuse of Linked Data. On industrial knowledge graphs, there is "no published formal evaluation of their benefits". The field most needs "consolidation". | read in part (the author's preprint) |
| 13 | position | 2019-08 | N. Noy, Y. Gao, A. Jain, A. Narayanan, A. Patterson, J. Taylor | Industry-scale Knowledge Graphs: Lessons and Challenges | CACM 62(8):36–43, DOI 10.1145/3331166 | [Google Research](https://research.google/pubs/industry-scale-knowledge-graphs-lessons-and-challenges/) | Compares the knowledge graphs at Microsoft (Bing), Google, Facebook, eBay and IBM: how their requirements differ and which challenges they share at scale. Expanded from an ISWC 2018 panel. | abstract only (the full text returned 403) |
| 14 | position | 2023 | P. Groth, E. Simperl, M. van Erp, D. Vrandečić (eds.) | Knowledge Graphs and their Role in the Knowledge Engineering of the 21st Century (Dagstuhl Seminar 22372) | Dagstuhl Reports 12(9):60–120, DOI 10.4230/DagRep.12.9.60 | [DROPS](https://drops.dagstuhl.de/entities/document/10.4230/DagRep.12.9.60) | Names research challenges across the knowledge engineering life cycle. It calls for "a sustained effort to update and upgrade classical ontology engineering methodologies" and has a breakout on integrating language models with structured data. | read in part (about the first half) |
| 15 | position | 2023-08-11 | J. Z. Pan, S. Razniewski, J.-C. Kalo, S. Singhania, J. Chen, S. Dietze, H. Jabeen, J. Omeliyanenko, W. Zhang, M. Lissandrini, R. Biswas, G. de Melo, A. Bonifati, E. Vakaj, M. Dragoni, D. Graux | Large Language Models and Knowledge Graphs: Opportunities and Challenges | arXiv 2308.06374 (journal venue from memory: TGDK 2023; not checked) | [arXiv](https://arxiv.org/abs/2308.06374) | LLMs move the field toward a "hybrid representation of both explicit knowledge and parametric knowledge". The paper sets out the points of debate between LLMs and KGs, then research topics and challenges. | read in part (HTML) |
| 16 | position | 2023-10-01 | B. P. Allen, L. Stork, P. Groth | Knowledge Engineering using Large Language Models | arXiv 2310.00637; accepted in TGDK per the arXiv comments | [arXiv](https://arxiv.org/abs/2310.00637) | Sees two directions: "creating hybrid neuro-symbolic knowledge systems" and "enabling knowledge engineering in natural language". Poses open research questions on methodology, architecture and evaluation. | read in part (HTML) |
| 17 | position | 2024 | F. Neuhaus, J. Hastings | The Illusionary Goal of Automating Ontology Development – with or without Large Language Models | FOIS 2024, extended abstract (CEUR) | [PDF](https://utwente.nl/en/eemcs/fois2024/resources/papers/hastings-the-illusionary-goal-of-automating-ontology-development.pdf) | Fully automating ontology development "is based on a misunderstanding of what ontology engineers actually do, namely creating a consensual view on the domain". LLMs "cannot replace an open, participatory, and transparent ontology development process." | read in part (most of the two-page abstract) |
| 18 | position | 2024-11-14 | C. Shimizu, P. Hitzler | Accelerating Knowledge Graph and Ontology Engineering with Large Language Models | arXiv 2411.09601 | [arXiv](https://arxiv.org/abs/2411.09601) | LLMs "bear the promise of significant acceleration" of ontology modelling, extension, modification, population, alignment and entity disambiguation. "Modular approaches to ontologies will be of central importance." | abstract only |
| 19 | position, *frontier* | 2025-01-12 | A. Hogan, X. L. Dong, D. Vrandečić, G. Weikum | Large Language Models, Knowledge Graphs and Search Engines: A Crossroads for Answering Users' Questions | arXiv 2501.06699 | [arXiv](https://arxiv.org/abs/2501.06699) | Builds a taxonomy of user information needs and uses it to set out the strengths, weaknesses and synergies of LLMs, KGs and search engines, then derives a research roadmap. "There remain many open questions regarding how best to address the diverse information needs of users." | read in part (HTML, the first ~100k characters) |
| 20 | position, *frontier* | 2026-01-14 | K. Han, Y. Lai | From Symbolic to Natural-Language Relations: Rethinking Knowledge Graph Construction in the Era of Large Language Models | arXiv 2601.09069 | [arXiv](https://arxiv.org/abs/2601.09069) | A position paper. It advocates "moving from symbolic to natural-language relation descriptions" through hybrid design principles that "preserve a minimal structural backbone". | abstract only |
| 21 | position | 2023-01-10 | K. Suri, A. Singh, P. Mishra, S. S. Rout, R. Sabapathy | Language Models sounds the Death Knell of Knowledge Graphs | arXiv 2301.03980 (5 pages) | [arXiv](https://arxiv.org/abs/2301.03980) | In the healthcare domain, "language models provide the same functionality as knowledge graphs, thereby making knowledge graphs redundant." | abstract only |
| 22 | survey | 2023-06-14 (v3 2024-01-25) | S. Pan, L. Luo, Y. Wang, C. Chen, J. Wang, X. Wu | Unifying Large Language Models and Knowledge Graphs: A Roadmap | IEEE TKDE 2024, DOI 10.1109/TKDE.2024.3352100; arXiv 2306.08302 | [arXiv](https://arxiv.org/abs/2306.08302) | LLMs "often fall short of capturing and accessing factual knowledge", while "KGs are difficult to construct and evolving by nature". The roadmap has three frameworks: KG-enhanced LLMs, LLM-augmented KGs, and synergized LLMs + KGs. | abstract only |
| 23 | survey | 2021 (arXiv 2020-03-04) | A. Hogan, E. Blomqvist, M. Cochez, C. d'Amato, G. de Melo, C. Gutierrez, et al. (18 authors) | Knowledge Graphs | ACM CSUR 54(4):71, DOI 10.1145/3447772; arXiv 2003.02320 | [arXiv](https://arxiv.org/abs/2003.02320) | A comprehensive introduction to knowledge graphs: data models, query languages, schema, identity, knowledge creation and quality, and open and enterprise knowledge graphs, with future directions. | abstract only |
| 24 | survey | 2024-08-15 (v2 2024-09-10) | B. Peng, Y. Zhu, Y. Liu, X. Bo, H. Shi, C. Hong, Y. Zhang, S. Tang | Graph Retrieval-Augmented Generation: A Survey | arXiv 2408.08921 | [arXiv](https://arxiv.org/abs/2408.08921) | Formalises GraphRAG as graph-based indexing, graph-guided retrieval and graph-enhanced generation. GraphRAG "leverages structural information across entities". | abstract only |
| 25 | survey | 2023-12-19 | A. Polleres, R. Pernisch, A. Bonifati, et al. (14 authors) | How Does Knowledge Evolve in Open Knowledge Graphs? | TGDK 1(1):11:1–11:59, DOI 10.4230/TGDK.1.1.11 | [DROPS](https://drops.dagstuhl.de/entities/document/10.4230/TGDK.1.1.11) | Covers the dimensions along which open, collaborative KGs evolve, how observable that evolution is, metrics for it, and "current limitations" of methods for storing and processing evolving KGs. | abstract only |
| 26 | survey, *frontier* | 2026-11-04 | H. Liu, Y. Chen, Z. Qiu, Y. Zhang, J. Zhong, W. Wang, Y. Li, T. Wang | Graph-Mediated Large Language Model Systems in the Agentic Era: Reasoning, Knowledge, Retrieval, Execution, and Coordination | arXiv 2611.05953 | [arXiv](https://arxiv.org/abs/2611.05953) | Proposes a role–locus taxonomy at the level of operations. It separates gains on local metrics from gains on downstream tasks and gives a basis for "assessing when graph mechanisms are useful". | abstract only |
| 27 | method, *frontier* | 2025-03-07 | A. S. Lippolis, M. J. Saeedizade, R. Keskisärkkä, S. Zuppiroli, M. Ceriani, A. Gangemi, E. Blomqvist, A. G. Nuzzolese | Ontology Generation using Large Language Models | arXiv 2503.05388 (a search listing gives Springer LNCS, DOI 10.1007/978-3-031-94575-5_18; venue not confirmed) | [arXiv](https://arxiv.org/abs/2503.05388) | Uses the Memoryless CQbyCQ and Ontogenia prompting methods on user stories and competency questions. o1-preview with Ontogenia "produces ontologies of sufficient quality to meet the requirements of ontology engineers", but there are "common mistakes and variability of result quality". | abstract only |
| 28 | method, *frontier* | 2025-08-11 (v2 2026-02-15) | S. Lushnei, D. Shumskyi, S. Shykula, E. Jimenez-Ruiz, A. d'Avila Garcez | Large Language Models as Oracles for Ontology Alignment | EACL 2026 (per arXiv comments); arXiv 2508.08500 | [arXiv](https://arxiv.org/abs/2508.08500) | LLMs check only the correspondences with high uncertainty. The approach did well in OAEI 2025 and ranked second overall in the bio-ML track. | abstract only |
| 29 | method | 2024-04-24 (v2 2025-02-19) | D. Edge, H. Trinh, N. Cheng, J. Bradley, A. Chao, A. Mody, S. Truitt, D. Metropolitansky, R. O. Ness, J. Larson | From Local to Global: A Graph RAG Approach to Query-Focused Summarization | arXiv 2404.16130 | [arXiv](https://arxiv.org/abs/2404.16130) | An LLM builds a graph index so the system can answer "global sensemaking questions". It reports "substantial improvements" over conventional RAG in how comprehensive and diverse the answers are. | abstract only |
| 30 | method | 2023-07-15 (v6 2024-03-24) | J. Sun, C. Xu, L. Tang, S. Wang, C. Lin, Y. Gong, L. M. Ni, H.-Y. Shum, J. Guo | Think-on-Graph: Deep and Responsible Reasoning of Large Language Model on Knowledge Graph | ICLR 2024; arXiv 2307.07697 | [arXiv](https://arxiv.org/abs/2307.07697) | The LLM acts as an agent that runs beam search over a KG, step by step, to find reasoning paths. It reaches the best results on 6 of 9 datasets, most of whose previous best methods needed extra training. | abstract only |
| 31 | method | 2024-05-20 | D. Allemang, J. Sequeda | Increasing the LLM Accuracy for Question Answering: Ontologies to the Rescue! | arXiv 2405.11706 | [arXiv](https://arxiv.org/abs/2405.11706) | An ontology-based check on generated SPARQL, followed by an LLM repair step, raises accuracy on the authors' enterprise benchmark to 72%, including 8% "I don't know" answers. The error rate is 20%. | abstract only |
| 32 | method | 2023-07-24 (TACL 2024) | R. Cohen, E. Biran, O. Yoran, A. Globerson, M. Geva | Evaluating the Ripple Effects of Knowledge Editing in Language Models | TACL 2024; arXiv 2307.12976 | [arXiv](https://arxiv.org/abs/2307.12976) | Current editing methods "fail to introduce consistent changes in the model's knowledge". A simple in-context editing baseline scores best on the authors' benchmark. | abstract only |
| 33 | system | page read 2026-12-10 | Palantir | Ontology overview; Core concepts (Foundry documentation) | vendor documentation | [overview](https://www.palantir.com/docs/foundry/ontology/overview/), [core concepts](https://www.palantir.com/docs/foundry/ontology/core-concepts) | The Ontology is "an operational layer for the organization" and often serves as "a digital twin of the organization". An object type is "the schema definition of a real-world entity or event". An action type defines a set of edits to objects, property values and links "that a user can take at once". There are also link types, functions and interfaces. | read in part |
| 34 | system, *frontier* | page updated 2026-10-16 | Microsoft | What Is Ontology (Preview)? (Fabric IQ) | Microsoft Learn | [learn.microsoft.com](https://learn.microsoft.com/en-us/fabric/iq/ontology/overview) | The ontology is "a shared, machine-understandable representation of your business". It has entity types, properties and relationships, metrics carried over from DAX measures, rules written in natural language, and bindings to live sources ("a virtual semantic and context layer"). Graph is an optional execution layer. It can import RDF, Turtle and OWL, keeps named versions, and has an ontology agent that proposes changes for review before they are applied. In preview. | read in full |
| 35 | system, *frontier* | page updated 2026-11-09 | Databricks | Unity Catalog business semantics | Databricks documentation | [docs.databricks.com](https://docs.databricks.com/aws/en/business-semantics) | "A collection of tools to help you define standard business metrics, terms, and organizational structures": metric views ("Reusable SQL objects that define and govern business KPIs"), domains, pages, wikis (Beta), certification, and "Genie Ontology (modeled knowledge)". | read in part |
| 36 | system, *frontier* | 2026 (the page says "The OSI specification is live" on 2026-04-28 and dates acceptance into the Apache Incubator to 2026-07-10) | Apache Ossie (incubating; formerly Open Semantic Interchange) | Apache Ossie | project site | [ossie.apache.org](https://ossie.apache.org/) | "An industry-wide specification effort to standardize how we exchange semantic metadata." A semantic model holds datasets, fields, metrics and relationships ("Foreign key constraints connecting datasets"). | read in part |
| 37 | system, *frontier* | 2025-01-20 | P. Rasmussen, P. Paliychuk, T. Beauvais, J. Ryan, D. Chalef | Zep: A Temporal Knowledge Graph Architecture for Agent Memory | arXiv 2501.13956 | [arXiv](https://arxiv.org/abs/2501.13956) | Graphiti is "a temporally-aware knowledge graph engine" that keeps historical relationships. It reports 94.8% against 93.4% (MemGPT) on Deep Memory Retrieval, and on LongMemEval up to 18.5% higher accuracy with 90% lower latency. The authors are from the vendor. | abstract only |
| 38 | system (standard), *frontier* | Candidate Recommendation Draft, 2026-11-16 | O. Hartig, P.-A. Champin, A. Seaborne, G. Kellogg (eds.) | RDF 1.2 Concepts and Abstract Data Model | W3C Candidate Recommendation Draft | [w3.org](https://www.w3.org/TR/rdf12-concepts/) | "A triple term is an RDF triple used as an RDF term within another triple." Triple terms let a graph make statements about statements that are not asserted. | read in part |
| 39 | benchmark | 2023-11-13 | J. Sequeda, D. Allemang, B. Jacob | A Benchmark to Understand the Role of Knowledge Graphs on Large Language Model's Accuracy for Question Answering on Enterprise SQL Databases | arXiv 2311.07509 | [arXiv](https://arxiv.org/abs/2311.07509) | GPT-4 with zero-shot prompts reaches 16% accuracy directly on SQL databases and 54% when the questions are posed over a knowledge graph of the same data. | abstract only |
| 40 | benchmark | 2023-08-20 (v2 2024-04-03) | K. Sun, Y. E. Xu, H. Zha, Y. Liu, X. L. Dong | Head-to-Tail: How Knowledgeable are Large Language Models (LLMs)? A.K.A. Will LLMs Replace Knowledge Graphs? | NAACL 2024; arXiv 2308.10168 | [arXiv](https://arxiv.org/abs/2308.10168) | Uses 18K question-answer pairs on head, torso and tail facts to test 14 LLMs. They are "still far from being perfect", "especially for facts of torso-to-tail entities". | abstract only |
| 41 | benchmark, *frontier* | 2025-02-17 (v4 2026-11-07) | H. Han, L. Ma, Y. Wang, H. Shomer, Y. Lei, Z. Qi, K. Guo, Z. Hua, B. Long, H. Liu, C. C. Aggarwal, J. Tang | RAG vs. GraphRAG: A Systematic Evaluation and Key Insights | arXiv 2502.11371 | [arXiv](https://arxiv.org/abs/2502.11371) | Compares RAG and GraphRAG on question answering and query-based summarisation, finding "distinct strengths" across tasks. Strategies that select between or integrate the two give steady gains. The current abstract does not say which tasks favour which method. | abstract only |
| 42 | benchmark, *frontier* | 2025-06-06 (v3 2026-02-22) | Z. Xiang, C. Wu, Q. Zhang, S. Chen, Z. Hong, X. Huang, J. Su | When to use Graphs in RAG: A Comprehensive Analysis for Graph Retrieval-Augmented Generation | arXiv 2506.05690; an ICLR 2026 poster according to the ICLR virtual site listing | [arXiv](https://arxiv.org/abs/2506.05690) | "Recent studies report that GraphRAG frequently underperforms vanilla RAG on many real-world tasks." The paper introduces GraphRAG-Bench to find the conditions under which GraphRAG does better. | abstract only |
| 43 | benchmark, *frontier* | 2025-10-01 | H. Babaei Giglou, J. D'Souza, N. Mihindukulasooriya, S. Auer | LLMs4OL 2025 Overview: The 2nd Large Language Models for Ontology Learning Challenge | Open Conference Proceedings 6 (ISWC 2025), DOI 10.52825/ocp.v6i.2913 | [TIB](https://www.tib-op.org/ojs/index.php/ocp/article/view/2913) | The best performers were "hybrid pipelines integrating commercial LLMs with domain-tuned embeddings and fine-tuning approaches". Specialised domain models helped on biomedical and technical datasets. | abstract only |
| 44 | benchmark, *frontier* | 2026-07-24 (v2 2026-08-22) | Y. Zhou, N. Bobet, M. Acosta | NL2SHACL-Bench: A Benchmark Suite for Natural Language to SHACL Translation | ISWC 2026 (per arXiv comments); arXiv 2608.07530 | [arXiv](https://arxiv.org/abs/2608.07530) | The four LLMs tested produce syntactically valid SHACL, but "still struggle to produce semantically equivalent constraints for complex logical and structural patterns." | abstract only |
| 45 | benchmark, *frontier* | 2026-02-24 (v2 2026-08-25) | C. Smith, M. Sesodia, F. Lindenberg, C. Schroeder de Witt | OpenSanctions Pairs: Large-Scale Entity Matching with LLMs | arXiv 2603.11051 | [arXiv](https://arxiv.org/abs/2603.11051) | 755,540 expert-labelled pairs over 1 million entities. The rule-based baseline reaches 91.3% F1, GPT-4o 99.0%, and a local 14B model 98.2%. "Rules over-match, while LLMs struggle with cross-script transliteration." "Pairwise matching performance is approaching a practical ceiling." | abstract only |

## What the field knows

Each point rests on the source named, at the read status recorded above.

1. **LLMs and KGs are complementary.** LLMs "often fall short of capturing and accessing factual
   knowledge", while KGs "are difficult to construct and evolving by nature" (#22). Hogan, Dong,
   Vrandečić and Weikum compare the three technologies on specific dimensions. They place LLMs as
   weaker than KGs and search engines on long-tail facts, freshness and provenance, and stronger on
   synthesis and conversation (#19, read in part).
2. **LLMs hold factual knowledge, but unevenly.** BERT holds relational knowledge without
   fine-tuning, and some fact types are learned much more readily than others (#10). Fourteen LLMs
   are "still far from being perfect", most of all on torso-to-tail entities (#40).
3. **On one enterprise benchmark, a knowledge graph or ontology raised LLM question-answering
   accuracy.** GPT-4 went from 16% directly on SQL to 54% over a KG (#39), and to 72% with an
   ontology-based query check and repair (#31). The benchmark is the authors' own, and neither
   abstract reports an independent replication.
4. **GraphRAG helps on some tasks, not all.** It improves comprehensiveness and diversity on
   global sensemaking questions (#29). Its strengths differ by task, and combining it with plain
   RAG helps (#41). Recent studies report that it "frequently underperforms vanilla RAG on many
   real-world tasks" (#42).
5. **LLMs speed up parts of ontology engineering, but have not yet replaced the engineer.** LLM
   drafts can meet engineers' requirements, with common mistakes and variable quality (#27). In
   the 2025 ontology-learning challenge, hybrid pipelines did best (#43). In OAEI 2025, LLMs used
   only on the uncertain mappings ranked second in bio-ML (#28). LLMs write valid SHACL syntax but
   not semantically equivalent complex constraints (#44).
6. **The Semantic Web's original vision has not been realised. Parts of it were adopted.** The
   success stories are schema.org, knowledge graphs, Wikidata, DBpedia and biomedical ontologies.
   The criticisms judged valid are usability, incentives, robustness to unreliable publishers and
   verbose standards (#11). Linked Data's shallow schemas held back reuse, and links between
   datasets did not make up for it (#12). Industrial KGs are tightly controlled internal assets,
   and there is "no published formal evaluation of their benefits" (#12, #13).
7. **Identity is hard and has graded strength.** owl:sameAs is often too strong for how it is
   used (#7). LLM pairwise entity matching reaches 99.0% F1 on a large sanctions benchmark, still
   fails on transliteration across scripts, and is said to be near a practical ceiling (#45).
8. **Open-world and closed-world semantics serve different jobs.** RDF and description logics are
   open-world: "absence of information is not information about absence". Constraint checking
   needs a closed-world reading (#8). SHACL validates graphs against shapes and does not require
   RDFS inference (#5). The OWL 2 profiles trade expressiveness for tractable reasoning (#4).
9. **Rules: some Datalog extensions keep ontological reasoning tractable.** Warded Datalog+/-
   captures PTIME while allowing ontological reasoning, and Vadalog implements it (#9). Datalog
   itself dates to the relational-database literature (#3, listing only).
10. **Keeping knowledge current.**
    - Editing facts inside model weights does not spread consistently to related facts, and an
      in-context baseline does best (#32).
    - Open KGs evolve along several dimensions, and tools for storing and processing evolving
      KGs have known limits (#25).
    - Temporal KGs are being used as agent memory. The published numbers come from the vendor
      (#37).
    - Hogan and co-authors judge search engines strongest on freshness, and KGs dependent on
      curation or live feeds (#19).
11. **Provenance has a standard, and the base data model is being extended.** PROV-O is a W3C
    Recommendation (#6). RDF 1.2 adds triple terms for statements about unasserted statements
    (Candidate Recommendation Draft, November 2026) (#38). Pan et al. list provenance as an open
    challenge when knowledge is extracted from LLMs (#15).
12. **Industry describes the ontology as a governed layer over live data, built for agents.**
    - Palantir: an operational layer and digital twin, with actions (#33).
    - Microsoft Fabric IQ: a virtual layer bound to sources, with natural-language rules,
      metrics, optional graph execution, RDF and OWL import, and agent changes proposed before
      they are applied (#34).
    - Databricks: metric views, governed pages and a "Genie Ontology" (#35).
    - An open exchange format for semantic models (datasets, fields, metrics, relationships) is
      in Apache incubation (#36).

    These are vendor documents. None of them reports an evaluation.

## What the field lists as open

Quoted briefly, with the source. A quote marked "named" is a heading or phrase from that source.

- **Evaluating hybrid systems.** "How do we evaluate knowledge systems with LLM components?" and
  "What is the relationship between evaluation and explainability?" (#16)
- **Method.** "How can knowledge engineering methodologies best be adapted to use LLMs?" (#16).
  The Dagstuhl seminar calls for "a sustained effort to update and upgrade classical ontology
  engineering methodologies" (#14). Shimizu and Hitzler hold that "modular approaches to
  ontologies will be of central importance" (#18).
- **Trust and control.** "How can we manage bias, trust and control in LLMs using knowledge
  graphs?" (#16)
- **Long tail, disambiguation, provenance.** The challenges Pan et al. name are "Entity
  Disambiguation", "Long-tail Entities", "High-Precision" extraction from LLMs, "Provenance", and
  "Evaluating LLM-based ontology alignment systems" (#15, read in part).
- **Editing against retrieval.** "Unifying Knowledge Editing and Retrieval Augmentation" (#15,
  named). Cohen et al. show that current editing methods fail to make consistent changes (#32).
- **Filling KGs without polluting them.** The obstacles are the "patchy and incomplete nature of
  KGs", using LLMs to fill gaps without adding hallucinations to KGs, and handling negation under
  the open-world assumption (#19, read in part).
- **Routing and amalgamation.** "Learning when to make which API calls" across LLMs, KGs and
  search engines (#19).
- **Beyond structured data.** "Taking knowledge engineering and knowledge graphs beyond
  structured data" (#14).
- **Cost against benefit.** "Do we even need LLMs for this problem?" (#14, breakout 5.1). Hitzler
  notes there is "no published formal evaluation" of the benefits of industrial KGs (#12).
- **Consolidation and usability.** The field "most needs ... consolidation". Its tools "fall far
  short from working easily with each other" (#12). Hogan calls for tools that "reduce the
  cognitive load and expertise required", and for bridges to Cypher, Gremlin and GraphQL (#11).
- **Constraints from language.** LLMs "still struggle to produce semantically equivalent
  constraints for complex logical and structural patterns" (#44).
- **Identity at scale.** Pairwise matching is "approaching a practical ceiling". The authors
  suggest turning to blocking and clustering (#45).
- **Agents over graphs.** "Open challenges in adaptive computation and stopping, memory
  maintenance, and dependency-aware recovery" (#26).
- **Evolution.** Studying how KGs evolve faces "obstacles", and processing evolving KGs has
  "current limitations" (#25).

## Debates

1. **Do LLMs make ontologies and KGs obsolete, or more necessary?**
   - *Obsolete, in one domain.* Suri et al.: in healthcare, language models make KGs "redundant"
     (#21). It is a 5-page arXiv preprint.
   - *Not yet.* Sun, Dong et al. find LLMs far from perfect on torso and tail facts (#40). The
     paper's subtitle asks "Will LLMs Replace Knowledge Graphs?".
   - *Complementary, moving toward hybrids.* This is held by Pan et al. (the roadmap, #22), by Pan,
     Razniewski, Kalo et al. ("hybrid representation", #15), and by Hogan, Dong, Vrandečić and
     Weikum (from augmentation to amalgamation, #19).
   - *Ontology work is consensus-building, which LLMs cannot do.* Neuhaus and Hastings (#17). In
     the Dagstuhl report, Vrandečić asks whether LLMs will "lead to cheap ontologies", noting that
     agreement and trust, not creation, are the main cost (#14, read in part).
   - *LLMs will speed ontology engineering up.* Shimizu and Hitzler (#18). Lippolis et al. report
     that o1-preview with Ontogenia outperforms novice ontology engineers (#27).
   - *Vendors: more necessary, for agents.* Fabric IQ's documentation pitches the ontology as a
     way to "give AI agents shared context ... instead of relying only on raw schemas or prompts"
     (#34). Palantir calls the Ontology an operational layer (#33). These are product positions,
     not results.
2. **Symbols or natural language as the representation.** Han and Lai argue for natural-language
   relations with "a minimal structural backbone" (#20). Allen, Stork and Groth list "knowledge
   engineering in natural language" and hybrid neuro-symbolic systems as two separate directions
   (#16). Fabric IQ writes business rules in natural language next to typed entities (#34).
3. **Is the graph worth building for RAG?** Edge et al. say yes for global sensemaking (#29). Han
   et al. say it depends on the task and favour hybrids (#41). Xiang et al. report that GraphRAG
   often underperforms vanilla RAG and set out to find when it helps (#42).
4. **Open world against closed world.** Patel-Schneider argues that DL axioms read closed-world
   are enough for constraint checking, run as SPARQL (#8). W3C standardised a separate
   validation language, SHACL (#5). Hogan et al. name negation under the open-world assumption as
   an open issue when search engines refine KGs (#19).
5. **Where current knowledge should live.** The options are model weights (knowledge editing),
   an external KG, or retrieval from documents. Cohen et al. show that weight edits do not spread
   (#32). Pan et al. list unifying editing and retrieval as open (#15). Hogan et al. rate search
   engines best for freshness (#19). Temporal KGs are proposed as agent memory (#37).
6. **Identity: rules or LLMs, and how strong "same" should be.** Halpin et al. argue that
   owl:sameAs is often too strong (#7). Smith et al. find that rules over-match and LLMs fail on
   transliteration (#45).

## Leads not located or not opened

- **Noy et al. 2019 (#13), full text.** CACM and ACM Queue returned 403, and the course-hosted PDF
  returned 404. We have the abstract only, so the article's named challenge list is not recorded.
- **Neuhaus 2023, "Ontologies in the era of large language models – a perspective".** Applied
  Ontology 18(4):399–407, DOI 10.3233/AO-230072. The publisher (Sage) and OUCI returned 403.
  Listing only, so it was left out of the table. #17 builds on it.
- **Weikum 2021, "Knowledge Graphs 2021: A Data Odyssey".** PVLDB 14(12):3233–3238. The VLDB page
  timed out. Listing only.
- **Hogan et al. 2025 (#19) and Pan et al. 2023 (#15).** We read only the first ~100k characters of
  each HTML version. The full roadmap and challenge lists may be longer.
- **A 2025–2026 paper that pairs LLMs with Datalog for KG reasoning.** We searched "Datalog large
  language models 2025 neurosymbolic knowledge graph". The only leads were CEUR workshop papers
  (Vol-3816 paper 33, Vadalog with LLM "softness"), which we did not open.
- **Nanopublications with LLM extraction.** The search returned nothing. Adjacent leads we did not
  open: PROV-CRED (CEUR Vol-4313), RDF 1.2 provenance in agentic construction (CEUR Vol-4313), and
  a 2026 JDIQ paper on how LLMs should cite KG facts (the PDF reset its connection).
- **Gartner's "First Take" on Fabric IQ.** Seen in search results and not opened. It is an
  analyst piece, not a primary document.
- **Vendor agent documentation** (Palantir AIP, Databricks Genie): not read. We read only the
  ontology and semantics overview pages.

## Seen but left out of the table (with read status)

- Y. He, J. Chen, H. Dong, I. Horrocks, "Exploring Large Language Models for Ontology Alignment",
  ISWC 2023 Posters & Demos, arXiv 2309.07172. Early evidence that LLMs may beat BERTMap. Abstract
  only.
- H. Babaei Giglou, J. D'Souza, S. Auer, "LLMs4OL: Large Language Models for Ontology Learning",
  ISWC 2023, arXiv 2307.16648. Abstract only. Superseded here by #43.
- R. Peeters, A. Steiner, C. Bizer, "Entity Matching using Large Language Models", EDBT 2025,
  arXiv 2310.11244. The best LLMs need few or no examples to match fine-tuned PLMs, and prompts
  must be tuned per model and dataset. Abstract only.
- Y. Feng, S. Papicchio, S. Rahman, "CypherBench", arXiv 2412.18702 (2024-12-24). Argues that
  "modern RDF knowledge graphs (e.g. Wikidata, Freebase) are less efficient for LLMs" and proposes
  property-graph views. Abstract only.
- B. G. Fitch, C. E. Kurtz, "Natural Language Access to Domain-Specific Metadata", arXiv
  2607.18029 (2026-07-20). On a 21-question test, readable entity names and semantic annotations
  are the dominant accuracy factors, and OWL beats SQL DDL as LLM context. Abstract only. The test
  set is small.
- Y. Zhang et al., "When Is Graph Structure Worth Its Cost? The Case for Structure Pricing in
  RAG", arXiv 2609.18099 (2026-09-16). "Graph-based RAG systems should therefore be evaluated by
  both answer quality and cost." Abstract only.
- C. Yang et al., "Graph-based Agent Memory: Taxonomy, Techniques, and Applications", arXiv
  2602.05665 (2026-02-05). Abstract only.
- H. Han et al., "Retrieval-Augmented Generation with Graphs (GraphRAG)", survey, arXiv 2501.00309
  (2024-12-31). Abstract only.
- K. Sharma, P. Kumar, Y. Li, "OG-RAG: Ontology-Grounded Retrieval-Augmented Generation", arXiv
  2412.15235. Reports 55% higher recall of accurate facts and 40% better response correctness.
  Abstract only.
- X. L. Dong, "Generations of Knowledge Graphs: The Crazy Ideas and the Business Impact", PVLDB
  2023, arXiv 2308.14217. Introduces "dual neural KGs". Abstract only.
- D. Vrandečić, M. Krötzsch, "Wikidata: a free collaborative knowledgebase", CACM 57(10):78–85,
  2014. Abstract only.
- R. V. Guha, D. Brickley, S. Macbeth, "Schema.org: Evolution of Structured Data on the Web", CACM
  59(2):44–51, 2016. Listing only.
- N. Shadbolt, T. Berners-Lee, W. Hall, "The Semantic Web Revisited", IEEE Intelligent Systems
  21(3):96–101, 2006. Listing only.
- V. Christophides et al., "End-to-End Entity Resolution for Big Data: A Survey", arXiv
  1905.06397. Abstract only.
- P. Pareti, G. Konstantinidis, "A Review of SHACL: From Data Validation to Schema Reasoning for
  RDF Graphs", Reasoning Web 2021, arXiv 2112.01441. Abstract only.
- "Text2Cypher: Bridging Natural Language and Graph Databases", arXiv 2412.10064, from Neo4j
  authors whose names we did not record. A 44,387-instance dataset per the search listing. Listing
  only.
- Microsoft Research blog, "LazyGraphRAG". Listing only. It is vendor-reported and points to no
  paper we opened.
- Other OAEI 2025 LLM systems besides #28 (GenOM, arXiv 2508.10703; Agent-OM, CEUR OM 2025):
  listing only.
- Snowflake's guide "Getting started with Apache OSI" and the Tableau and Salesforce posts on OSI:
  listing only. #36 is the primary page.
- Microsoft Fabric IQ workload overview (learn.microsoft.com/en-us/fabric/iq/overview): listing
  only. #34 is the ontology page itself.
