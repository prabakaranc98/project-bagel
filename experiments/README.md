# Experiments: how each result was produced

Each experiment runs its arms side by side from one frozen copy of the code (`freeze.sh`), so the only difference
between arms is the one the experiment names (rule 18). Records land in `runs/<name>/`; the analysis scripts read
them and call no model. Health checks come first: a benchmark is used only after its reference solutions pass
through its own grader in our setup. The programme and the status of every experiment are in `PLAN.md`; results and
decisions are in `DECISIONS.md`.

| # | Experiment | Launch | Records | Analysis | Status (2026-12-09) |
|---|---|---|---|---|---|
| E1–E3 | DABstep: the layer, small models, the learning loop | `bh inquire`, `bh learn` (see README) | `runs/` per label | `notebooks/04-dabstep-learning.ipynb`, `notebooks/trace-patterns/` | Done: context alone 43% → with the layer 64–80%; small models +33 to +38; learning +7.9 |
| E5 | ADE-bench, clean protocol: none, documented, Sol layer | `experiments/ade-clean.sh 1 4` | `runs/ade-v2` | `notebooks/trace-patterns/ade_attempts.py --runs ade-v2`, `ade_variance.py`, `ade_reasoning.py` | Four attempts, 192 trials an arm: documented +3.1 [−4.7, +11.5], Sol +2.6 [−7.3, +12.0]; inside the noise |
| E9 | KramaBench legal, 131 files, realistic harness: none, code layer, MADS layer | `experiments/krama_nohint.py`, then `bh lake-build … --agents`, then `experiments/krama-realistic.sh 1 2` | `runs/krama-v4` | `notebooks/trace-patterns/krama_navigation.py` | Two attempts, 60 trials an arm: 82%, 82%, 80%; files opened 5 → 2; inside the noise |
| E14 | Rule 23 on every layer | `bh layer-check LAYER --project P` or `--lake DIR` | printed, or `--json` | — | Sol's ADE layer passes; lake layers are drafts |

Every run's records and traces are published as a public dataset, `prabakaranchandran/brain-harness-traces` on Hugging
Face: `uv run python experiments/export_traces.py OUT` builds it without the grader output, the answers and traces of
DABstep's 413 test and held-out questions, or local paths, and `--check` fails if any of them got in. The card is
`experiments/traces-card.md`.

Setup each needs: Docker, Harbor's task sets in `external/harbor/` (ADE-bench from `harbor datasets download`;
KramaBench and the 21 newer ADE-bench tasks from Harbor's adapters, see DECISIONS 2026-12-09), the benchmark data in
`data/`, and the keys in `.env`. Every paid run is capped per task and per model (rule 20).
