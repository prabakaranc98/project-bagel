# Brain for DABstep: version 0, the semantic part only

The smallest of our three scales. This folder holds what we know about the DABstep data in
a form an agent can use.

| File | What it is |
|---|---|
| [semantic_model.yaml](semantic_model.yaml) | The semantic layer in the Apache Ossie format, version 2: 8 datasets, 86 fields, 8 keys, 5 joins, 8 metrics. Three datasets are defined in the layer itself as SQL, and carry the fee rule |
| [versions/](versions/) | Earlier versions. Version 0 was written before any question was read; version 1 fixed the note on fees |

## How it was made

By hand, on 2026-12-08, from three things only: the benchmark's manual, its payments readme,
and the data. **No benchmark question or answer was read.** That keeps this layer usable as
a fair condition in the experiment.

## How to look at it and check it

```bash
uv run bh dabstep                                             # build the database from data/dabstep/context/
uv run bh semantic show  brains/dabstep/semantic_model.yaml   # the outline an agent reads first
uv run bh semantic check brains/dabstep/semantic_model.yaml   # every part tested against the data
```

On the data of 2026-12-08, version 2: 115 checks pass and none fail. Fraud rate over the whole year
computes to 9.15% of volume.

## How an agent uses it

Through the activation layer (`DESIGN.md` section 20.4): the outline goes into the first
message, `semantic_describe` reads any part, and `semantic_query` takes metric and
dimension names and lets code write the SQL.

```bash
uv run bh inquire --layer none     --label my-runs   # no layer: SQL, the raw schema, the two documents
uv run bh inquire --layer read     --label my-runs   # plus the outline and semantic_describe
uv run bh inquire --layer compiled --label my-runs   # plus semantic_query
uv run bh results my-runs                            # the conditions side by side
```

Each of these calls a model and costs money. A cap applies to each question and to each
model across all runs. The version used in every run so far is `semantic:51db4d1797c6`.
The experiments so far: questions on the whole benchmark, in `notebooks/03-dabstep-test-set.ipynb`, and on
development, in `notebooks/01-dabstep-semantic-layer.ipynb`; and build work in a
sandbox, where the agent can also take compiled SQL for its script, in `notebooks/02-dabstep-build-tasks.ipynb`.

**From here on, a change to this file is a change to the experiment.** It was written
before any question was read. Anything that changes it may read development traces only,
and the change is judged on questions it did not see.

## What the format holds, and what it does not

| Holds | Does not hold |
|---|---|
| Datasets, their fields and keys | How a fee rule matches a payment: a rule applies when nine conditions all hold, and an empty value means "any". That is not an equality join |
| Equality joins: payments to merchants, merchants to category codes | The mapping from a merchant's capture delay in days to a rule's bucket |
| Metrics: counts, volume, fraud rate as the manual defines it | That the readme lists the wrong values for two columns |
| Free text for agents at every level (`ai_context`) | Whether any of that free text is true: it has no test |

The right-hand column is written as prose in `ai_context` for now. It is the first thing a
context layer, and then our statements with checks, has to take over.

## The data

DABstep, by Adyen with Hugging Face, CC BY 4.0: https://huggingface.co/datasets/adyen/DABstep.
Seven context files, downloaded into `data/dabstep/context/`, which git ignores. The loader
is `src/brainharness/harness/adapters/dabstep.py` and changes three small things, each
stated in its code.
