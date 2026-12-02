# URC poster — four-way script

The poster has four columns. One person per column, standing at theirs,
handing off left to right. About two and a half minutes each, ten minutes
total — short enough to repeat all afternoon as people walk up.

| Column | Speaker | Covers |
|---|---|---|
| 1 | **Gabriel** | Introduction, problem, goal, related work |
| 2 | **Leo** | System architecture, methodology, loop prevention |
| 3 | **Alvin** | Database, implementation status, experimental design |
| 4 | **Marco** | Results, discussion, conclusions |

**Why Marco takes column 4:** every question lands on the results, and he
ran the experiment. **Why column 1 is the easiest:** it is the most
rehearsable and has no numbers to defend — give it to whoever is least
comfortable speaking, and swap if that is not Gabriel.

---

## Before anyone speaks

One person says this while the group settles — fifteen seconds, and it is
the only part that must not be skipped:

> Hi — this is the Multi-Agent AI Workflow Engine. Most AI coding assistants
> are one model answering one prompt. We split that work across three agents
> that mirror a software team, and then we measured whether that actually
> helps. I will hand over to Gabriel to start.

---

## Column 1 · Gabriel — the problem and the goal

*Stand at: Introduction & Problem Statement, Goal & Objectives, Related Work*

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

**Hand off:**

> Leo will show you how it is built.

**Gabriel owns these questions:** what the project is, why multi-agent,
what is new about it, how it relates to prior work.

---

## Column 2 · Leo — how it works

*Stand at: System Architecture, Methodology, Loop Prevention & Memory*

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

**Hand off:**

> Alvin will tell you how we tested all of this.

**Leo owns these questions:** how the agents communicate, what the sandbox
is, what the exit conditions are, how compression works.

---

## Column 3 · Alvin — how we measured it

*Stand at: Database Design, Implementation Status, Experimental Evaluation*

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

**Hand off:**

> Marco has the results.

**Alvin owns these questions:** what the tasks are, what the hidden tests
are, what the four conditions mean, how you know the benchmark is any good.

---

## Column 4 · Marco — what we found

*Stand at: Results, Discussion & Conclusions*

> We ran it: 240 runs against Claude Sonnet 5.5, zero errors, about eight
> dollars of API credit.
>
> Two hypotheses are supported. **H4** — every run terminates, and only 3.3%
> ended at the iteration cap, against a threshold we set in advance of ten
> percent. **H5** — compression cuts context by 94%, against a threshold of
> forty percent, with no change in outcomes.
>
> And two are not supported. Here is the table. **Every condition solved
> every task.** All twenty, under all four conditions — including the plain
> single model call. So there was no correctness difference for role
> separation to produce. McNemar p equals 1.00. And the engine costs six
> cents per successful task against one and a quarter cents for a single
> call — **4.8 times the cost, for the same twenty tasks.**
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

**Marco owns these questions:** anything about the numbers, the statistics,
the negative result, and what comes next.

---

## Questions, and who takes them

| Question | Who |
|---|---|
| What is this / why multi-agent? | Gabriel |
| How do the agents talk to each other? | Leo |
| What stops it looping forever? | Leo |
| What are the hidden tests? | Alvin |
| How do you know the benchmark works? | Alvin |
| Why didn't it beat a single model? | Marco |
| What would you do differently? | Marco |
| How much did it cost to run? | Marco |

**Everyone should be able to answer these three**, because they come up
constantly and whoever is nearest will get them:

**"So it didn't work?"**

> It works — it terminates, it compresses, and it judges code by running it.
> What it did not do is beat a single model call on these twenty tasks,
> because a single call already solved all twenty. There was no gap to close.

**"Isn't a negative result bad?"**

> Only if you cannot tell the difference between "no effect" and "we could
> not measure." We can. Our benchmark catches 91% of injected defects, so it
> would have seen a real difference.

**"Did you build this yourselves?"**

> Yes — the engine, the benchmark, the statistics and all 466 tests. It is
> all public on GitHub.

---

## Practical notes

- **Do not read the poster aloud.** The person in front of you can read.
  Say the thing that is *not* written on it.
- **Point at what you are talking about.** Especially Leo on the diagram and
  Marco on the results table — people follow your hand, not your words.
- **If someone walks up mid-presentation**, whoever is speaking finishes
  their column, then Marco gives the thirty-second version:
  > Three AI agents instead of one — a planner, a builder and a reviewer that
  > actually runs the code. We measured whether that beats a single model on
  > twenty programming tasks. It does not, because a single model already
  > solves all twenty — and we can prove our benchmark would have noticed if
  > it did.
- **Nobody apologises for H1 and H3.** Deliver them in the same tone as the
  two that passed. A measured negative result from a validated instrument is
  stronger work than an unmeasured positive claim.
