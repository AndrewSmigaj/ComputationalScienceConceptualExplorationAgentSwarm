"""The command line. Every command can answer in JSON (--json) for a program to read.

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

from suite import app, services
from suite.domain.asking import Status
from suite.services import CleanStart, Door

OK, NOT_OK, REFUSED = 0, 1, 2


def clean_start_report(outcome: CleanStart) -> dict[str, Any]:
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


def clean_start(door: Door, args: argparse.Namespace) -> int:
    if args.run_id:
        stored = [record for record in door.ledger.records() if record.id == args.run_id]
        if not stored:
            raise services.Refused(f"there is no record '{args.run_id}' in runs/")
        outcome = services.judge_clean_start(door, stored[0])
    elif args.model and args.yes:
        outcome = services.check_clean_start(door, args.model, args.yes, dry_run=args.dry_run)
    else:
        raise services.Refused("give a model and --yes <id> to ask, or --run <id> to judge a stored answer")
    show(clean_start_report(outcome), args.json)
    return OK if outcome.clean or outcome.record.status is Status.DRY_RUN else NOT_OK


def clean_runs(door: Door, args: argparse.Namespace) -> int:
    show({"rewritten": services.remove_private_strings(door.ledger, door.private)}, args.json)
    return OK


def parser() -> argparse.ArgumentParser:
    top = argparse.ArgumentParser(prog="suite", description="The research suite.")
    commands = top.add_subparsers(dest="command", required=True)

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

    for command in (start, runs):
        command.add_argument("--json", action="store_true", help="answer in JSON")
    return top


def main(argv: Sequence[str] | None = None, door: Door | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        return int(args.run(door or app.door(*app.places()), args))
    except (services.Refused, app.NotSetUp) as stop:
        print(f"refused: {stop}", file=sys.stderr)
        return REFUSED
