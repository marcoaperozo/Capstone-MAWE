# Phase 4 results

Each sweep writes a `.json` (every run, plus the metadata that produced it) and
a `.csv` (the same rows, for a spreadsheet). The analysis is re-runnable from
the JSON without touching an API:

```bash
python scripts/week11_experiment.py --analyse docs/results/live-sweep.json
```

## What is here

| file | provider | measures a model? |
|---|---|---|
| `live-sweep.json` | `claude-sonnet-5-5` | **yes** |
| `fixture-sweep.json` | `bench.oracle` fixture | no |

Both are 240 runs — 4 conditions x 20 tasks x 3 repetitions — and they answer
different questions.

`live-sweep.json` is the experiment: a real model, run on 28 November 2026,
0 errors, $8.42 at $2/$10 per Mtok. It carries `measures_a_model: true`, the
model id and the rates used for the cost column. The report and the deck are
generated from it.

`fixture-sweep.json` answers a question that has to be settled first: does the
pipeline detect anything at all? Its provider is a fixture with known answers,
so a condition's result is decided in advance, and the comparison is expected
to separate a deliberately weak condition from a strong one. It does. That is
why a null result in the live sweep can be read as "no difference" rather than
"no instrument". Its `measures_a_model` is `false` and its numbers say
**nothing** about any model's ability.

## Reading a row

Each row records two independent things, and the distinction is the point:

- what the condition *claimed* — `status`, `termination_reason`, `iterations`;
- what the hidden tests *measured* — `pass_rate`, `success`.

A run can be `approved` by the engine's own Reviewer and still have
`success: false`. That is the benchmark doing its job.
