"""The command line. Every command can answer in JSON (--json) for a program to read.

suite validate [<claim set> ...]                   read the records and say whether they hold together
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
from suite.services import door, probe, records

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

    check = commands.add_parser("validate", help="read the records and say whether they hold together")
    check.add_argument(
        "claim_sets", nargs="*", metavar="claim-set", help="such as tasks/475edf736ec8; all of them if none"
    )
    check.set_defaults(run=validate)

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

    for command in (check, start, runs):
        command.add_argument("--json", action="store_true", help="answer in JSON")
    return top


def main(argv: Sequence[str] | None = None, suite: Suite | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        return int(args.run(suite or Suite(*app.places()), args))
    except (door.Refused, app.NotSetUp) as stop:
        print(f"refused: {stop}", file=sys.stderr)
        return REFUSED
