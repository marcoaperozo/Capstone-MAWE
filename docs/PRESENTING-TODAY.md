# Presenting today

Everything you need in one page: what to say, what to type, and where every
file is. Keep this open on your phone or printed beside you.

---

## The five hypotheses, word for word

Memorise these or read them off this page. Slide 3 shows them in short form;
this is the full wording from the report. The verdicts are on slide 5.

| | Hypothesis | Verdict |
|---|---|---|
| **H1** | Role separation produces more correct software than a single model on the same tasks. | not supported |
| **H2** | Role separation produces better specification coverage. | not yet testable |
| **H3** | The improvement is worth its cost, measured per *successful* task. | not supported |
| **H4** | Every run terminates, and fewer than 10% end by hitting the iteration cap. | **supported** |
| **H5** | Context summarisation cuts prompt size by at least 40% without changing outcomes. | **supported** |

The numbers to quote with each one:

- **H1** — 20/20 solved by the engine, 20/20 by a single model call,
  McNemar p = 1.00
- **H2** — no metric exists; the benchmark scores what a program *does*
- **H3** — $0.060 per success against $0.012, so **4.8 times** the cost
- **H4** — 100,000 adversarial sequences, 0 over cap; **3.3%** cap exits on
  real runs, against a threshold of 10%
- **H5** — **94%** smaller prompts at 80 iterations, against a threshold of
  40%, outcomes unchanged

---

## 0 · Five minutes before you start

Open a PowerShell window and get it ready:

```
cd C:\Users\marco\Documents\MAWE-Capstone
```

Then four things:

1. **Make the font big.** Press `Ctrl` `Shift` `+` four or five times, then
   maximise the window. The demo prints 78-character lines; at the default
   size the back row cannot read them.
2. **Check the internet works.** The live demo calls a real API. If the wifi
   is bad, you will use `--provider mock` instead — see section 1.
3. **Open the deck** — `docs/reports/PROJECT-UPDATE.pptx`.
4. **Decide your order.** Slides first, demo at slide 11 is the normal order.
   If your professor is short on time, run the demo *first* and talk over it
   while it works.

---

## 1 · The live demo

### The command

```
python scripts/live_demo.py "a program that generates and solves a maze" --save
```

**What happens:** about 60 seconds, costs about 10 cents. You will see, in
order:

- the **Product Manager** turning your sentence into a specification with
  11 checks a machine can run;
- the **Developer** writing `maze.py`, about 120 lines;
- the **Code Reviewer** executing all 11 checks in a sandbox and approving;
- a summary: iterations, tokens, cost, and where the files were saved.

### Then run the program the agents just wrote

```
python demo-output\generates-solves-maze\maze.py 10 10
```

An ASCII maze prints, with its solution. That is the strongest ending you
have: a program three AI agents specified, wrote and tested sixty seconds
earlier, running in front of the room.

### If the wifi fails

```
python scripts/live_demo.py --provider mock
```

Free, instant, no internet. **Say out loud that it is a scripted fixture** —
it replays a fixed snake-game transcript and ignores your prompt, so the
header and the output will not match. The mechanism is real; the content is
canned. Do not let that contradiction sit there unexplained.

### What it costs

About **10 cents**. You have roughly **$10.79** of credit. Run it as many
times as you like.

---

## 2 · Slide-by-slide script

Eleven slides, about twelve minutes. You do not need to say all of this —
the bold line in each is the one that matters.

### Slide 1 · Title

> This is the Multi-Agent AI Workflow Engine. The short version of where we
> are: it is built, it is tested, and we have run the experiment against a
> real model. **Four of our five hypotheses are now answered by measurement,
> and two of them came back no.** I will show you both.

### Slide 2 · Project Description

> Most AI coding assistants are one model answering one prompt — a single
> pass to understand, design, write and verify. We split that across three
> agents that mirror a real team: a Product Manager, a Developer, and a Code
> Reviewer.
>
> **The design decision that matters is on the right.** The Reviewer's verdict
> is not the model's opinion of the code. The Product Manager writes checks
> that a machine can execute, and the Reviewer runs them in a sandbox.
> Execution overrides anything a model claims about its own work.

### Slide 3 · Initial Expectation

The slide shows all five in short form. **Read them out in full** — this is
the wording from the report, and it is what you are being graded against:

> We wrote five testable claims down at the start, before building anything.
> That matters, because it stops you redefining success once the results
> arrive. They are:
>
> **H1 — Role separation produces more correct software than a single model
> on the same tasks.**
>
> **H2 — Role separation produces better specification coverage.**
>
> **H3 — The improvement is worth its cost, measured per successful task.**
>
> **H4 — Every run terminates, and fewer than ten percent end by hitting the
> iteration cap.**
>
> **H5 — Context summarisation cuts prompt size by at least forty percent
> without changing outcomes.**
>
> Notice that H4 and H5 have numbers in them — under ten percent, at least
> forty percent. We set those thresholds before we measured, so we could not
> move the goalposts afterwards.
>
> We expected H1 and H3 — correctness and cost — to be the headline.
> **They are. Just not in the direction we expected.**

### Slide 4 · Current State

> Everything in this column is done: the engine, the sandbox, the loop
> policy, compression, the benchmark, the statistics, the live experiment and
> all the documents. 466 tests pass. One line is open, and I will come back
> to it.
>
> Bottom right is the result in one line: **all four conditions solved all
> twenty tasks — including the plain single model call.** Role separation
> produced no measurable gain, at 4.8 times the cost.

*(Expect the first real question here. Hold it — slide 5 answers it.)*

### Slide 5 · What the numbers say

> Here is every hypothesis with its verdict and the evidence.
>
> **H4 is supported.** Every run terminates, and 3.3% ended at the cap —
> the threshold we set was under ten percent.
>
> **H5 is supported.** Compression cut prompt size by 94% at eighty
> iterations — the threshold we set was forty percent — and the ablation
> solved exactly the same tasks, so nothing was lost.
>
> **H1 is not supported.** The engine solved 20 of 20 tasks. A single model
> call also solved 20 of 20. McNemar p equals 1.00.
>
> **H3 is not supported.** Six cents per successful task against one and a
> quarter cents — 4.8 times the cost, for the same twenty tasks.
>
> **H2 we could not test**, and I will come back to why on the next slide.
>
> **The important part is why we call this a ceiling effect rather than a
> failed design.** We injected defects into working solutions and checked our
> benchmark noticed: it caught 91% of them. So the benchmark would have
> registered a real difference. There was none to register — every condition
> scored 100%. These twenty tasks are not hard enough for a current model to
> need help with them. That is a finding about the tasks as much as about our
> architecture, and we say so in the report.

### Slide 6 · Remaining Areas of Concern

> Four things are open, and none of them invalidate the result.
>
> **H2 has no metric** — and this is the one that is not about money or time.
> Our benchmark scores what a program does. Nothing in it scores whether the
> specification covered what was asked for. Answering H2 means writing code
> that does not exist yet.
>
> **The benchmark saturated.** With everything at 100%, no statistical test
> can separate the conditions. Testing H1 and H3 properly needs harder tasks,
> not more runs.
>
> And we only tested one model. A weaker model might well show the gap we
> expected.

### Slide 7 · Activities and Time Logs

> Here is the work by phase. Design and coding was the largest block at 52
> hours, testing and integration 38.
>
> On the right is what the repository actually records: 40 commits, about
> 18,000 lines across the engine, the tests, the scripts and the documents,
> and the four milestones.
>
> *(Note: the hours are your estimates — the footnote on the slide says so.
> If he asks how you tracked them, say honestly that you reconstructed them
> by phase from the commit history.)*

### Slide 8 · Technical Lessons Learned

> The single most valuable decision was making the judge run the code. A
> reviewer that only reads code is grading the model's prose. One that
> executes it is grading the program.
>
> Second: we hid the tests. 181 tests no agent ever sees. Otherwise you are
> just measuring how well an agent writes to a test it can read.
>
> **Third, and the one I would tell anyone doing this: validate your
> instrument before you trust it.** Our negative result would be worthless
> without that 91% figure — we could not tell a saturated benchmark from a
> blind one.
>
> And on the right: we audited the paid path before paying for it. That
> found three real problems — a changed SDK, a price table that was 50% too
> high, and a 240-run sweep with no checkpoint. All three would otherwise
> have been discovered by burning money.

### Slide 9 · Managerial Lessons Learned

> What worked: writing the hypotheses down first, weekly milestones each with
> something that runs, and generating every document from one findings file
> so no figure is ever typed by hand into a poster.
>
> What did not: the work concentrated on one person more than we planned. An
> integrated engine does not divide across four people the way a feature list
> does. And we left the live run until the final weeks — it worked, but if
> the API path had been broken we would have had no time.

### Slide 10 · Recommendations

> Four, matching what you asked for. Pick a topic that can be answered with a
> number. Put every vendor call behind one adapter, because SDKs change under
> you. Split by deliverable, not by file. And do the expensive work early —
> anything you cannot fix by working harder should be done before halfway.
>
> **And one more: budget time to write up a result you did not want. Ours
> took longer to explain than to produce.**

### Slide 11 · Where this finishes

> Done: the engine, the benchmark, 466 tests, 240 live runs, full statistics
> and every document.
>
> **The claim we will defend is this:** we built an engine that provably
> terminates, compresses its own history by 94%, and judges code by running
> it. Measured against a current model on twenty tasks, it bought no
> correctness that a single call did not already have. And we can show our
> benchmark would have caught a difference if one existed.
>
> Let me show you it working.

*(Then run the demo.)*

---

## 3 · Where everything is

All paths are under `C:\Users\marco\Documents\MAWE-Capstone`.

### The hypothesis data

| What | Where |
|---|---|
| **Every figure in the deck, poster and report** | `docs/reports/findings.json` |
| **The 240 live runs** (H1, H3) | `docs/results/live-sweep.json` and `.csv` |
| What the results mean, in plain English | `docs/results/README.md` |
| The full written report | `docs/reports/FINAL-REPORT.md` / `.pdf` |

`live-sweep.csv` opens in Excel. That is the one to show if he asks to see
the raw data — one row per run, 240 rows, with condition, task, tokens, cost
and whether the hidden tests passed.

### The scripts that produced each answer

| | Hypothesis | Script |
|---|---|---|
| H1, H3 | correctness and cost | `scripts/week11_experiment.py` |
| H4 | the loop always terminates | `scripts/week6_loop_stress.py` |
| H5 | compression | `scripts/week7_memory_check.py` |
| all | the statistics and verdicts | `scripts/week12_final_check.py` |

To re-run the free ones in front of him:

```
python scripts/week6_loop_stress.py
```

```
python scripts/how_we_test.py
```

Both cost nothing and need no internet. **Do not** re-run
`week11_experiment.py` — that is the $8.42 sweep, and its results are
already saved.

### Where the demo saves its programs

```
C:\Users\marco\Documents\MAWE-Capstone\demo-output\
```

One folder per demo, named after your prompt. A maze run creates:

```
demo-output\generates-solves-maze\maze.py
demo-output\generates-solves-maze\REQUEST.txt
```

`REQUEST.txt` holds the exact sentence you typed, so you can always tell
which run produced which program. The folder only appears when you pass
`--save`.

To open it in Explorer during the presentation:

```
explorer demo-output
```

### The code itself

| What | Where |
|---|---|
| The engine and the three agents | `src/mawe/` |
| The sandbox that executes generated code | `src/mawe/sandbox/` |
| The 20 benchmark tasks and 181 hidden tests | `benchmarks/` |
| 466 tests | `tests/` |
| Everything, public | github.com/marcoaperozo/Capstone-MAWE |

---

## 4 · Questions you will get

**"So your system does not work?"**

> It works. It does what it was built to do: it terminates, it compresses, and
> it judges code by running it rather than by reading it. What it did not do
> is beat a single model call on these twenty tasks — because a single model
> call already solved all twenty. There was no gap left to close.

**"How do you know your benchmark is not just broken?"**

> We tested it. We took working solutions, injected defects into them, and
> checked the benchmark noticed — it caught 91%. We also confirmed every task
> is solvable and that a program which does nothing fails all of them. That is
> why we can treat "no difference" as a finding rather than as a blind spot.

**"Why did you not just use harder tasks?"**

> That is exactly the right question, and it is our main recommendation for
> anyone continuing this. We chose the tasks before we knew where the ceiling
> was. Finding the ceiling is itself the result.

**"Is the demo real or is it recorded?"**

> Real. It is calling the model right now — that is why there are pauses. I
> can change the prompt to anything you want and run it again.

*(If he takes you up on that: just type a new prompt in quotes. It costs ten
cents. Pick something with an edge case in it.)*

**"How did you track the hours?"**

> We reconstructed them by phase from the commit history. The repository
> records commits and artifacts, not clock time, so those are our estimates
> and the slide says so.

**"Why is the loop proved on simulated sequences and not real runs?"**

> Because the claim is that *no* reachable sequence exceeds the cap, and you
> cannot establish that from 240 runs. We drove a hundred thousand randomised
> adversarial sequences through the real loop policy. The live runs then
> confirmed it in practice — 3.3% ended at the cap, against a clause requiring
> under 10%.

---

## 5 · The two things to remember

1. **Do not apologise for H1 and H3.** A measured negative result from a
   validated instrument is a stronger piece of work than an unmeasured
   positive claim. Say it in the same tone as the two that passed.

2. **The mutation score is your shield.** 91%. Whenever anyone doubts the
   negative result, that is the number that turns "we found nothing" into
   "there was nothing to find".
