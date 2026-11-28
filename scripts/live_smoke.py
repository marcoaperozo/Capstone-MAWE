"""The first real API call - deliberately tiny, before anything expensive.

    python scripts/live_smoke.py
    python scripts/live_smoke.py --task fizzbuzz

Three steps, each one a gate on the next:

1. one raw call to the API, to prove the key, the model name and the network
   work. A few hundred tokens.
2. one full engine run on one benchmark task, scored by the hidden tests, to
   prove the whole pipeline survives a real model: a Product Manager that
   writes its own spec, a Developer whose output nobody scripted, a Reviewer
   reading real sandbox evidence.
3. a projection of what the full sweep will cost, extrapolated from what step
   2 actually used.

Step 3 is the reason this script exists. `week11_experiment.py` prints an
estimate from an assumed 1800 tokens per call, chosen to be pessimistic
because nothing better was available before a real model had ever run. One
measured run replaces that guess with arithmetic, and the difference between
"about $20, maybe" and a figure derived from observed token counts is the
difference between deciding and hoping.

Everything here costs money. The totals are printed as they accrue.
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from mawe.bench import select  # noqa: E402
from mawe.bench.experiment import pricing_for, run_one  # noqa: E402
from mawe.bench.seed import seed  # noqa: E402
from mawe.config import Settings  # noqa: E402
from mawe.db import make_engine  # noqa: E402
from mawe.engine import Engine  # noqa: E402

LINE = "=" * 78


def money(amount: float) -> str:
    """Cents, where dollars would round an honest number to $0.00."""
    if amount < 0.01:
        return f"{amount * 100:.2f} cents"
    return f"${amount:.4f}"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", default="anthropic",
                        choices=["anthropic", "openai"])
    parser.add_argument("--task", default="fizzbuzz",
                        help="which benchmark task to run end to end")
    parser.add_argument("--reps", type=int, default=3,
                        help="repetitions the projection should assume")
    parser.add_argument("--max-iterations", type=int, default=5)
    args = parser.parse_args(argv)

    print(LINE)
    print("LIVE SMOKE TEST - this spends real money, a few cents of it")
    print(LINE)

    # --------------------------------------------------- 1. the raw call
    from mawe.llm import get_provider
    from mawe.llm.base import ProviderError

    try:
        provider = get_provider(args.provider)
    except ProviderError as exc:
        print(f"\n  cannot start: {exc}")
        print("\n  Put your key in a file called .env in the project root:")
        print("      MAWE_PROVIDER=anthropic")
        print("      ANTHROPIC_API_KEY=sk-ant-...")
        return 2

    pricing = pricing_for(args.provider, provider.model)
    print(f"\n  provider : {provider.name}")
    print(f"  model    : {provider.model}")
    print(f"  pricing  : {pricing.label}")

    print("\n  [1/3] one raw call ...", end=" ", flush=True)
    started = time.time()
    try:
        reply = provider.complete(
            "You are a test harness. Answer in exactly one short sentence.",
            "Reply with the word READY and nothing else.")
    except Exception as exc:
        print("FAILED")
        print(f"        {type(exc).__name__}: {exc}")
        print("\n  Nothing further was attempted. Fix this before the sweep.")
        return 1

    call_cost = pricing.cost(reply.prompt_tokens, reply.completion_tokens)
    print(f"ok  ({time.time() - started:.1f}s)")
    print(f"        reply  : {reply.text.strip()[:60]!r}")
    print(f"        tokens : {reply.prompt_tokens} in, "
          f"{reply.completion_tokens} out")
    print(f"        cost   : {money(call_cost)}")
    if reply.meta.get("temperature_applied") is False:
        print("        note   : this API has no temperature parameter; the "
              "setting is not applied")

    # ------------------------------------------- 2. one full engine run
    tasks = select(slugs=[args.task])
    if not tasks:
        print(f"\n  no such task: {args.task}")
        return 2
    task = tasks[0]

    print(f"\n  [2/3] one full engine run on '{task.slug}' "
          f"({task.difficulty}, {task.language}) ...")
    print("        three agents, a sandbox, and however many iterations it "
          "takes.")
    print("        this is the slow part.", flush=True)

    db = make_engine("sqlite://")
    task_ids = seed(db)
    settings = Settings(max_iterations=args.max_iterations,
                        sandbox_timeout_s=10)
    engine = Engine(provider=get_provider(args.provider), settings=settings,
                    database_url="sqlite://")

    started = time.time()
    row = run_one("C", engine, task, 1, pricing=pricing,
                  benchmark_task_id=task_ids.get(task.slug))
    elapsed = time.time() - started

    if row.error:
        print(f"        FAILED after {elapsed:.0f}s")
        print(f"        {row.error}")
        print("\n  The pipeline does not survive a real model yet. The raw "
              "call worked, so\n  this is the engine, not the key. Do not "
              "start the sweep.")
        return 1

    verdict = "SOLVED" if row.success else "not solved"
    print(f"        {verdict} in {elapsed:.0f}s, "
          f"{row.iterations} iteration(s), ended '{row.termination_reason}'")
    print(f"        hidden tests : {row.hidden_tests_passed}"
          f"/{row.hidden_tests_total}")
    print(f"        tokens       : {row.prompt_tokens:,} in, "
          f"{row.completion_tokens:,} out")
    print(f"        cost         : {money(row.cost_usd)}")

    if not row.success:
        # Not a failure of the harness. A real model missing some hidden
        # tests on one task is an ordinary result, and it is the thing the
        # experiment exists to measure - it just must not be mistaken here
        # for the pipeline being broken.
        print("        (the pipeline ran correctly; the model simply did not "
              "pass every\n         hidden test on this task, which is a "
              "result, not a fault)")

    # ------------------------------------------------- 3. the projection
    all_tasks = select()
    print("\n  [3/3] projected cost of the full sweep")
    print(f"        {len(all_tasks)} tasks x {args.reps} reps x 4 conditions "
          f"= {len(all_tasks) * args.reps * 4} runs")

    # Conditions differ in how many calls they make per iteration: A asks
    # once and stops, B adds a critique pass, C and C' run all three agents.
    # Scaling one condition-C run by that ratio is rough, but it is anchored
    # to measured tokens instead of an assumed per-call figure.
    weights = {"A": 1 / 3, "B": 2 / 3, "C": 1.0, "C'": 1.0}
    per_task = sum(weights.values()) * row.cost_usd
    projected = per_task * len(all_tasks) * args.reps
    minutes = (elapsed * sum(weights.values()) * len(all_tasks)
               * args.reps) / 60

    print(f"        measured     : {money(row.cost_usd)} for this one "
          f"condition-C run")
    print(f"        projected    : about ${projected:.2f} for the sweep")
    print(f"        wall clock   : roughly {minutes / 60:.1f} hours, serial")
    print(f"        spent so far : {money(call_cost + row.cost_usd)}")

    print(f"\n{LINE}")
    print("  Both gates passed. The sweep command is:")
    print(f"\n      python scripts/week11_experiment.py --provider "
          f"{args.provider} --reps {args.reps}")
    print("\n  It writes a .jsonl checkpoint as it goes. If it stops early, "
          "rerun it with\n  --resume <that file> and it will not pay twice "
          "for a run it already has.")
    print(LINE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
