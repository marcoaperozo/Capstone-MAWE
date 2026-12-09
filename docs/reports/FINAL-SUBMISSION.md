# Multi-Agent AI Workflow Engine

### Simulating an Autonomous Software Development Team

**Final project report** · Capstone, Southwest Minnesota State University

Marco Perozo · Gabriel Marte · Lewdy Aquino · Alvin Almonte

December 2026

| | |
|---|---|
| **Source code** | https://github.com/marcoaperozo/Capstone-MAWE |
| **Live demo** | https://youtu.be/zyweDj4HSQQ  (QR code on this page) |

---

## 1. Project Title

**Multi-Agent AI Workflow Engine (MAWE): Simulating an Autonomous Software
Development Team.**

A controlled study of whether separating an AI coding assistant into three
specialised agents — Product Manager, Developer and Code Reviewer — produces
more correct software than a single model, and what that separation costs.

---

## 2. Project Overview

MAWE takes a plain-English software request and returns a working, reviewed
program. It does this by splitting the work across three agents that mirror
the roles on a real software team, running on a LangGraph state graph:

- a **Product Manager** agent turns the request into a structured
  specification, including acceptance criteria that a machine can execute;
- a **Developer** agent implements that specification as source files;
- a **Code Reviewer** agent executes the result in a sandbox and returns a
  structured verdict with severities and specific issues.

If the Reviewer rejects the work, control returns to the Developer with the
reasons attached, and the loop runs again until the code is approved or a
safety condition stops it.

The engine writes Python and JavaScript. Every agent message, every version
of the specification, every file with its hash, every review verdict and
every token count is persisted, so any run can be reconstructed and audited
after the fact.

The project is not only the engine. It is also the experiment built to
evaluate it: a benchmark of 20 tasks carrying 181 hidden tests, four
experimental conditions, and 240 runs against a real model. The engine is
the apparatus; the measurement is the contribution.

---

## 3. Background and Problem Statement

Large language models write competent code, and the tools built on them —
GitHub Copilot, ChatGPT, Cursor — have moved quickly from autocomplete to
whole-file and whole-feature generation. Their structure, however, has
stayed the same: a single model receives a request and produces code in one
pass.

That single pass collapses three distinct activities. The same model that
decides *what* to build also builds it and also judges whether the result is
correct. In a human team those roles are deliberately separated, because the
person who wrote the code is the worst-placed person to decide whether it
meets the requirement. Nobody checks anybody.

A line of recent work — AutoGen, MetaGPT, ChatDev, AgentCoder — proposes
multi-agent architectures as the answer, assigning roles to separate model
instances that communicate. These systems demonstrate that the structure is
*buildable*. What they largely do not establish is that it *helps*:
published comparisons tend to pit a multi-agent system against a weaker
baseline, measure on benchmarks the models may have seen in training, or
omit cost entirely.

Three problems follow, and this project addresses all three.

**First, the comparison is usually not controlled.** If a multi-agent system
is compared against a single model with a different prompt, a different
temperature, or a different model entirely, any difference observed cannot
be attributed to role separation.

**Second, the reviewer is usually circular.** If a language model judges code
written by a language model, the system grades its own work, and the verdict
is an opinion rather than evidence.

**Third, cost is usually omitted.** A multi-agent system makes several model
calls where a single model makes one. A system that is marginally more
correct and five times more expensive may not be an improvement at all, and
the literature rarely reports enough to tell.

---

## 4. Project Goal, Objectives and Scope

### Goal

Determine whether a role-based multi-agent workflow produces more correct
and more requirement-compliant software than a single language model on the
same tasks — and at what cost in tokens and money.

### Research question

> Does a role-based multi-agent workflow (PM → Developer → Reviewer, with an
> iteration loop) produce more correct and more requirement-compliant
> software than a single LLM on the same task, and at what cost?

Two secondary questions follow from building such a system at all:
(a) how to reliably prevent infinite review-and-fix loops without sacrificing
quality, and (b) how to manage conversational memory so that long runs stay
within a model's token limits.

### Objectives

1. Build a working three-agent engine on a state graph with a bounded
   revision loop.
2. Ground the Reviewer's verdict in execution rather than model opinion.
3. Guarantee termination under adversarial conditions.
4. Keep context bounded as iterations accumulate.
5. Build a benchmark whose sensitivity is measured, not assumed.
6. Run a controlled four-condition comparison and report the result
   honestly, including the cost per *successful* task.

### Scope

**In scope.** Small-to-medium self-contained programming tasks in Python and
JavaScript; functional correctness measured by hidden tests; token and dollar
cost; termination behaviour; context growth.

**Out of scope.** Code style, security auditing and long-term
maintainability; multi-file projects with external dependencies; tasks
requiring network access or installation steps; human evaluation of output
quality; production deployment and concurrency.

---

## 5. Target Users and Stakeholders

| Stakeholder | Interest in the project |
|---|---|
| **Software engineering researchers** | A controlled, reproducible comparison of multi-agent versus single-model code generation, with cost reported — and a benchmark with a measured defect-detection rate they can reuse. |
| **Engineering teams evaluating AI tooling** | Evidence on whether a multi-agent orchestration layer is worth its cost for routine programming tasks, rather than vendor claims. |
| **Developers building agent systems** | A reference implementation of loop prevention, execution-grounded review and context compression — the three problems that appear as soon as agents iterate. |
| **Educators and students** | A worked example of a capstone that treats a negative result as a finding rather than a failure, with the instrument validated before the result was trusted. |
| **The project team and faculty advisor** | Completion of the capstone requirement, with four milestones and a defensible conclusion. |

The engine's direct user is a developer at a command line or a small API. It
is a research instrument rather than a product, and it is deliberately not
positioned as a replacement for an existing assistant.

---

## 6. Hardware and Software Requirements

### Hardware

| | Minimum | Recommended |
|---|---|---|
| CPU | Dual-core | Quad-core |
| RAM | 8 GB | 16 GB |
| Disk | 10 GB free | 20 GB SSD |
| GPU | **None required** | — |

No GPU is needed at any point. All model inference is remote, through a
provider API; the local machine orchestrates, executes generated code in a
subprocess and writes to a database.

### Software

| Layer | Technology |
|---|---|
| Language | Python 3.11+ (tested on 3.11, 3.12 and 3.13) |
| Orchestration | LangGraph (state graph) |
| Model providers | Anthropic API (`claude-sonnet-5-5` for all reported results); OpenAI-compatible and mock providers behind the same interface |
| Generated-code runtime | CPython for Python targets, Node.js 20+ for JavaScript targets |
| Sandbox | Subprocess with timeout and path containment |
| Persistence | SQLAlchemy; SQLite in development, PostgreSQL 15+ supported |
| API (optional) | FastAPI + Uvicorn |
| Testing | pytest; 466 automated tests across 15 modules |
| CI | GitHub Actions |
| Configuration | python-dotenv |

### Operational cost

The full 240-run experiment cost **$8.42** in API credit. A single demo run
costs roughly **4 to 10 cents** and completes in under a minute. The project
budget allowed USD 50–150 for the semester; actual spend was well inside it.

---

## 7. Database Design

Every artefact the engine produces is persisted. This is what makes a run
auditable after the fact and what makes the experimental results
reproducible rather than anecdotal.

### Tables

Ten tables in third normal form:

`users` · `projects` · `agents` · `benchmark_tasks` · `runs` · `messages` ·
`specifications` · `code_artifacts` · `reviews` · `memory_summaries` ·
`evaluation_results`

### Relationships

```
USER ──< PROJECT ──< RUN ──< MESSAGE >── AGENT
                      │
                      ├──< SPECIFICATION
                      ├──< CODE_ARTIFACT
                      ├──< REVIEW
                      ├──< MEMORY_SUMMARY
                      └──< EVALUATION_RESULT

BENCHMARK_TASK ──< RUN
```

### Columns that carry design weight

| Column | Why it exists |
|---|---|
| `runs.mode` | `multi_agent` or `single_model` — the same schema stores both the engine and its baselines, so conditions are comparable by construction rather than by post-hoc alignment. |
| `runs.termination_reason` | `approved`, `iteration_cap`, `no_progress`, `oscillation` or `error`. This column *is* the termination evidence: hypothesis H4 is answered by aggregating it. |
| `code_artifacts.content_hash` | SHA-256 of the generated files. Comparing hashes between iterations is how no-progress is detected — if the Developer returns byte-identical code after a rejection, the loop is going nowhere and is stopped. |
| `messages.prompt_tokens` / `completion_tokens` | Token counts per message, aggregated per run. Cost per successful task — the measure hypothesis H3 is stated in — is computed from these. |
| `memory_summaries` | The compressed form of older iterations. Keeping both the summary and the raw messages means compression can be audited rather than trusted. |

The schema is deliberately provider-agnostic and mode-agnostic: a single-model
baseline run writes the same tables as a full engine run, with no special
cases.

---

## 8. Project's Assumptions, Constraints and Risks

### Assumptions

1. **The model provider is stable enough to compare against.** All reported
   results use one model, `claude-sonnet-5-5`, at a fixed temperature. If the
   provider changes the model behind that identifier, the numbers describe a
   model that no longer exists.
2. **Hidden tests are a valid proxy for correctness.** The project measures
   whether a program behaves correctly, and treats that as the definition of
   a solved task.
3. **The benchmark tasks were not in the model's training data in a form
   that trivialises them.** This cannot be verified directly; it is partly
   mitigated by writing the tasks and their tests specifically for this
   project.
4. **Three repetitions per task-condition pair capture enough run-to-run
   variance** to distinguish a stable result from noise.

### Constraints

| Constraint | Consequence |
|---|---|
| Twelve-week semester | The experiment ran in week 10 of 12, leaving no room to respond to what it found. |
| USD 50–150 API budget | 240 runs, not 2,400. Fewer repetitions than ideal. |
| No GPU, no local model | Every run depends on an external API and its latency and availability. |
| Sandbox is a subprocess, not a container | Adequate for trusted-ish generated code with a timeout; not a security boundary against deliberately hostile code. |
| Stdlib only — no install step in the sandbox | Benchmark tasks cannot use third-party packages. |

### Risks, and how each was handled

| Risk | Mitigation | Outcome |
|---|---|---|
| **Infinite review-and-fix loops** — the central engineering risk of any iterating agent system. | Four independent mechanisms: hard iteration cap, severity threshold, no-progress detection by code hash, fallback routing. | 100,000 randomised adversarial sequences, none failed to terminate. |
| **Context growth exceeding the model's limit on long runs.** | Rolling summarisation of older iterations; latest specification, code and review kept in full. | 93.7% reduction at 80 iterations, never over budget. |
| **A circular reviewer** — a model grading a model, producing opinion rather than evidence. | The PM writes machine-executable acceptance checks; the Reviewer runs them in a sandbox; execution overrides model claims. Scoring is additionally decoupled via hidden tests the agents never see. | Verdicts are grounded in execution. |
| **A benchmark too insensitive to detect a real difference** — the risk that would have made the entire result meaningless. | Mutation testing: defects injected into working solutions, checking the benchmark noticed. Plus a stub-solution floor check and a reference-solution ceiling check. | 91.4% of injected defects detected. |
| **Generated code escaping its directory or hanging.** | Path containment on every write, 10-second subprocess timeout, trimmed child environment, output truncation at 20,000 characters. | 240 runs, zero errors, zero escapes. |
| **A null result with no interpretation.** | Validating the instrument *before* trusting the result, so "no effect" could be distinguished from "could not measure". | The null result is reportable as a ceiling effect. |

---

## 9. Methodology

### Architecture

Six layers: orchestration (LangGraph state graph), agents (role prompts and
tools), safety (iteration caps and exit conditions), memory (rolling
summarisation and pruning), persistence (SQLAlchemy), and evaluation
(benchmark against baselines).

### The state graph

```
START → PM.plan → Dev.implement → Reviewer.review
   ├── approve                        → finalize           → END
   ├── reject ∧ iter < max ∧ progress → Dev.implement
   └── reject ∧ (iter = max ∨ no progress) → finalize_with_warnings → END
```

### Grounding review in execution

The design decision that distinguishes this system: the Product Manager's
specification contains acceptance criteria expressed as checks a machine can
run. The Reviewer executes them in a sandbox and reports what happened. A
model's assertion that its code is correct carries no weight against an
execution result that says otherwise.

### Loop prevention — four mechanisms

1. **Hard iteration cap** (default 5).
2. **Severity threshold** — only `critical` and `major` issues block
   approval, so cosmetic complaints cannot cause an endless loop.
3. **No-progress detection** — SHA-256 of generated files compared across
   iterations; repeated issue signatures detected; oscillation between two
   states detected.
4. **Fallback routing** — when a stop condition fires, the run finalises with
   warnings rather than erroring or hanging.

### Memory management

Latest specification, latest code and latest review are kept in full. Older
iterations are summarised into a compact progress log stored in
`memory_summaries`. All raw messages are persisted regardless of what the
prompt contains, so compression is auditable.

### Experimental method

Four conditions, same model and temperature throughout, so that any observed
difference is attributable to architecture:

| | Condition |
|---|---|
| **A** | Single model call |
| **B** | Single model with self-refinement (isolates iteration from role separation) |
| **C** | Full MAWE engine |
| **C′** | Engine with summarisation disabled (ablation) |

Condition B exists for a specific reason: without it, a difference between a
single call and the engine could be explained by iteration alone rather than
by role separation. B iterates without separating roles.

20 tasks × 4 conditions × 3 repetitions = **240 runs**.

### Benchmark validation

The benchmark was validated before any result from it was trusted:

- **Ceiling check** — reference solutions pass: 20 / 20 tasks.
- **Floor check** — a stub that does nothing fails: 0 / 20 tasks solved, 5 of
  181 tests passing by coincidence.
- **Sensitivity check** — defects injected into working solutions are
  detected **91.4%** of the time.

---

## 10. Project Timeline

| Phase | Weeks | Dates | Deliverable | Milestone |
|---|---|---|---|---|
| 1 · Setup and prototyping | 1–2 | Sep 21 – Oct 4 | Two-agent communication pipeline | **M1** |
| 2 · Role implementation | 3–5 | Oct 5 – Oct 25 | PM / Developer / Reviewer prompts and hand-offs | **M2** |
| 3 · Memory and state | 6–8 | Oct 26 – Nov 15 | Summarisation and loop prevention | **M3** — engine v1.0 |
| 4 · Testing and evaluation | 9–12 | Nov 16 – Dec 13 | Benchmark against single-model baselines, final report | **M4** |

All four milestones were met. The live experiment ran on November 28, in
week 10 — a scheduling fact discussed under Limitations below, because it
determined what the project could do about what it found.

---

## 11. Experimental Evaluation

### Hypotheses

| | Hypothesis | Verdict |
|---|---|---|
| **H1** | Role separation produces more correct software than a single model on the same tasks. | **Not supported** |
| **H2** | Role separation produces better specification coverage. | **Not yet testable** |
| **H3** | The improvement is worth its cost, measured per *successful* task. | **Not supported** |
| **H4** | Every run terminates, and fewer than 10% end by hitting the iteration cap. | **Supported** |
| **H5** | Context summarisation cuts prompt size by at least 40% without changing outcomes. | **Supported** |

### Benchmark

20 tasks — 7 easy, 8 medium, 5 hard; 12 Python, 8 JavaScript — carrying
**181 hidden tests that no agent ever sees**. Hidden tests matter: if the
agents could read the tests, the experiment would measure how well a model
writes to a visible target rather than whether it solved the problem.

### Primary result

240 runs against `claude-sonnet-5-5`, zero errors, $8.42 total.

| Condition | Solved | Mean iterations | Mean tokens | $ / success |
|---|---|---|---|---|
| **A** — Single model | 20 / 20 | 1.00 | 1,571 | **$0.012** |
| **B** — Self-refinement | 20 / 20 | 1.12 | 3,484 | **$0.022** |
| **C** — MAWE engine | 20 / 20 | 1.22 | 11,996 | **$0.060** |
| **C′** — No summarisation | 20 / 20 | 1.08 | 10,899 | **$0.055** |

**Every condition solved every task.** There were zero discordant pairs
between conditions, so McNemar's test returns p = 1.00 after Holm correction
— the conditions succeeded on exactly the same tasks.

**H1 is not supported.** There was no correctness difference for role
separation to produce.

**H3 is not supported.** The engine costs **4.8×** what a single model call
costs per successful task, for an identical outcome.

### Termination (H4)

| Configuration | Runs | Exited at cap | Worst case |
|---|---|---|---|
| Default, cap 5 | 25,000 | 0.02% | 5 |
| Cap 1 | 25,000 | 47.0% | 1 |
| Cap 20 | 25,000 | 0.0% | 8 |
| Detectors off, cap 5 | 25,000 | 2.2% | 5 |

100,000 randomised adversarial review sequences across four configurations.
**None failed to terminate; none exceeded its cap.** In the 120 live engine
runs, 4 ended at the iteration cap — **3.3%**, against a pre-registered
threshold of 10%.

Note the "detectors off" row: with no-progress and oscillation detection
disabled, cap exits rise from 0.02% to 2.2%. The detectors are doing real
work, not decorating a cap that would have sufficed alone.

### Context compression (H5)

At 80 iterations, an uncompressed revision history reaches **52,494 tokens**.
Compressed, it is **3,316** — a **93.7% reduction**, inside a 4,000-token
budget, against a threshold of 40% set in advance. Conditions C and C′ solve
exactly the same tasks, so the reduction costs nothing in outcomes.

### Why H2 could not be answered

H2 concerns specification *coverage* — whether the produced software
addresses everything the request asked for, as distinct from whether it runs
correctly. The hidden tests score behaviour. Nothing in the benchmark scores
whether the specification covered the request. Answering H2 requires a
coverage metric that does not currently exist, and building one is new work
rather than another run.

Reporting H2 as untestable rather than unsupported is a deliberate
distinction: the hypothesis was not refuted, it was never measured.

### Reproducibility

Every run is written to `docs/results/live-sweep.json` with the metadata that
produced it. The entire statistical analysis re-runs offline, with no API key
and no cost:

```
python scripts/week11_experiment.py --analyse docs/results/live-sweep.json
```

---

## 12. Discussion

### The result, stated plainly

The engine works. It terminates under adversarial conditions, compresses its
own history by 93.7%, and grounds its review in execution rather than model
opinion. It did not produce more correct software than a single model call,
and it cost 4.8× as much per successful task.

### Why this is a ceiling effect rather than a refutation

A null result is worth something only if "no effect" can be distinguished
from "could not measure." That distinction is the reason for the mutation
testing.

The benchmark detects 91.4% of injected defects. Had role separation produced
a real correctness difference, the benchmark would have registered it. It
registered nothing, because **every condition scored 100%** — there was no
remaining gap to close. The experiment did not fail to find a difference; the
difference had no room to exist.

This is therefore a finding about the *tasks* at least as much as about the
architecture. Twenty small-to-medium self-contained programming problems are
not hard enough for a current frontier model to need help with them. The
instrument is sound; the stimulus was too weak.

An honest limit on the claim: with 20 tasks at 100% in every condition, the
95% confidence interval on each success rate runs from 0.84 to 1.00. A
difference smaller than the ceiling is not excluded. The claim is that this
experiment could not distinguish the conditions on these tasks — not that the
conditions are equivalent.

### What the project contributes

1. **A controlled comparison with cost reported.** Four conditions, one
   model, one temperature, with condition B isolating iteration from role
   separation — and cost per *successful* task as the unit, which is the
   measure that matters to anyone deciding whether to adopt such a system.
2. **A validated benchmark.** 20 tasks, 181 hidden tests, with a measured
   defect-detection rate rather than an assumed one. Reusable.
3. **Practical loop-prevention patterns.** Four mechanisms, stress-tested
   against 100,000 adversarial sequences, with evidence that the detectors
   contribute beyond the cap.
4. **A memory strategy with an ablation.** Compression measured against a
   condition with compression disabled, so the claim that it costs nothing in
   outcomes is tested rather than asserted.
5. **Evidence-grounded review as a design pattern.** Specification-as-
   executable-checks is the mechanism that breaks the circularity of a model
   judging a model.

### Limitations

- **Task difficulty.** The central limitation. These tasks are too easy to
  discriminate between architectures with a current model.
- **Repetitions.** Three per task-condition pair. More would narrow the
  confidence intervals.
- **One model.** Results are specific to `claude-sonnet-5-5`. A weaker model
  might well show the correctness gap this experiment could not.
- **Functional correctness only.** Style, security and maintainability are
  unmeasured, and role separation might help most precisely there.
- **The LLM reviewer is fallible.** Mitigated by decoupling scoring from it
  via hidden tests, but the review loop itself still depends on it.
- **Sandbox is not a security boundary.** A subprocess with a timeout and
  path containment, not a container or VM.
- **Schedule.** The decisive experiment ran in week 10 of 12. There was no
  time to act on its finding.

### What would finish this

The next step is not more runs — it is harder tasks. Specifically:

1. **A harder benchmark.** Multi-file tasks, ambiguous or
   under-specified requirements, tasks with interacting constraints — work
   where a single pass plausibly fails and there is a gap for role separation
   to close.
2. **A specification-coverage metric**, to make H2 testable: scoring whether
   the produced software addresses everything the request asked for, not only
   whether it runs.
3. **Weaker models.** If role separation compensates for model capability,
   the effect should appear as capability drops — and that is a directly
   testable prediction this result implies.

### What we would do differently

Run the experiment early against a crude benchmark, then improve the
benchmark — rather than perfecting the benchmark and running once at week 10.
The ceiling effect was discoverable in week 4 with twenty tasks and no
validation at all. Discovering it then would have left eight weeks to build
the harder benchmark the result calls for, and the project would have
answered H1 instead of explaining why it could not.

---

## 13. Links

| | |
|---|---|
| **Source code repository** | https://github.com/marcoaperozo/Capstone-MAWE |
| **Live demo** | https://youtu.be/zyweDj4HSQQ |

All 240 runs, the benchmark, the statistical analysis and the 466 automated
tests are public in the repository and re-runnable without an API key.

---

## References

Chen, M., Tworek, J., Jun, H., Yuan, Q., Pinto, H. P. de O., Kaplan, J., …
Zaremba, W. (2021). *Evaluating large language models trained on code.*
arXiv:2107.03374.

Hong, S., Zhuge, M., Chen, J., Zheng, X., Cheng, Y., Zhang, C., … Wu, C.
(2023). *MetaGPT: Meta programming for a multi-agent collaborative
framework.* arXiv:2308.00352.

Huang, D., Bu, Q., Zhang, J. M., Luck, M., & Cui, H. (2023). *AgentCoder:
Multi-agent-based code generation with iterative testing and optimisation.*
arXiv:2312.13010.

Jimenez, C. E., Yang, J., Wettig, A., Yao, S., Pei, K., Press, O., &
Narasimhan, K. (2024). *SWE-bench: Can language models resolve real-world
GitHub issues?* In *Proceedings of ICLR 2024.*

Madaan, A., Tandon, N., Gupta, P., Hallinan, S., Gao, L., Wiegreffe, S., …
Clark, P. (2023). *Self-Refine: Iterative refinement with self-feedback.* In
*Advances in Neural Information Processing Systems, 36.*

Qian, C., Liu, W., Liu, H., Chen, N., Dang, Y., Li, J., … Sun, M. (2024).
*ChatDev: Communicative agents for software development.* In *Proceedings of
ACL 2024.*

Wu, Q., Bansal, G., Zhang, J., Wu, Y., Li, B., Zhu, E., … Wang, C. (2023).
*AutoGen: Enabling next-gen LLM applications via multi-agent conversation.*
arXiv:2308.08155.
