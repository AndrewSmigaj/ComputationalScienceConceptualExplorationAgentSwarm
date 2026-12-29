"""The command line. Every command can answer in JSON (--json) for a program to read.

suite validate [<claim set> ...]                   read the records and say whether they hold together
suite checks [<claim set> ...]                     where each declared check stands; nothing is run
suite check <claim set> [<check> ...] [--stale]    run checks (all when none is named) and keep the results
suite numbers [<claim set> ...]                    trace each number of the texts to its declared source
suite clean-start <model> --yes <id> [--dry-run]   ask a model what it was shown at start-up, and judge it
suite clean-start --run <id>                       judge a stored answer to that question again; ask nothing
suite clean-runs                                   rewrite stored answers that hold a private string
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from typing import Any

from suite import app
from suite.app import Suite
from suite.domain.asking import Status
from suite.domain.checks import Outcome, Result, Standing
from suite.domain.shapes import Broken
from suite.services import checking, door, probe, records

OK, NOT_OK, REFUSED = 0, 1, 2


def show(report: dict[str, Any], as_json: bool) -> None:
    if as_json:
        print(json.dumps(report, indent=2))
        return
    for key, value in report.items():
        if isinstance(value, list):
            print(f"{key}:" + ("".join(f"\n  - {item}" for item in value) if value else " none"))
        elif isinstance(value, dict):
            print(f"{key}: {json.dumps(value)}")
        else:
            print(f"{key}: {value}")


def validate(suite: Suite, args: argparse.Namespace) -> int:
    outcomes = records.validate(suite.claim_sets, args.claim_sets)
    if args.json:
        print(json.dumps({"claim_sets": [vars(outcome) for outcome in outcomes]}, indent=2))
    for outcome in () if args.json else outcomes:
        holds = f"{outcome.claims} claims, {outcome.checks} checks, {outcome.ideas} ideas"
        verdict = f"{len(outcome.problems)} problem(s)" if outcome.problems else "holds together"
        print(f"{outcome.id}: {holds}: {verdict}")
        for problem in outcome.problems:
            print(f"  - {problem}")
    return NOT_OK if any(outcome.problems for outcome in outcomes) else OK


def standing_report(standing: Standing) -> dict[str, Any]:
    last = standing.last
    return {
        "check": standing.check,
        "stands": standing.word,
        "holds": standing.holds,
        "last_run": last.at.isoformat() if last else None,
        "changed_since": list(standing.changed),
        "reasons": list(last.verdict.reasons) if last else [],
    }


def checks(suite: Suite, args: argparse.Namespace) -> int:
    table = {name: suite.checking.standing(name) for name in args.claim_sets or suite.claim_sets.ids()}
    if args.json:
        reports = {name: [standing_report(one) for one in standings] for name, standings in table.items()}
        print(json.dumps({"claim_sets": reports}, indent=2))
    for name, standings in () if args.json else table.items():
        held = sum(one.holds for one in standings)
        print(
            f"{name}: " + (f"{held} of {len(standings)} checks hold" if standings else "no checks declared")
        )
        for one in standings:
            when = f" ({one.last.at:%Y-%m-%d %H:%M})" if one.last else ""
            print(f"  {one.check}: {one.word}{when}")
            for line in (*one.changed, *(one.last.verdict.reasons if one.last else ())):
                print(f"    - {line}")
    return OK if all(one.holds for standings in table.values() for one in standings) else NOT_OK


def said(result: Result) -> str:
    verdict = result.verdict
    lines = [f"{result.check}: {verdict.outcome.value} ({verdict.seconds:.1f} s)"]
    lines += [f"  - {reason}" for reason in verdict.reasons]
    lines += [f"  note: {note}" for note in verdict.notes]
    return "\n".join(lines)


def check(suite: Suite, args: argparse.Namespace) -> int:
    names = suite.checking.chosen(args.claim_set, args.checks, stale_only=args.stale)
    results = []
    for name in names:
        results.append(suite.checking.run(args.claim_set, name))
        if not args.json:
            print(said(results[-1]), flush=True)
    if args.json:
        ran = [result.model_dump(mode="json") for result in results]
        print(json.dumps({"claim_set": args.claim_set, "results": ran}, indent=2))
    elif not names:
        print(f"{args.claim_set}: nothing to run")
    return OK if all(result.verdict.outcome is Outcome.PASSED for result in results) else NOT_OK


def numbers(suite: Suite, args: argparse.Namespace) -> int:
    table = {name: suite.tracing.traces(name) for name in args.claim_sets or suite.claim_sets.ids()}
    if args.json:
        reports = {
            name: [one.model_dump(mode="json") | {"holds": one.holds} for one in traces]
            for name, traces in table.items()
        }
        print(json.dumps({"claim_sets": reports}, indent=2))
    for name, traces in () if args.json else table.items():
        if not traces:
            print(f"{name}: no text with declared sources")
        for one in traces:
            declared = ", ".join(f"{count} {kind}" for kind, count in one.declared.items()) or "none"
            verdict = f"{len(one.problems)} problem(s)" if one.problems else "every number has its source"
            decimals = f"{one.decimals} decimal{'' if one.decimals == 1 else 's'} in the text"
            print(f"{name}/{one.text}: {decimals}; sources: {declared}: {verdict}")
            if one.rests_on:
                print(f"  rests on the checks: {', '.join(one.rests_on)}")
            for given in one.given:
                print(f"  given, not checked: {given}")
            for problem in one.problems:
                print(f"  - {problem}")
    return OK if all(one.holds for traces in table.values() for one in traces) else NOT_OK


def clean_start_report(outcome: probe.CleanStart) -> dict[str, Any]:
    record, answer = outcome.record, outcome.record.answer
    report: dict[str, Any] = {
        "run": record.id,
        "status": record.status.value,
        "model_asked": record.model_name,
        "yes": record.yes,
        "estimate_tokens": record.estimate,
    }
    if answer is not None:
        report |= {
            "clean": outcome.clean,
            "verdict": outcome.verdict,
            "findings": list(outcome.findings),
            "error": answer.error,
            "model_reported": answer.start.model if answer.start else None,
            "tokens_read": answer.usage.read,
            "tokens_written": answer.usage.output,
            "fixed_shape_given": answer.structured is not None,
            "account": outcome.account.model_dump(mode="json") if outcome.account else None,
        }
    return report


def clean_start(suite: Suite, args: argparse.Namespace) -> int:
    if args.run_id:
        stored = [record for record in suite.door.ledger.records() if record.id == args.run_id]
        if not stored:
            raise door.Refused(f"there is no record '{args.run_id}' in runs/")
        outcome = probe.judge_clean_start(suite.door, stored[0])
    elif args.model and args.yes:
        outcome = probe.check_clean_start(suite.door, args.model, args.yes, dry_run=args.dry_run)
    else:
        raise door.Refused("give a model and --yes <id> to ask, or --run <id> to judge a stored answer")
    show(clean_start_report(outcome), args.json)
    return OK if outcome.clean or outcome.record.status is Status.DRY_RUN else NOT_OK


def clean_runs(suite: Suite, args: argparse.Namespace) -> int:
    rewritten = door.remove_private_strings(suite.door.ledger, suite.door.private)
    show({"rewritten": rewritten}, args.json)
    return OK


def parser() -> argparse.ArgumentParser:
    top = argparse.ArgumentParser(prog="suite", description="The research suite.")
    commands = top.add_subparsers(dest="command", required=True)

    def any_claim_sets(command: argparse.ArgumentParser) -> None:
        command.add_argument(
            "claim_sets", nargs="*", metavar="claim-set", help="such as tasks/475edf736ec8; all if none"
        )

    whole = commands.add_parser("validate", help="read the records and say whether they hold together")
    any_claim_sets(whole)
    whole.set_defaults(run=validate)

    stand = commands.add_parser("checks", help="where each declared check stands; nothing is run")
    any_claim_sets(stand)
    stand.set_defaults(run=checks)

    one = commands.add_parser("check", help="run checks of a claim set and keep the results")
    one.add_argument("claim_set", metavar="claim-set", help="such as tasks/475edf736ec8")
    one.add_argument("checks", nargs="*", metavar="check", help="a check's id in checks.json; all if none")
    one.add_argument(
        "--stale", action="store_true", help="only those with no result, or whose files have changed since"
    )
    one.set_defaults(run=check)

    traced = commands.add_parser("numbers", help="trace each number of the texts to its declared source")
    any_claim_sets(traced)
    traced.set_defaults(run=numbers)

    start = commands.add_parser("clean-start", help="ask a model what it was shown at start-up, and judge it")
    start.add_argument("model", nargs="?", help="a model's key in config/models.toml")
    start.add_argument("--yes", help="the id of the owner's yes that covers the question")
    start.add_argument("--run", dest="run_id", help="judge this stored record again; nothing is sent")
    start.add_argument(
        "--dry-run", action="store_true", help="write the question to runs/previews/; send nothing"
    )
    start.set_defaults(run=clean_start)

    runs = commands.add_parser("clean-runs", help="rewrite stored answers that hold a private string")
    runs.set_defaults(run=clean_runs)

    for command in (whole, stand, one, traced, start, runs):
        command.add_argument("--json", action="store_true", help="answer in JSON")
    return top


def main(argv: Sequence[str] | None = None, suite: Suite | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        return int(args.run(suite or Suite(*app.places()), args))
    except (door.Refused, app.NotSetUp, checking.NoSuchCheck, Broken) as stop:
        print(f"refused: {stop}", file=sys.stderr)
        return REFUSED
