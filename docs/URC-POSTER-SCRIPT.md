# URC poster — four-way script

The poster has four columns. One speaker per column, standing at theirs,
handing off left to right. About two and a half minutes each, ten minutes
total — short enough to repeat all afternoon as people walk up.

Decide among yourselves who takes which part. Two things worth knowing
before you choose:

- **Part 4 is the hard one.** Every question lands on the results, and it is
  the only part that has to explain a negative finding and a poster that is
  out of date. Give it to whoever is most comfortable being pushed on.
- **Part 1 is the easiest.** No numbers to defend, most rehearsable.

---

## IMPORTANT · the poster on the board is the November 19 version

The poster submitted and printed predates the experiment. **Columns 1, 2 and
3 are still completely accurate** — nothing in them changed. All of the
difference is in column 4, and there are two specific things to handle.

**1. The hypothesis table says "H1, H3 — Needs a live run."** It is now
answered: not supported. Whoever takes Part 4 says so out loud.

**2. The results table on the board is a FIXTURE, not a model.** It is
labelled "Pipeline check (fixture, NOT a model)" and it reads:

| Pipeline check (fixture, NOT a model) | Solved |
|---|---|
| A — Single model | 0 / 20 |
| B — Self-refinement | 20 / 20 |
| C — MAWE | 20 / 20 |

**Do not let anyone read that as your result.** It looks like MAWE
beat a single model 20–0. It did not. That table was a wiring test with
known answers — condition A was *built* to fail, to prove the comparison
could detect a difference at all. The real result is the opposite:
everything solved everything.

If a visitor is looking at that table, say this before anything else:

> That table is a fixture — a pipeline test with known answers, not a model.
> We have since run the real thing, and I will tell you what it said.

**Worth doing tonight:** print the real results table on a sheet of paper
and pin it next to the poster, or hold it. One page, four rows. It saves
you explaining the same thing forty times.

| Live sweep — Claude Sonnet 5.5 | Solved | $ / success |
|---|---|---|
| A — Single model | 20 / 20 | $0.012 |
| B — Self-refinement | 20 / 20 | $0.022 |
| C — MAWE | 20 / 20 | $0.060 |
| C′ — No summarization | 20 / 20 | $0.055 |

*240 runs, 0 errors, $8.42. McNemar p = 1.00.*

Framed right, the gap is a strength, not an embarrassment:

> We submitted this poster two weeks ago. Since then we ran the experiment,
> so I can give you the answer the poster says was still missing.

---

## Before anyone speaks

One person says this while the group settles — fifteen seconds, and it is
the only part that must not be skipped:

> Hi — this is the Multi-Agent AI Workflow Engine. Most AI coding assistants
> are one model answering one prompt. We split that work across three agents
> that mirror a software team, and then we measured whether that actually
> helps.

---

## Part 1 · the problem and the goal

*Stand at column 1: Introduction & Problem Statement, Goal & Objectives,
Related Work*

> When a real team builds software, three different perspectives are
> involved: someone decides what is needed, someone builds it, and someone
> verifies it. A single AI prompt collapses all three into one pass — the
> same model that decides what to build also builds it and also judges it.
> Nobody checks anybody.
>
> Our goal was to separate those roles and find out whether it matters. So we
> built MAWE: a Product Manager agent that turns a request into a
> specification, a Developer agent that implements it, and a Code Reviewer
> agent that verifies it. Each has its own role, its own prompt, and its own
> job.
>
> This builds on two things. AgentCoder and ChatDev showed that multi-agent
> structures are possible. SWE-bench gave us the evaluation protocol — hidden
> tests the agents never see. What has been missing is a controlled
> comparison: does role separation actually produce better software than one
> model, measured properly? That is the question we set out to answer.

**Hand off:** *"Next is how it is built."*

**This part owns:** what the project is, why multi-agent, what is new about
it, how it relates to prior work.

---

## Part 2 · how it works

*Stand at column 2: System Architecture, Methodology, Loop Prevention &
Memory*

> This diagram is the engine. A request comes in. The Product Manager turns
> it into a specification — and critically, that specification contains
> acceptance checks that a machine can execute, not just prose. The Developer
> implements it. The Code Reviewer then does the thing that makes this
> different: **it runs the code in a sandbox.**
>
> That is the design decision worth remembering. The Reviewer's verdict is
> not the model's opinion of the code. The Product Manager writes executable
> checks, the Reviewer runs them, and execution overrides anything a model
> claims about its own work. If the code fails, it goes back to the
> Developer with specific reasons, and the loop runs again.
>
> Which raises an obvious problem: what stops it looping forever? Two things.
> First, five exit conditions — approval, no progress, repeated issues,
> oscillation, and an iteration cap. We tested that with a hundred thousand
> randomised adversarial review sequences, and not one failed to terminate.
>
> Second, context. Each iteration adds to the prompt, so a long run would
> grow without bound. We compress the revision history: at eighty iterations
> that takes the context from fifty-two thousand tokens down to about three
> thousand — a 94% reduction — and the compressed runs solve exactly the same
> tasks.

**Hand off:** *"Next is how we tested all of this."*

**This part owns:** how the agents communicate, what the sandbox is, what
the exit conditions are, how compression works.

---

## Part 3 · how we measured it

*Stand at column 3: Database Design, Implementation Status, Experimental
Evaluation*

> Everything the engine does is recorded. Every agent message, every version
> of the specification, every file with a hash, every review verdict, every
> token count. Ten tables, third normal form. That is what makes the results
> reproducible rather than anecdotal.
>
> On implementation: Python, LangGraph, a subprocess sandbox with a timeout
> and path containment, SQLAlchemy, FastAPI. 466 tests, all passing. All four
> project milestones met.
>
> Now the experiment, which is the part we care most about. We built a
> benchmark of twenty Python and JavaScript tasks carrying **181 hidden
> tests that no agent ever sees.** That matters — if the agents could see the
> tests, we would only be measuring how well they write to a test they can
> read.
>
> We run the same tasks under four conditions with the same model: a single
> model call, a single model that critiques and revises its own work, the
> full MAWE engine, and an ablation with compression turned off. Any
> difference has to come from the architecture, because nothing else changes.
>
> And we validated the benchmark itself before trusting it. We injected
> defects into working solutions and checked the benchmark noticed — **it
> caught 91%.** We also confirmed every task is solvable and that a program
> which does nothing fails all of them.

**Hand off:** *"And here is what we found."*

**This part owns:** what the tasks are, what the hidden tests are, what the
four conditions mean, how you know the benchmark is any good.

---

## Part 4 · what we found

*Stand at column 4: Results, Discussion & Conclusions*

**Read the warning at the top of this page first.** This is the column the
poster has outrun.

> Two hypotheses are settled on the poster. **H4** — every run terminates;
> a hundred thousand adversarial sequences, none exceeded the cap. **H5** —
> compression cuts context by 94%, against a threshold we set in advance of
> forty percent, with no change in outcomes.
>
> *(Point at the fixture table.)* This table here is a pipeline check, not a
> model — a fixture with known answers, where condition A was built to fail
> so we could prove the comparison detects a difference at all. It is not our
> result.
>
> **And the poster says H1 and H3 still need a live run. We submitted this
> two weeks ago, and we have since run it — so I can give you the answer.**
>
> 240 runs against Claude Sonnet 5.5, zero errors, about eight dollars of API
> credit. **Every condition solved every task.** All twenty, under all four
> conditions — including the plain single model call. So there was no
> correctness difference for role separation to produce. McNemar p equals
> 1.00. And the engine costs six cents per successful task against one and a
> quarter cents for a single call — **4.8 times the cost, for the same twenty
> tasks.** H1 and H3: not supported.
>
> Now, the honest reading of that. **We report this as a ceiling effect, not
> as a refutation of the design.** Our benchmark detects 91% of injected
> defects, so it would have registered a real difference if one existed. It
> did not, because every condition scored 100% — there was no gap left to
> close. These twenty tasks are simply not hard enough for a current model to
> need help with them.
>
> That is a finding about the tasks as much as about the architecture, and we
> say so. If we continued this, the next step is not more runs — it is harder
> tasks. And one hypothesis, H2, remains untestable for a different reason:
> our benchmark scores what a program *does*, and nothing in it scores
> whether the specification *covered* what was asked for. That needs a metric
> that does not exist yet.
>
> So: we built an engine that provably terminates, compresses its own history
> by 94%, and judges code by running it. On these tasks, with this model, it
> bought no correctness a single call did not already have — and we can show
> our benchmark would have caught the difference if there had been one.

**This part owns:** anything about the numbers, the statistics, the negative
result, the out-of-date poster, and what comes next.

---

## Questions, and which part they belong to

| Question | Part |
|---|---|
| What is this / why multi-agent? | 1 |
| How do the agents talk to each other? | 2 |
| What stops it looping forever? | 2 |
| What are the hidden tests? | 3 |
| How do you know the benchmark works? | 3 |
| Why didn't it beat a single model? | 4 |
| Why does the poster say "needs a live run"? | 4 |
| What would you do differently? | 4 |

**Everyone should be able to answer these four**, because whoever is nearest
will get them:

**"So it didn't work?"**

> It works — it terminates, it compresses, and it judges code by running it.
> What it did not do is beat a single model call on these twenty tasks,
> because a single call already solved all twenty. There was no gap to close.

**"Isn't a negative result bad?"**

> Only if you cannot tell the difference between "no effect" and "we could
> not measure." We can. Our benchmark catches 91% of injected defects, so it
> would have seen a real difference.

**"Your poster says A solved 0 out of 20 — so it did win?"**

> That table is a fixture with known answers, a wiring test to prove the
> comparison detects a difference. Condition A was built to fail. In the real
> run, every condition solved all twenty.

**"Did you build this yourselves?"**

> Yes — the engine, the benchmark, the statistics and all 466 tests. It is
> all public on GitHub.

---

## Practical notes

- **Do not read the poster aloud.** The person in front of you can read. Say
  the thing that is *not* written on it.
- **Point at what you are talking about.** Especially the diagram in part 2
  and the tables in part 4 — people follow your hand, not your words.
- **If someone walks up mid-presentation**, whoever is speaking finishes
  their part, then part 4 gives the thirty-second version:
  > Three AI agents instead of one — a planner, a builder and a reviewer that
  > actually runs the code. We measured whether that beats a single model on
  > twenty programming tasks. It does not, because a single model already
  > solves all twenty — and we can prove our benchmark would have noticed if
  > it did.
- **Nobody apologises for H1 and H3.** Deliver them in the same tone as the
  two that passed. A measured negative result from a validated instrument is
  stronger work than an unmeasured positive claim.
- **Nobody apologises for the poster being out of date either.** "We
  submitted this two weeks ago and have since run the experiment" makes the
  work sound current. Treating it as a mistake makes it sound sloppy. Same
  fact, opposite impression.
