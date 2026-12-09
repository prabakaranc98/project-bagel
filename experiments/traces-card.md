---
license: cc-by-4.0
pretty_name: Brain harness agent traces (semantic layers for data agents)
language:
- en
tags:
- agents
- agent-traces
- semantic-layer
- text-to-sql
- dbt
- data-analytics
size_categories:
- 1K<n<10K
configs:
- config_name: index
  data_files: index.jsonl
---

# Agent traces: semantic layers for data agents

These are the records behind the results in [project-bagel](https://github.com/prabakaranc98/project-bagel), from
6 to 9 December 2026: 8,693 agent runs, with each step the agent took. The runs cover DABstep, ADE-bench and
KramaBench, plus our own build tasks and a synthetic shop. The question throughout is whether a semantic layer in the
Apache Ossie format helps an agent answer and build, compared with no layer or with documentation as context. The
repository's notebooks read these folders exactly as they are laid out here.

## What is here

- `index.jsonl`: one row per agent run, with its run, task, environment, split, setting, model, attempt, passed,
  score, tokens, cost in USD, seconds and `withheld`.
- `runs/<run>.tar.gz`: one archive per run folder. Unpack them into the repository's `runs/`.
- `manifest.json`: for each run, how many files were kept and how many were left out, and why.

A trace is a JSON-lines file of steps: model calls (tokens, cost, text), tool calls with their arguments and results,
and notes. Runs under Harbor keep Harbor's trial folder: the agent's record and trace, the diff of its changes, and
Harbor's result.

| Runs | Benchmark | What was compared |
|---|---|---|
| `dabstep-dev-*`, `dabstep-test-*`, `dabstep-heldout-*` | DABstep | no layer, the manual as context, our semantic layer; small models |
| `learn-dabstep-1` | DABstep | a layer improved from its own development traces, round by round |
| `ade-v2` (clean protocol, four attempts), `ade-v1` | ADE-bench | no layer, a documented layer, a one-time layer built by GPT-6.2 Sol |
| `krama-v4` | KramaBench, legal | no layer, a layer from code, a layer from our multi-agent discovery |
| `dabstep-build-*`, `ade-task-build` | our build tasks | no layer against a layer |
| `ade-build*`, `ade-learn`, `krama-build` | none | agents building the layers themselves |

Most runs use `gpt-6-luna`. GPT-6.2 Sol built the one-time ADE layers. Small open models (Inkling Mini, Qwen) ran
DABstep through OpenRouter.

## What we left out, and why

- **DABstep's test and held-out questions (413 of 450).** For these we publish pass, score and cost only, with no
  answer and no trace. DABstep does not publish the answers to these questions, and we ourselves read them only as
  totals. This covers the learning loop's three batches too, which were drawn from the same 413. The learning loop's
  layer versions and its list of edits are included.
- **Harbor's `verifier/` folders**, which hold the benchmarks' grader output.
- **Folders of answers** that we kept for checking our judge.
- **Local paths**, which are replaced by `<repo>`, `<home>` and `<user>`.

The export script, `experiments/export_traces.py`, applies these rules and checks its own output for anything it
should have left out.

## Sources and licences

- **DABstep** (Adyen with Hugging Face): CC BY 4.0. Its questions appear in records and traces.
- **ADE-bench** (dbt Labs): Apache-2.0 repository. Its project databases state no licence, and traces include rows the
  agents queried from them.
- **KramaBench** (MIT DSG), through Harbor's adapter: the repository lists no licence. The legal files our runs used
  are FTC tables.
- **Our records and traces**: CC BY 4.0.

## Please do not train on these traces

They contain benchmark questions and agents' work on them. Training on them would contaminate DABstep, ADE-bench and
KramaBench as evaluations.

## Caveats

- Our DABstep judge compares against expected answers inferred by others (MotherDuck's open project, and Harbor's
  DABstep dataset), not the official ones. We claim no official benchmark score.
- Folders named `partial`, `aborted` or `failed` hold runs that were stopped or failed to start and were run again.
  The notebooks leave them out.
- On ADE-bench and KramaBench, the differences we measured are inside the noise. The repository's `DECISIONS.md` gives
  every number with its interval.
