# The talk: structure, and the work it asks for

*Proposed* on 2026-12-08. The talk decides what we build and measure next. Every part of it
rests on something we ran. A part with no result behind it is cut or said to be open.

## The crux (stated 2026-12-08)

This project is our workbench for building ideas, experimenting and learning. The question
under the brain and under the talk is what happens at scale and breadth:

1. With thousands of tables or schemas, how does the layer help?
2. With many sources and many destinations, how does it help?
3. What do the data stack and the agents each do, and how is a pipeline built from them?

A four-table shop and three NYC datasets cannot answer this. An agent can read all of a
small estate with no help. So E4 is the main experiment, and the small environments are
where we develop and check the machinery.

**Decided 2026-12-08:** the large estate comes from a public benchmark, used as published.
No generated estate and no added tables.

**The prediction that can fail** (*proposed*): on the same tasks, the gap between an agent
with the brain and one without grows as the estate grows, and is near zero when the estate
is small.

## 1. The claim

> On real data, an agent's work is limited less by the model than by what it knows about
> the business. That knowledge can be held as statements that are each tested, an agent
> can build them, and we can score the builder.

It has to be able to fail. We show the result whichever way it comes out.

**What people leave with**

1. A failure they watched, and the same question answered right once the layer was there.
2. One result with intervals: context against model size.
3. A repository that runs with one command.

## 2. The arc

The talk has five sections. They and their slides are in [STORYBOARD.md](STORYBOARD.md), which
replaces the eight-part arc first proposed here.

## 3. Part 4 in full: the brain from first principles

| What must be true of the interface | So the brain |
|---|---|
| It says one thing at a time, so that each thing can be right or wrong | is made of typed statements |
| Any statement can be wrong | carries a runnable test on every statement, and delivers only those that pass |
| A person must be able to see why | keeps evidence on every statement |
| The business changes | gives each statement a status and two pairs of dates, and deletes nothing |
| It must outlive any agent, model or tool | is one folder of plain files, holds no connection, and rebuilds its graph and pages from the statements |
| It must be used, not only read | is reached through three contracts: read, compute, act |

## 4. The experiments the talk rests on

One question, one baseline, one change, one measure each.

| # | Question | Baseline | The one change | Measure | Environment | Open problem it answers | Part |
|---|---|---|---|---|---|---|---|
| E0 | Does NYC data hold real traps that turn a plain question into a wrong answer? | None | None | Five or more traps, each with the query that goes wrong and the one that is right | NYC sample | The first gate in [PLAN.md](../PLAN.md) | 1, 3 |
| E1 | Does a Discover agent recover more true statements than profiling alone, and at what cost? | Mechanical baseline | The agent | True statements recovered; wrong ones admitted; cost per admitted statement; 3 runs | Mini-shop, where truth is known. NYC, with about 30 truths we label by hand | Testing the jobs that build the context layer (Shankar, read). Alpha A4 | 5 |
| E2 | With the same agent and model, does the layer change the answers? | No layer | Profile cards; prose notes; the brain | Share of questions right, 3 runs, compared question by question; cost; statements used | NYC: about 40 questions with gold SQL run on a frozen snapshot, tagged by trap | Claims C1 and C2. The Context Layer paper (pages 1 to 3 read) | 1, 6 |
| E3 | The same question for data engineering | No layer | A hand-written brain | Tasks resolved by the benchmark's hidden check; cost | data-eng-bench, 30 development tasks | Proof P1 | 6 |
| E4 | How do cost and recall move as the estate grows? | The smallest rung | Size | Time, queries, tokens, cost per statement; joins recovered that the shipped code uses | The ladder in section 5 | Discovery over many tables at bounded cost (Freire et al., read in part) | 7 |
| E5 | After a known change, which statements go stale, and is repair cheaper than a rebuild? | Rebuild | Refresh | Caught, missed, false alarms; cost | Mini-shop changes. Two NYC snapshots a month apart | Claim C13. A reported fall from 95% to 65% in a month with no maintenance (source not read) | 7 |
| E6 | Does the same lean kit work with a small model? | A frontier model | A small model | The measures of E1 and E2 | As E1 and E2 | Freehand reports the order reverses with small models (README read) | 5, 6 |
| E7 | Does a change that a trace pointed at help? | Before | After, one part changed | The measure of E2 | As E2 | [DESIGN.md](../DESIGN.md) section 17 | 7 |

**Two kinds of evidence, kept apart.** NYC results are on questions we wrote. They show the
idea on real data and are not a benchmark. Any claim about enterprise data engineering
rests on the public benchmark.

## 5. Scale: the ladder

| Rung | Environment | Tables | Columns | Rows | Runs on |
|---|---|---|---|---|---|
| S | Mini-shop, synthetic | 4 | 16 | About 4,000 | This laptop |
| M | NYC snapshot | 3 to 10 datasets | A few hundred | Millions | Laptop for a cut; a VM for the full data |
| L | data-eng-bench retail warehouse | 579 | About 8,000 | Not checked | A VM |

At each rung we measure: Discover's time, queries, tokens and cost; how long the checks
take; how long the brain takes to load and search as statements grow; the size of what an
agent is handed against how well it does; and how many agents can run at once.

## 6. Infrastructure to ask for

| What | For | Size (*proposed*) | Why this size |
|---|---|---|---|
| VM A: benchmark and scale runner | E3, E4 | Linux x86-64, 16 vCPU, 64 GB memory, 200 GB disk, Docker, Git LFS | One benchmark task asks for 2 CPUs, 8 GB and 10 GB of storage for up to 3 hours, and four run at once by default |
| VM B: a GPU serving a small open model | E6; a demo that works with Wi-Fi off | One GPU with 24 GB or more, behind an OpenAI-compatible endpoint | The small-model column of the result, and no dependence on an outside service on the day |
| API keys | Frontier and middle models | OpenRouter or OpenAI, in `.env` | |
| Storage for NYC data | E0 to E2 | Under 1 GB for one borough and one year. 20 to 50 GB for all of 311 | |
| This laptop | Rung S, development | 10 GB disk free; Docker has 8.3 GB | It cannot run E3 |

Also to set: a spending limit per experiment, and VM hours.

### What the main benchmark would cost (an estimate)

The benchmark's README says a sweep of all 103 tasks with three trials each "is dominated by
agent token cost and finishes in a few hours" with four trials at once. A balanced subset
of 30 tasks ships with it for cost-bounded runs. One write-up of the launch post gives a
model cost of $0.54 to $2.96 per trial for three agents. We could not open the post itself,
so those two figures are unverified, and our own agent will cost something else.

| Run | Trials | Model cost at $0.54 to $2.96 a trial |
|---|---|---|
| Pilot: 3 tasks, once | 3 | $2 to $9 |
| The 30-task subset, once | 30 | $16 to $89 |
| The 30-task subset, three trials | 90 | $49 to $266 |
| All 103 tasks, three trials, as the leaderboard asks | 309 | $167 to $915 |

These are for one setting. Four settings on the subset with three trials come to about $200
to $1,070. The machine is small beside that: a few hours of one VM. *Proposed:* run the
pilot first and replace this estimate with a measured cost per trial.

## 7. Order of work

| Step | What | Needs | For the talk |
|---|---|---|---|
| 1 | E0: scout NYC data for traps | This laptop | Must |
| 2 | Freeze an NYC snapshot. An adapter for any DuckDB file | Step 1 | Must |
| 3 | E1 on the mini-shop, then on NYC | Keys | Must |
| 4 | A question-answering agent on the kit, and the brief. The question for part 1. Then E2, from 10 questions up to 40 | Keys | Must |
| 5 | Proof P0, then E3 | VM A | Stretch |
| 6 | E4: the same agent with and without the brain on a public benchmark whose estate is large as published. Then a benchmark with many source systems and destinations | A public benchmark, to choose. VM A | **Must. It tests the crux** |
| 6b | E5, E6, E7 | VM A, VM B | Stretch, one chart each |
| 7 | Freeze results. A replay mode for the demo. A recording as backup. Two rehearsals | | Must |

## 8. What could go wrong

| Risk | What we do |
|---|---|
| The layer does not help much | It is still a talk. The hypotheses are written before the runs, so a null result is a finding |
| A frontier model walks around the trap in part 1 | Choose the question after a pilot of E2. Run it 20 times first. It must fail without the layer and pass with it |
| E3 is too heavy to finish | Part 6 stands on E2 alone, and says so |
| The NYC question set is small | Intervals on every number, results by trap, and the questions shown |
| We overfit the demo | The questions for part 1 come from the set. The set is frozen before the brain is built |

## 9. Open decisions

1. The date and length of the talk.
2. The NYC datasets. [PLAN.md](../PLAN.md) names 311, HPD violations and PLUTO.
3. The model sizes: one frontier, one small. A middle one if money allows.
4. Whether parts 5 and 6 run live or from a recording.
5. Whether the repository is public on the day.
