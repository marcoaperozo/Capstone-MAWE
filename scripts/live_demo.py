"""Watch the three agents work, live, against a real model.

    python scripts/live_demo.py
    python scripts/live_demo.py "a command line tool that converts roman numerals"
    python scripts/live_demo.py --provider mock      # free, scripted, no key
    python scripts/live_demo.py "a maze solver" --save

`--save` keeps the program the Developer wrote. Without it the files live in
a sandbox directory that is deleted when the run ends, which is right for a
240-run sweep and wrong in front of an audience: the first thing anyone asks
after watching this is to see the code, and "it is gone" is a poor answer.

This is the demo to run in front of an audience. It prints each agent's turn
as it happens - the Product Manager's specification, the Developer's files,
the sandbox actually executing the code, the Reviewer's verdict and the exact
issues it sends back - and then the next iteration, until the Reviewer
approves or the loop policy stops it.

Nothing here is staged. The engine already emits an event at every handoff
because the database needs them; this script just subscribes and prints. What
you see is the run, not a narration of it.

Against a real model one run costs a few cents and takes under a minute.
`--provider mock` costs nothing and is scripted, which is the right choice if
the wifi is bad - but say which one you are running, because the difference
between a scripted fixture and a live model is the whole point.
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from mawe.bench.experiment import pricing_for  # noqa: E402
from mawe.sandbox.runner import write_files  # noqa: E402
from mawe.config import Settings  # noqa: E402
from mawe.engine import Engine  # noqa: E402

WIDE = 78
RULE = "=" * WIDE
THIN = "-" * WIDE

DEFAULT_PROMPT = ("a command line tool that takes a temperature and a unit "
                  "and converts it between celsius and fahrenheit")


def wrap(text: str, indent: str = "      ", width: int = WIDE) -> str:
    import textwrap
    return "\n".join(textwrap.fill(line, width=width,
                                   initial_indent=indent,
                                   subsequent_indent=indent)
                     for line in str(text).splitlines() or [""])


def slug(prompt: str, words: int = 4, limit: int = 40) -> str:
    """A short directory name taken from the request itself."""
    import re
    filler = {"a", "an", "the", "that", "and", "or", "to", "of", "with",
              "for", "in", "it", "its", "is", "program", "tool", "function",
              "script", "command", "line", "simple", "python", "takes",
              "given", "then"}
    found = re.findall(r"[a-z0-9]+", prompt.lower())
    parts = [w for w in found if w not in filler][:words] or found[:words]
    return ("-".join(parts) or "demo")[:limit].strip("-") or "demo"


def save_files(files, directory: Path, prompt: str) -> None:
    """Write the approved program somewhere the audience can open it.

    `write_files` is the sandbox's own writer, reused here because the paths
    come from a language model: it refuses any path that climbs out of the
    directory it was given.
    """
    if not files:
        print("  saved : nothing to save")
        return
    directory.mkdir(parents=True, exist_ok=True)
    try:
        written = write_files(list(files), str(directory))
    except (ValueError, OSError) as exc:
        print(f"  saved : could not save - {exc}")
        return
    (directory / "REQUEST.txt").write_text(prompt + "\n", encoding="utf-8")
    print(f"  saved : {directory}")
    root = directory.resolve()
    for path in written:
        try:
            shown = Path(path).resolve().relative_to(root)
        except ValueError:
            shown = Path(path).name
        print(f"          {shown}")


def banner(step: str, who: str, elapsed: float) -> None:
    print(f"\n{THIN}")
    print(f"  {step}  {who}".ljust(WIDE - 10) + f"{elapsed:6.1f}s")
    print(THIN)


class Watcher:
    """Subscribes to the engine's events and narrates them."""

    def __init__(self, show_code: bool, code_lines: int):
        self.started = time.time()
        self.show_code = show_code
        self.code_lines = code_lines
        self.iteration = 0

    def __call__(self, kind: str, payload: dict) -> None:
        handler = getattr(self, f"on_{kind}", None)
        if handler:
            handler(payload)

    # ----------------------------------------------------------- the agents
    def on_plan(self, payload: dict) -> None:
        banner("[1]", "PRODUCT MANAGER  - turning the idea into a spec",
               time.time() - self.started)
        if payload.get("errors"):
            print(wrap("could not produce a valid specification:"))
            for item in payload["errors"]:
                print(wrap(f"- {item}"))
            return
        spec = payload.get("spec_json") or {}
        print(wrap(f"summary : {spec.get('summary', '?')}"))
        print(wrap(f"language: {spec.get('language', '?')}"))
        files = spec.get("files") or []
        if files:
            print(wrap(f"files   : {', '.join(files)}"))

        criteria = payload.get("acceptance_criteria") or []
        print("\n      acceptance criteria it will be judged against:")
        for number, item in enumerate(criteria, 1):
            print(wrap(f"{number}. {item}", indent="        "))

        checks = spec.get("checks") or []
        if checks:
            # The part people do not expect: the spec contains commands the
            # Reviewer will actually run. The verdict is not the model's
            # opinion of the code, it is what the code did.
            print(f"\n      executable checks the Reviewer will RUN: "
                  f"{len(checks)}")
            for check in checks[:3]:
                argv = " ".join(str(a) for a in (check.get("argv") or []))
                expect = check.get("expect_stdout")
                shown = f"run with [{argv}]" if argv else "run it"
                if expect is not None:
                    shown += f" -> expect {expect!r}"
                print(wrap(shown, indent="        "))
            if len(checks) > 3:
                print(wrap(f"... and {len(checks) - 3} more",
                           indent="        "))

    def on_develop(self, payload: dict) -> None:
        self.iteration = payload.get("iteration", self.iteration + 1)
        banner(f"[2] iteration {self.iteration}",
               "DEVELOPER  - writing the code",
               time.time() - self.started)
        files = payload.get("files") or []
        if not files:
            print(wrap("produced no files"))
            return
        for item in files:
            body = item.get("content", "")
            lines = body.splitlines()
            print(wrap(f"{item.get('path', '?')}  "
                       f"({len(lines)} lines, {len(body)} chars)"))
            if self.show_code:
                print()
                for line in lines[:self.code_lines]:
                    print("        | " + line[:WIDE - 12])
                if len(lines) > self.code_lines:
                    print(f"        | ... {len(lines) - self.code_lines} "
                          f"more lines")
                print()

        before = payload.get("context_tokens_before") or 0
        after = payload.get("context_tokens_after") or 0
        if before and after and before != after:
            saved = 100 * (1 - after / before)
            print(wrap(f"context compressed {before:,} -> {after:,} tokens "
                       f"({saved:.0f}% smaller)"))

    def on_review(self, payload: dict) -> None:
        banner(f"[3] iteration {payload.get('iteration', self.iteration)}",
               "CODE REVIEWER  - running it, then judging",
               time.time() - self.started)
        verdict = payload.get("verdict", "?")
        passed = payload.get("tests_passed", 0)
        failed = payload.get("tests_failed", 0)

        mark = "APPROVED" if verdict == "approve" else "REJECTED"
        print(wrap(f"verdict : {mark}"))
        print(wrap(f"checks  : {passed} passed, {failed} failed  "
                   f"(executed in the sandbox, not guessed)"))
        severity = payload.get("severity")
        if severity:
            print(wrap(f"severity: {severity}"))

        issues = payload.get("issues") or []
        if issues:
            print("\n      sent back to the Developer:")
            for number, item in enumerate(issues, 1):
                print(wrap(f"{number}. {item}", indent="        "))

    def on_finalize(self, payload: dict) -> None:
        banner("[4]", "FINISHED", time.time() - self.started)
        print(wrap(f"status : {payload.get('status', '?')}"))
        print(wrap(f"because: {payload.get('termination_reason', '?')}"))
        for warning in payload.get("warnings") or []:
            print(wrap(f"note   : {warning}"))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prompt", nargs="?", default=DEFAULT_PROMPT)
    parser.add_argument("--provider", default="anthropic",
                        choices=["anthropic", "openai", "mock"])
    parser.add_argument("--max-iterations", type=int, default=5)
    parser.add_argument("--no-code", action="store_true",
                        help="do not print the source the Developer wrote")
    parser.add_argument("--code-lines", type=int, default=25,
                        help="how much of each file to show")
    parser.add_argument("--save", nargs="?", const="", default=None,
                        metavar="DIR",
                        help="keep the generated program; defaults to "
                             "demo-output/<prompt>/")
    args = parser.parse_args(argv)

    from mawe.llm import get_provider
    from mawe.llm.base import ProviderError

    try:
        provider = get_provider(args.provider)
    except ProviderError as exc:
        print(f"cannot start: {exc}")
        return 2

    pricing = pricing_for(args.provider, provider.model)
    live = args.provider != "mock"

    print(RULE)
    print("  MAWE - three agents building one program, live")
    print(RULE)
    print(f"  asked for : {args.prompt}")
    print(f"  model     : {provider.model}"
          + ("" if live else "   (SCRIPTED FIXTURE - not a real model)"))
    print(f"  iteration cap: {args.max_iterations}")
    if live:
        print("  this is a real model and costs a few cents.")
    print(RULE)

    watcher = Watcher(show_code=not args.no_code, code_lines=args.code_lines)
    engine = Engine(provider=provider,
                    settings=Settings(max_iterations=args.max_iterations,
                                      sandbox_timeout_s=10),
                    database_url="sqlite://")

    started = time.time()
    result = engine.run(args.prompt, on_event=watcher)
    elapsed = time.time() - started

    cost = pricing.cost(result.prompt_tokens, result.completion_tokens)
    print(f"\n{RULE}")
    print(f"  {result.iterations} iteration(s) in {elapsed:.0f}s")
    print(f"  tokens: {result.prompt_tokens:,} in, "
          f"{result.completion_tokens:,} out")
    print("  cost  : "
          + (f"{cost * 100:.1f} cents" if cost else "nothing (fixture)"))
    written = ", ".join(f["path"] for f in (result.files or [])) or "none"
    print(f"  files : {written}")
    if args.save is not None:
        target = (Path(args.save) if args.save
                  else ROOT / "demo-output" / slug(args.prompt))
        save_files(result.files, target, args.prompt)
    print(RULE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
