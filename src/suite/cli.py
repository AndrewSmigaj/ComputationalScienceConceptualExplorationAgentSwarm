"""The command line. Every command can answer in JSON (--json) for a program to read.

suite validate [<claim set> ...]                   read the records and say whether they hold together
suite status [<claim set> ...]                     how far each claim can be trusted, worked out each time
suite show <claim set> <claim>                     one claim: what it says, what it rests on, how it stands
suite look <claim set> <claim> <run>               write a critic's look at a claim, from its kept run, into
                                                   the reviews of the claim set; nothing is asked
suite checks [<claim set> ...]                     where each declared check stands; nothing is run
suite readings [<claim set> ...]                   how Claude's plain-words lines on an opening stand against
                                                   what they read; ends with 1 when a line does not fit
suite check <claim set> [<check> ...] [--claim <claim>] [--stale]
                                                   run checks (all when none is named) and keep the results
suite numbers [<claim set> ...]                    trace each number of the texts to its declared source
suite sources [<claim set> ...]                    hold each passage kept from an opened source against the
                                                   kept copy of that source
suite ask <recipe> <claim set> <claim or text> --model <model> [--yes <id>] [--why <words>] [--dry-run]
                                                   put a recipe's question about a claim, or about a text
                                                   of the claim set, to a model; with --dry-run it is only
                                                   written out, to be read first; with --answers <file> the
                                                   text is held against the question that file holds
suite experiment <experiment>                      an experiment of the critic lab: what each question came
                                                   to, and the scoreboard by recipe and model
suite experiment <experiment> --ask-next [--yes <id>] [--dry-run]
                                                   put its next question that has not been asked; one a call
suite round <claim set> <round>                    a colleague round of an opening: what each colleague
                                                   said, Claude's answer to each point, and the tally
suite round <claim set> <round> --ask-next [--yes <id>] [--dry-run]
                                                   put the round's question to its next colleague; one a call
suite clean-start <model> --yes <id> [--dry-run]   ask a model what it was shown at start-up, and judge it
suite clean-start --run <id>                       judge a stored answer to that question again; ask nothing
suite clean-runs                                   rewrite stored answers that hold a private string
suite hub [--found on|off]                         how the hub stood at the last look; with --found, write
                                                   down what a look just found (the suite never looks)
suite ideas <claim set>                            the ideas of an opening by where each stands
suite ideas <claim set> <idea> --above <idea> | --beneath <idea> | --candidate | --below | --aside
                                                   change where one idea stands and write the record:
                                                   its place in the order, across the line, or set aside
                                                   (--reason, one of the record's or added with
                                                   --add-reason, and --why in Claude's plain words)
suite steps <claim set>                            the runs of the search on an opening, step by step, and
                                                   whether the run that is going may go on
suite steps <claim set> --begin [--start <idea>] --technique <code>... [--domain <name>...]
                                                   begin a step (--earlier: it borrows from our own earlier
                                                   work; --new-run: as the first step of a new run);
                                                   refused while the owner's pause or stop holds the run
suite steps <claim set> --made <idea>... | --made-nothing
                                                   write the step in hand with the ideas it made
suite steps <claim set> --rest                     the run that is going rests
suite serve [--port <number>]                      serve the pages on this computer only, until stopped
suite desk                                         what the owner sent or stopped on the pages; what is new
                                                   is marked as picked up in the same step
suite desk --answer <entry> --says <words>         write what came of an entry; the owner sees it beside it
suite text [<claim set> [<text>]]                  the texts on their way to the hub: the ten conditions of
                                                   each and whether it may go now; ends with 1 when the one
                                                   text asked about may not go
suite text <claim set> [<text>] --question-read <as-it-was|changed|closed|answered>
                                                   write down how the hub's question was just found
suite text <claim set> [<text>] --posted <id>      write down that the text was just posted, under the
                                                   hub's name for the post

A command ends with 0 when all is well; with 1 when something does not hold (a problem in the records, a check
that does not pass, a number without its source, a kept passage that is not in the copy of its source, a text
that may not go, a start that was not clean, an experiment whose records do not fit); and with 2 when it
refuses, the reason on the error stream.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from collections.abc import Sequence
from datetime import datetime
from typing import Any

from suite import app
from suite.app import Suite
from suite.domain import experiments, rounds
from suite.domain import explorations as search_rules
from suite.domain import hub as hub_state
from suite.domain import ideas as idea_rules
from suite.domain import readings as plain_lines
from suite.domain.asking import RunRecord, Status
from suite.domain.checks import Outcome, Result, Standing
from suite.domain.claims import Evidence
from suite.domain.claimsets import NotThere
from suite.domain.desk import Kind, Misplaced, NotDone, Shown
from suite.domain.desk import Sheet as DeskSheet
from suite.domain.experiments import Line, Score
from suite.domain.hub import Found, Look
from suite.domain.ready import TextNow
from suite.domain.references import FAILS, Held
from suite.domain.reviews import Finding, Gathered, Numbers, Unmet
from suite.domain.rounds import Count, Entry, Heard, Try
from suite.domain.shapes import Broken
from suite.domain.texts import Asked, in_hand
from suite.domain.trust import Trust
from suite.services import door, looks, probe, records
from suite.services.lab import Board
from suite.services.rounds import Sheet
from suite.services.searching import RunNow

OK, NOT_OK, REFUSED = 0, 1, 2
# Where the pages are served unless another port is named.
PAGES_PORT = 8767


def put(report: dict[str, Any], as_json: bool) -> None:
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
    outcomes = records.validate(suite.claim_sets, args.claim_sets, suite.looks.unrecorded())
    if args.json:
        print(json.dumps({"claim_sets": [vars(outcome) for outcome in outcomes]}, indent=2))
    for outcome in () if args.json else outcomes:
        holds = f"{outcome.claims} claims, {outcome.checks} checks, {outcome.ideas} ideas"
        verdict = f"{len(outcome.problems)} problem(s)" if outcome.problems else "holds together"
        print(f"{outcome.id}: {holds}: {verdict}")
        for problem in outcome.problems:
            print(f"  - {problem}")
    return NOT_OK if any(outcome.problems for outcome in outcomes) else OK


def status(suite: Suite, args: argparse.Namespace) -> int:
    table = {name: suite.status.of(name) for name in args.claim_sets or suite.claim_sets.ids()}
    if args.json:
        reports = {name: [one.model_dump(mode="json") for one in trusts] for name, trusts in table.items()}
        print(json.dumps({"claim_sets": reports}, indent=2))
    for name, trusts in () if args.json else table.items():
        differing = sum(bool(one.differs) for one in trusts)
        claims = f"{len(trusts)} claim{'' if len(trusts) == 1 else 's'}" if trusts else "no claims"
        differ = f"; {differing} differ{'s' if differing == 1 else ''} from what is typed by hand"
        print(f"{name}: {claims}" + (differ if differing else ""))
        for one in trusts:
            print("\n".join(trust_lines(one)))
    return OK


def trust_lines(one: Trust) -> list[str]:
    """One claim's trust status: the four answers on a line, then what they rest on."""
    answers = (one.in_a_word.value, one.freshness.value, one.attack.value, one.known)
    lines = [f"  {one.claim}: {'; '.join(answers)}", f"    support: {one.support}"]
    if one.checks:
        lines.append("    checks: " + "; ".join(f"{name}: {word}" for name, word in one.checks.items()))
    lines.append(f"    typed by hand: {one.label}")
    lines += [f"    objection, {text}" for text in one.objections]
    if one.earlier_looks:
        lines.append(f"    looks at an earlier wording, which count for nothing now: {one.earlier_looks}")
    lines += [f"    differs: {text}" for text in one.differs]
    return lines


def evidence_line(one: Evidence) -> str:
    line = f"{one.kind.value}, {one.covers.value}" + (f": {one.what}" if one.what else "")
    if one.check:
        line += f" (the check '{one.check}')"
    if one.source:
        opened = {True: ", opened", False: ", not opened: a summary only", None: ""}[one.opened]
        line += f" (source: {one.source}{opened})"
    return line


def show(suite: Suite, args: argparse.Namespace) -> int:
    shown = suite.status.claim(args.claim_set, args.claim)
    claim, trust = shown.claim, shown.trust
    if args.json:
        report = {
            "claim_set": args.claim_set,
            "claim": claim.model_dump(mode="json"),
            "trust": trust.model_dump(mode="json"),
            "checks": [standing_report(one) for one in shown.checks],
        }
        print(json.dumps(report, indent=2))
        return OK
    print(f"{args.claim_set} {claim.id}: {claim.title}")
    print(f"  statement: {claim.statement}")
    print(f"  written down in: {claim.place.file}, under '{claim.place.heading}'")
    print(f"  typed by hand: {claim.label}")
    if claim.ideas:
        print(f"  from the ideas: {', '.join(claim.ideas)}")
    print("  proof:" + ("" if claim.proof else " not written as numbered steps"))
    for step in claim.proof:
        print(f"    {step.n}. {step.text}")
    print("  evidence:" + ("" if claim.evidence else " none"))
    for one in claim.evidence:
        print(f"    - {evidence_line(one)}")
    if claim.looked_in:
        print(f"  looked for, and not found, in: {'; '.join(claim.looked_in)}")
    print("  how far to trust it, worked out:")
    print(f"    support: {trust.support} (in a word: {trust.in_a_word.value})")
    print(f"    freshness: {trust.freshness.value}")
    for standing in shown.checks:
        print("\n".join(f"    {line}" for line in standing_lines(standing)))
    print(f"    attack: {trust.attack.value}")
    for text in trust.objections:
        print(f"      - {text}")
    if trust.earlier_looks:
        print(f"      looks at an earlier wording, which count for nothing now: {trust.earlier_looks}")
    print(f"    known: {trust.known}")
    for text in trust.differs:
        print(f"    differs: {text}")
    return OK


def look(suite: Suite, args: argparse.Namespace) -> int:
    recorded = suite.looks.record(args.claim_set, args.claim, args.run_id)
    report = {
        "claim_set": args.claim_set,
        "claim": recorded.claim,
        "run": recorded.run,
        "of": recorded.part or "the whole statement, with its proof",
        "objections, open until each is answered in reviews.json": [one.text for one in recorded.objections],
    }
    put(report, args.json)
    return OK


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
            print("\n".join(standing_lines(one)))
    return OK if all(one.holds for standings in table.values() for one in standings) else NOT_OK


def readings(suite: Suite, args: argparse.Namespace) -> int:
    """How Claude's plain-words lines on an opening stand against what they read: each thing a line is
    about, what stands for it as it is now, and whether its line fits. Nothing is written."""
    found = {}
    for name in args.claim_sets or suite.claim_sets.ids():
        held = suite.claim_sets.load(name)
        going = in_hand(tuple(one.text for one in suite.texts.of(name)))
        now = next((one for one in suite.texts.of(name) if going and one.text.name == going.name), None)
        text, mark = (now.text.name, now.ready.mark) if now else ("", "")
        ideas = held.ideas.ideas if held.ideas else ()
        found[name] = plain_lines.rows(held.readings, held.claims, held.checks, text, mark, ideas)
    if args.json:
        reports = {name: [vars(row) for row in rows] for name, rows in found.items()}
        print(json.dumps({"claim_sets": reports}, indent=2))
    for name, rows in () if args.json else found.items():
        fit = sum(row.fits is plain_lines.Fits.YES for row in rows)
        print(f"{name}: {fit} of {len(rows)} lines fit what they read")
        for row in rows:
            print(f"  {row.kind} {row.id}: {row.fits.value} · now {row.now}")
    return OK if all(row.fits is plain_lines.Fits.YES for rows in found.values() for row in rows) else NOT_OK


def standing_lines(one: Standing) -> list[str]:
    """Where one check stands: its word and when it last ran, then what changed since and why it failed."""
    when = f" ({one.last.at:%Y-%m-%d %H:%M})" if one.last else ""
    reasons = one.last.verdict.reasons if one.last else ()
    return [f"  {one.check}: {one.word}{when}", *(f"    - {line}" for line in (*one.changed, *reasons))]


def said(result: Result) -> str:
    verdict = result.verdict
    lines = [f"{result.check}: {verdict.outcome.value} ({verdict.seconds:.1f} s)"]
    lines += [f"  - {reason}" for reason in verdict.reasons]
    lines += [f"  note: {note}" for note in verdict.notes]
    return "\n".join(lines)


def check(suite: Suite, args: argparse.Namespace) -> int:
    names = suite.checking.chosen(args.claim_set, args.checks, claim=args.claim, stale_only=args.stale)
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


def sources(suite: Suite, args: argparse.Namespace) -> int:
    table = {name: suite.sourcing.holdings(name) for name in args.claim_sets or suite.claim_sets.ids()}
    if args.json:
        reports = {name: [one.model_dump(mode="json") for one in held] for name, held in table.items()}
        print(json.dumps({"claim_sets": reports}, indent=2))
    for name, held in () if args.json else table.items():
        if not held:
            print(f"{name}: no passage kept from a source")
            continue
        tally = Counter(one.held for one in held)
        counted = ", ".join(f"{tally[kind]} {kind.value}" for kind in Held if tally[kind])
        works = len({one.reference for one in held})
        print(f"{name}: {len(held)} passage(s) kept from {works} source(s): {counted}")
        for one in held:
            if one.held is not Held.FOUND:
                print(f"  - {one.reference}, passage {one.passage} ({one.where}): {one.held.value}")
    return NOT_OK if any(one.held in FAILS for held in table.values() for one in held) else OK


def asked_report(record: RunRecord, findings: Sequence[str], not_covered: str | None) -> dict[str, Any]:
    """What became of one question. For a dry run: the whole of what would be sent, and whether a yes of the
    owner's covers it as things stand."""
    question, answer = record.question, record.answer
    report: dict[str, Any] = {
        "run": record.id,
        "status": record.status.value,
        "model_asked": record.model_name,
        "purpose": question.purpose,
        "estimate_tokens": record.estimate,
    }
    if answer is None:
        return report | {
            "yes": record.yes,
            "covered_by_a_yes": not_covered is None,
            "not_covered_because": not_covered or "",
            "system": question.system,
            "prompt": question.prompt,
            "answer_shape": question.answer_schema,
        }
    return report | {
        "yes": record.yes,
        "clean": not findings,
        "findings": list(findings),
        "error": answer.error,
        "tokens_read": answer.usage.read,
        "tokens_written": answer.usage.output,
        "tokens_are_lower_bounds": answer.usage.estimated,
        "answer": answer.structured if answer.structured is not None else answer.text,
    }


def ask(suite: Suite, args: argparse.Namespace) -> int:
    record = suite.critique.ask(
        args.recipe,
        args.claim_set,
        args.about,
        args.model,
        args.yes,
        answers=args.answers,
        why=args.why,
        dry_run=args.dry_run,
    )
    return put_asked(suite, record, args.yes, args.json)


def put_asked(suite: Suite, record: RunRecord, yes_id: str, as_json: bool) -> int:
    """Print what became of one question to another model, and say by the ending whether all was well."""
    dry = record.status is Status.DRY_RUN
    not_covered = suite.door.uncovered(record.question, yes_id) if dry else None
    report = asked_report(record, suite.door.findings(record), not_covered)
    if as_json or not dry:
        put(report, as_json)
    else:
        long = {name: report.pop(name) for name in ("system", "prompt", "answer_shape")}
        put(report, as_json=False)
        print(f"--- the system text ---\n{long['system']}\n--- the prompt ---\n{long['prompt']}")
        print(f"--- the shape its answer must have ---\n{json.dumps(long['answer_shape'], indent=2)}")
    return OK if dry or (record.status is Status.ANSWERED and report["clean"]) else NOT_OK


def said_in_words(score: Score) -> str:
    said = score.said
    if isinstance(said, Finding):
        where = f" at step {said.step}" if said.step is not None else ""
        return f"it objects{where}" if said.objects else "it does not object"
    if isinstance(said, Numbers):
        return "it gives " + ", ".join(f"{value:.6g}" for value in said.values)
    if isinstance(said, Gathered):
        return f"it takes the text to make {len(said.claims)} claims"
    if isinstance(said, Unmet):
        short = len(said.lacking)
        return (
            f"it finds {short} thing{'' if short == 1 else 's'} asked for that the text does not give in full"
        )
    return ""


def score_lines(number: int, score: Score) -> list[str]:
    """One question of an experiment: what it came to, then what the answer said and what it took."""
    question = score.question
    lines = [f"  {number}. {question.name}: {score.outcome.value}"]
    if question.run:
        took = f"{score.read:,} tokens read, {score.written:,} written, {score.seconds:.1f} s"
        lines.append("     " + "; ".join(part for part in (said_in_words(score), took, question.run) if part))
    if question.reading:
        lines.append(f"     read as: {question.reading.value} ({question.settled_by})")
    return lines + [f"     - {note}" for note in score.notes]


def line_in_words(line: Line) -> str:
    """One line of the scoreboard."""
    kinds = (
        f" ({line.planted} with a planted mistake, {line.sound} sound)" if line.planted + line.sound else ""
    )
    outcomes = "; ".join(f"{outcome.value}: {times}" for outcome, times in line.outcomes.items())
    tokens = f"{line.tokens:,} tokens ({line.read:,} read, {line.written:,} written), {line.seconds:.1f} s"
    return f"  {line.recipe}, {line.model}: {line.asked} asked{kinds}. {outcomes}. {tokens}"


def board_report(board: Board) -> dict[str, Any]:
    return {
        "experiment": board.experiment.id,
        "what": board.experiment.what,
        "questions": [score.model_dump(mode="json") for score in board.scores],
        "scoreboard": [line.model_dump(mode="json") for line in experiments.scoreboard(board.scores)],
        "problems": list(board.problems),
    }


def experiment(suite: Suite, args: argparse.Namespace) -> int:
    if args.ask_next:
        record = suite.lab.ask_next(args.experiment, args.yes, dry_run=args.dry_run)
        return put_asked(suite, record, args.yes, args.json)
    board = suite.lab.board(args.experiment)
    if args.json:
        print(json.dumps(board_report(board), indent=2))
        return NOT_OK if board.problems else OK
    asked = sum(bool(score.question.run) for score in board.scores)
    print(f"{board.experiment.id}: {board.experiment.what}")
    print(f"{asked} of {len(board.scores)} questions asked")
    for number, score in enumerate(board.scores, start=1):
        print("\n".join(score_lines(number, score)))
    lines = experiments.scoreboard(board.scores)
    print("scoreboard, by recipe and model:" + ("" if lines else " nothing asked yet"))
    for line in lines:
        print(line_in_words(line))
    print("problems:" + ("".join(f"\n  - {problem}" for problem in board.problems) or " none"))
    return NOT_OK if board.problems else OK


def heard_lines(one: Heard) -> list[str]:
    """One colleague of a round: what asking it came to, what it took, and how it read the work."""
    lines = [f"  {one.question.model}: {one.came.value}"]
    if one.question.run:
        lines[0] += f"; {took_in_words(one)}; {one.question.run}"
    if one.reading:
        lines.append(f"     its reading: {one.reading}")
    lines += [f"     - {note}" for note in one.notes]
    for before in one.earlier:
        lines.append(f"     asked before: {before.came.value}; {took_in_words(before)}; {before.run}")
        lines += [f"       - {note}" for note in before.notes]
    return lines


def took_in_words(one: Heard | Try) -> str:
    """What a run took. A run that was stopped gave no count of its own: it took at least what the program
    had printed of its reading and of its thinking until then."""
    at_least = "at least " if one.estimated else ""
    return f"{at_least}{one.read:,} tokens read, {one.written:,} written, {one.seconds:.1f} s"


def entry_lines(entry: Entry) -> list[str]:
    """One point: what the colleague said, part by part, then Claude's answer to it."""
    point, response = entry.point, entry.response
    lines = [f"  {point.id}"] + [f"     {name}: {text}" for name, text in point.parts.items()]
    if response is None:
        return [*lines, "     Claude: not answered yet"]
    where = f" ({response.where})" if response.where else ""
    lines.append(f"     Claude: {response.taken.value}; {response.novelty.value}{where}. {response.why}")
    found = f": {response.found}" if response.found else ""
    return [*lines, f"     first check: {response.first_check.value}{found}"]


def count_in_words(line: Count) -> str:
    """One line of a round's tally."""
    kinds = ", ".join(f"{times} {kind.value}" for kind, times in line.kinds.items())
    waiting = f"; {line.unanswered} not answered yet" if line.unanswered else ""
    checks = f"{line.survive} survive, {line.fail} fail, {line.unchecked} not checked"
    return (
        f"  {line.model}: {line.points} points ({kinds}). Of the {line.answered} answered: {line.new} new, "
        f"{line.taken} taken; first check: {checks}{waiting}"
    )


def sheet_report(sheet: Sheet) -> dict[str, Any]:
    return {
        "claim_set": sheet.claim_set,
        "round": sheet.round.id,
        "what": sheet.round.what,
        "colleagues": [one.model_dump(mode="json") for one in sheet.heard],
        "points": [entry.model_dump(mode="json") for entry in sheet.entries],
        "tally": [
            line.model_dump(mode="json") | {"answered": line.answered, "unchecked": line.unchecked}
            for line in rounds.tally(sheet.entries)
        ],
        "problems": list(sheet.problems),
    }


def colleague_round(suite: Suite, args: argparse.Namespace) -> int:
    if args.ask_next and args.ask_again:
        raise door.Refused("one question at a time: --ask-next or --ask-again, not both")
    if args.ask_next:
        record = suite.rounds.ask_next(args.claim_set, args.round, args.yes, dry_run=args.dry_run)
        return put_asked(suite, record, args.yes, args.json)
    if args.ask_again:
        record = suite.rounds.ask_again(
            args.claim_set, args.round, args.ask_again, args.yes, dry_run=args.dry_run
        )
        return put_asked(suite, record, args.yes, args.json)
    sheet = suite.rounds.sheet(args.claim_set, args.round)
    if args.json:
        print(json.dumps(sheet_report(sheet), indent=2))
        return NOT_OK if sheet.problems else OK
    asked = sum(bool(one.question.run) for one in sheet.heard)
    print(f"{sheet.claim_set}, {sheet.round.id}: {sheet.round.what}")
    print(f"{asked} of {len(sheet.heard)} colleagues asked")
    for one in sheet.heard:
        print("\n".join(heard_lines(one)))
    print("points:" + ("" if sheet.entries else " none yet"))
    for entry in sheet.entries:
        print("\n".join(entry_lines(entry)))
    lines = rounds.tally(sheet.entries)
    print("tally, by colleague:" + ("" if lines else " nothing to count yet"))
    for line in lines:
        print(count_in_words(line))
    print("problems:" + ("".join(f"\n  - {problem}" for problem in sheet.problems) or " none"))
    return NOT_OK if sheet.problems else OK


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
    elif args.model and (args.yes or args.dry_run):
        outcome = probe.check_clean_start(suite.door, args.model, args.yes, dry_run=args.dry_run)
    else:
        raise door.Refused("give a model and --yes <id> to ask, or --run <id> to judge a stored answer")
    put(clean_start_report(outcome), args.json)
    return OK if outcome.clean or outcome.record.status is Status.DRY_RUN else NOT_OK


def clean_runs(suite: Suite, args: argparse.Namespace) -> int:
    rewritten = door.remove_private_strings(suite.door.ledger, suite.door.private)
    put({"rewritten": rewritten}, args.json)
    return OK


def read_again(suite: Suite, args: argparse.Namespace) -> int:
    record = suite.door.read_again(args.run_id)
    put(asked_report(record, suite.door.findings(record), None), args.json)
    return OK


def hub(suite: Suite, args: argparse.Namespace) -> int:
    if args.found:
        found = Found.ON if args.found == "on" else Found.OFF
        suite.hub_looks.add(Look(at=datetime.now().astimezone().replace(microsecond=0), found=found))
    standing = hub_state.standing(suite.hub_looks.looks())
    if standing is None:
        put({"hub": "nobody has looked"}, args.json)
        return OK
    report = {
        "hub": standing.found.value,
        "looked": standing.looked.isoformat(),
        "found so at each look since": standing.since.isoformat(),
    }
    put(report, args.json)
    return OK


def ideas_report(held: idea_rules.Ideas) -> dict[str, Any]:
    aside = idea_rules.aside(held)
    kept = [
        f"{one.stands.rank}. {one.id} {one.title} ({one.stands.where.value})" for one in idea_rules.kept(held)
    ]
    return {
        "ideas": len(held.ideas),
        "candidates": len(idea_rules.candidates(held)),
        "below the line": len(idea_rules.below(held)),
        "set aside": len(aside),
        "kept, in order": kept,
        "set aside, by reason": [f"{one.id} {one.title} ({one.stands.reason})" for one in aside],
    }


def _changed(held: idea_rules.Ideas, args: argparse.Namespace) -> idea_rules.Ideas:
    """The record of ideas with the one change the command asks for."""
    if args.add_reason:
        held = idea_rules.with_reason(held, args.add_reason)
    why = args.why or ""
    if args.above or args.beneath:
        return idea_rules.moved(held, args.idea, above=args.above or "", beneath=args.beneath or "")
    if args.candidate:
        return idea_rules.to_candidates(held, args.idea, why)
    if args.below:
        return idea_rules.below_the_line(held, args.idea, why)
    if args.aside:
        return idea_rules.set_aside(held, args.idea, args.reason or "", why)
    return held


def ideas(suite: Suite, args: argparse.Namespace) -> int:
    """The ideas of an opening by where each stands; with a change, the record of ideas is written. A
    change the owner asked for on the pages is carried out here, and answered on the desk."""
    held = suite.claim_sets.load(args.claim_set).ideas
    if held is None:
        print(f"refused: {args.claim_set} has no record of ideas", file=sys.stderr)
        return REFUSED
    asked = [args.above, args.beneath, args.candidate, args.below, args.aside]
    changes = sum(1 for one in asked if one)
    if changes > 1 or (changes == 1) != (args.idea is not None) or (args.add_reason and not changes):
        print("refused: name one idea and one change to where it stands", file=sys.stderr)
        return REFUSED
    if changes:
        try:
            held = _changed(held, args)
        except idea_rules.NotDone as stop:
            print(f"refused: {stop}", file=sys.stderr)
            return REFUSED
        suite.claim_sets.write_ideas(args.claim_set, held)
    if args.json:
        print(json.dumps(json.loads(held.model_dump_json()), indent=2))
        return OK
    put(ideas_report(held), False)
    return OK


def step_line(step: search_rules.Step) -> str:
    """One step of a run in a line: where it started, its chain, its domains and what it made. A
    technique the log does not write is marked as Claude's reading."""
    chain = ", ".join(
        link.technique if link.written else f"{link.technique} (Claude's reading)" for link in step.chain
    )
    borrowed = [*step.domains, *(["our earlier work"] if step.earlier else [])]
    came = "in hand" if step.in_hand else (", ".join(step.made) or "no idea")
    on = f" · {' × '.join(borrowed)}" if borrowed else ""
    return f"{step.n}. from {step.start or 'the opening'}: {chain}{on} → {came}"


def steps_report(runs: Sequence[RunNow]) -> dict[str, Any]:
    report: dict[str, Any] = {}
    for one in runs:
        run, held = one.run, one.held
        stands = "going" if run.going else "at rest"
        report[f"run {run.run}"] = f"{len(run.steps)} steps, {stands}"
        report[f"run {run.run}, step by step"] = [step_line(step) for step in run.steps]
        if run.going:
            what = held.what.words if held and held.what else "a stop"
            reason = f": {held.note}" if held and held.note else ""
            report[f"run {run.run} may go on"] = (
                "yes" if held is None else f"no, the owner holds it ({what}{reason})"
            )
    return report or {"runs": "none recorded"}


def steps(suite: Suite, args: argparse.Namespace) -> int:
    """The runs of the search on an opening; with a change, the record of the run is written. It ends
    with 1 when a run is going and the owner's pause or stop holds it."""
    changes = [args.begin, args.made is not None, args.made_nothing, args.rest]
    only_begin = args.start or args.technique or args.domain or args.earlier or args.new_run
    if sum(1 for one in changes if one) > 1 or (only_begin and not args.begin):
        print(
            "refused: one change at a time: --begin with its parts, --made, --made-nothing or --rest",
            file=sys.stderr,
        )
        return REFUSED
    searching = suite.searching
    try:
        if args.begin:
            searching.begin(
                args.claim_set,
                args.start or search_rules.OPENING,
                args.technique or [],
                args.domain or [],
                earlier=args.earlier,
                new_run=args.new_run,
            )
        elif args.made is not None or args.made_nothing:
            searching.made(args.claim_set, args.made or [])
        elif args.rest:
            searching.rest(args.claim_set)
    except search_rules.NotDone as stop:
        print(f"refused: {stop}", file=sys.stderr)
        return REFUSED
    runs = searching.runs(args.claim_set)
    held = any(one.run.going and one.held is not None for one in runs)
    if args.json:
        said = [
            json.loads(one.run.model_dump_json()) | {"held": one.held.id if one.held else None}
            for one in runs
        ]
        print(json.dumps(said, indent=2))
    else:
        put(steps_report(runs), False)
    return NOT_OK if held else OK


def minute(at: datetime) -> str:
    return at.isoformat(timespec="minutes")


def shown_line(one: Shown) -> str:
    """One entry of the desk, as Claude reads it."""
    entry = one.entry
    parts = [f"{entry.id}{' NEW' if one.new else ''}", entry.kind.value]
    parts.append(entry.about.words + (f": {entry.what.words}" if entry.what else ""))
    if entry.items:
        parts.append("of their own choice: " + "; ".join(entry.items))
    if entry.note:
        parts.append(f"their words: {json.dumps(entry.note, ensure_ascii=False)}")
    stop = entry.kind is Kind.STOP
    if entry.sent is not None:
        parts.append(f"{'pressed' if stop else 'sent'} {minute(entry.sent)}")
    if entry.taken_back is not None:
        parts.append(f"taken back {minute(entry.taken_back)}")
    if entry.guards is not None:
        yes = f"a yes to {entry.guards.value}"
        if one.waits:
            held = "the stop holds until then" if stop else "it does not count until then"
            parts.append(f"{yes} waits for their own message to you: {held}")
        elif one.counts or (stop and entry.taken_back is not None):
            parts.append(f"{yes}: act on it only in a turn that began with their own message")
    if entry.reply is not None:
        parts.append(f"your answer: {entry.reply.says}")
    return " · ".join(parts)


def desk_report(sheet: DeskSheet) -> dict[str, Any]:
    stopped = [one for one in sheet.shown if one.holds]
    live = [one for one in sheet.shown if one.counts and one.entry.reply is None]
    waiting = [one for one in sheet.shown if one.waits and not one.holds]
    answered = [one for one in sheet.shown if one.counts and one.entry.reply is not None]
    back = [one for one in sheet.shown if one.entry.taken_back is not None and not one.holds]
    return {
        "the owner last wrote to you": minute(sheet.wrote) if sheet.wrote else "no message is recorded",
        "stops that hold": [shown_line(one) for one in stopped],
        "to act on": [shown_line(one) for one in live],
        "waiting for the owner's own message": [shown_line(one) for one in waiting],
        "answered": [shown_line(one) for one in answered],
        "taken back": [shown_line(one) for one in back],
        "kept by the owner and not sent": f"{sheet.unsent} (not shown to you)",
    }


def desk(suite: Suite, args: argparse.Namespace) -> int:
    if (args.answer is None) != (args.says is None):
        print("refused: --answer <entry> and --says <words> go together", file=sys.stderr)
        return REFUSED
    if args.answer is not None:
        entry = suite.claudes_desk.answer(args.answer, args.says)
        put({"answered": entry.id, "says": entry.reply.says if entry.reply else ""}, args.json)
        return OK
    sheet = suite.claudes_desk.read()
    if args.json:
        entries = [
            one.entry.model_dump(mode="json")
            | {"stands": one.stands.value, "new": one.new, "holds": one.holds, "counts": one.counts}
            | {"waits": one.waits}
            for one in sheet.shown
        ]
        wrote = sheet.wrote.isoformat() if sheet.wrote else None
        print(json.dumps({"wrote": wrote, "unsent": sheet.unsent, "entries": entries}, indent=2))
        return OK
    put(desk_report(sheet), False)
    return OK


QUESTION_READ = {
    "as-it-was": Asked.AS_IT_WAS,
    "changed": Asked.CHANGED,
    "closed": Asked.CLOSED,
    "answered": Asked.ANSWERED,
}


def text_report(one: TextNow) -> dict[str, Any]:
    """One text on its way out, as Claude reads it before a post. The owner's note on a stop is not here:
    it is read on the desk, where reading it is recorded."""
    ready, stop = one.ready, one.ready.held
    report: dict[str, Any] = {
        "claim set": one.claim_set,
        "text": one.text.name,
        "title": one.text.title,
        "characters": len(one.words),
        "stands for the exact text": ready.mark,
        "how it stands": ready.how.value,
        "may it go now": "yes" if ready.may_go else "no",
        "conditions met": f"{ready.met} of {len(ready.conditions)}",
        "conditions": [
            " · ".join((f"{condition.n}. {condition.stands.value}", *condition.says))
            for condition in ready.conditions
        ],
    }
    if stop is not None:
        what = stop.what.words if stop.what else "a stop"
        lifted = (
            f"lifted on the page {minute(stop.taken_back)}; it holds until the owner writes to you"
            if stop.taken_back
            else "in force"
        )
        report["the owner's stop"] = f"{stop.id} · {what} · pressed {minute(stop.kept)} · {lifted}"
    if one.miscut:
        report["its lines"] = one.miscut
    return report


def text(suite: Suite, args: argparse.Namespace) -> int:
    writes = args.question_read is not None or args.posted is not None
    if args.claim_set is None:
        if writes or args.name is not None:
            print("refused: name the claim set of the text", file=sys.stderr)
            return REFUSED
        every = [one for name in suite.claim_sets.ids() for one in suite.texts.of(name)]
        if args.json:
            print(json.dumps([text_report(one) for one in every], indent=2))
            return OK
        for one in every:
            met = (
                f" ({one.ready.met} of {len(one.ready.conditions)} conditions met)"
                if one.text.in_hand
                else ""
            )
            print(f"{one.claim_set} {one.text.name}: {one.ready.how.value}{met}")
        if not every:
            print("no text is recorded")
        return OK
    name = args.name
    if name is None:
        current = in_hand(suite.claim_sets.load(args.claim_set).texts)
        if current is None:
            print(f"refused: {args.claim_set} has no text on its way out; name one", file=sys.stderr)
            return REFUSED
        name = current.name
    if args.question_read is not None and args.posted is not None:
        print("refused: --question-read and --posted are two steps; take one at a time", file=sys.stderr)
        return REFUSED
    if args.question_read is not None:
        suite.text_keeper.question_read(args.claim_set, name, QUESTION_READ[args.question_read])
    if args.posted is not None:
        suite.text_keeper.posted(args.claim_set, name, args.posted)
    one = suite.texts.one(args.claim_set, name)
    put(text_report(one), args.json)
    return OK if writes or one.ready.may_go else NOT_OK


def serve(suite: Suite, args: argparse.Namespace) -> int:
    # Only this command needs what serves the pages, so only it loads those libraries.
    from suite.web import server
    from suite.web.app import build

    try:
        held = server.listen(args.port)
    except server.PortTaken as stop:
        print(f"refused: {stop}", file=sys.stderr)
        return REFUSED
    pages = build(suite.pages, server.origins(args.port))
    print(
        f"The pages are at http://localhost:{args.port}/ on this computer only. Stop with Ctrl-C.", flush=True
    )
    server.serve(pages, held)
    return OK


def parser() -> argparse.ArgumentParser:
    top = argparse.ArgumentParser(prog="suite", description="The research suite.")
    commands = top.add_subparsers(dest="command", required=True)

    def any_claim_sets(command: argparse.ArgumentParser) -> None:
        command.add_argument(
            "claim_sets", nargs="*", metavar="claim-set", help="such as tasks/475edf736ec8; all if none"
        )

    def one_claim(command: argparse.ArgumentParser) -> None:
        command.add_argument("claim_set", metavar="claim-set", help="such as tasks/475edf736ec8")
        command.add_argument("claim", help="a claim's id in claims.json, such as S3")

    whole = commands.add_parser("validate", help="read the records and say whether they hold together")
    any_claim_sets(whole)
    whole.set_defaults(run=validate)

    trusted = commands.add_parser(
        "status", help="how far each claim can be trusted, worked out from the records"
    )
    any_claim_sets(trusted)
    trusted.set_defaults(run=status)

    claim = commands.add_parser("show", help="one claim: what it says, what it rests on, how it stands")
    one_claim(claim)
    claim.set_defaults(run=show)

    seen = commands.add_parser(
        "look", help="write a critic's look at a claim, from its kept run, into the claim set's reviews"
    )
    one_claim(seen)
    seen.add_argument("run_id", metavar="run", help="the run that looked, by its id in runs/")
    seen.set_defaults(run=look)

    stand = commands.add_parser("checks", help="where each declared check stands; nothing is run")
    any_claim_sets(stand)
    stand.set_defaults(run=checks)

    lines = commands.add_parser(
        "readings", help="how Claude's plain-words lines stand against what they read; nothing is written"
    )
    any_claim_sets(lines)
    lines.set_defaults(run=readings)

    one = commands.add_parser("check", help="run checks of a claim set and keep the results")
    one.add_argument("claim_set", metavar="claim-set", help="such as tasks/475edf736ec8")
    one.add_argument("checks", nargs="*", metavar="check", help="a check's id in checks.json; all if none")
    one.add_argument("--claim", default="", help="the checks this claim's evidence names")
    one.add_argument(
        "--stale", action="store_true", help="only those with no result, or whose files have changed since"
    )
    one.set_defaults(run=check)

    traced = commands.add_parser("numbers", help="trace each number of the texts to its declared source")
    any_claim_sets(traced)
    traced.set_defaults(run=numbers)

    quoted = commands.add_parser(
        "sources", help="hold each passage kept from an opened source against the kept copy of that source"
    )
    any_claim_sets(quoted)
    quoted.set_defaults(run=sources)

    critic = commands.add_parser("ask", help="put a recipe's question about a claim or a text to a model")
    critic.add_argument("recipe", help="a way of asking a critic, such as attack")
    critic.add_argument("claim_set", metavar="claim-set", help="such as tasks/475edf736ec8")
    critic.add_argument(
        "about",
        metavar="claim-or-text",
        help="a claim's id, such as S3; for a recipe that reads a text, a file of the claim set",
    )
    critic.add_argument(
        "--answers",
        default="",
        metavar="FILE",
        help="for a recipe that holds a text against a question: the file of the claim set with the question",
    )
    critic.add_argument("--model", required=True, help="a model's key in config/models.toml")
    critic.add_argument("--yes", default="", help="the id of the owner's yes that covers the question")
    critic.add_argument("--why", default="", help="why this model is asked; kept with the record, never sent")
    critic.add_argument(
        "--dry-run", action="store_true", help="write the question to runs/previews/; send nothing"
    )
    critic.set_defaults(run=ask)

    lab = commands.add_parser(
        "experiment", help="an experiment of the critic lab: its scores, or its next question"
    )
    lab.add_argument("experiment", help="an experiment's id, such as first-look")
    lab.add_argument("--ask-next", action="store_true", help="put its next question that has not been asked")
    lab.add_argument("--yes", default="", help="the id of the owner's yes that covers the question")
    lab.add_argument(
        "--dry-run", action="store_true", help="with --ask-next: write the question out and send nothing"
    )
    lab.set_defaults(run=experiment)

    together = commands.add_parser(
        "round", help="a colleague round of an opening: what was said and answered, or its next question"
    )
    together.add_argument("claim_set", metavar="claim-set", help="such as tasks/475edf736ec8")
    together.add_argument("round", help="a round's id, such as round-1")
    together.add_argument(
        "--ask-next", action="store_true", help="put the round's question to its next colleague"
    )
    together.add_argument(
        "--ask-again",
        default="",
        metavar="MODEL",
        help="put the question once more to a colleague whose run brought no answer (the owner's word only)",
    )
    together.add_argument("--yes", default="", help="the id of the owner's yes that covers the question")
    together.add_argument(
        "--dry-run", action="store_true", help="with a question: write it out and send nothing"
    )
    together.set_defaults(run=colleague_round)

    start = commands.add_parser("clean-start", help="ask a model what it was shown at start-up, and judge it")
    start.add_argument("model", nargs="?", help="a model's key in config/models.toml")
    start.add_argument("--yes", default="", help="the id of the owner's yes that covers the question")
    start.add_argument("--run", dest="run_id", help="judge this stored record again; nothing is sent")
    start.add_argument(
        "--dry-run", action="store_true", help="write the question to runs/previews/; send nothing"
    )
    start.set_defaults(run=clean_start)

    runs = commands.add_parser("clean-runs", help="rewrite stored answers that hold a private string")
    runs.set_defaults(run=clean_runs)

    again = commands.add_parser(
        "read-again", help="read a stored run anew from what the program printed for it; nothing is sent"
    )
    again.add_argument("run_id", metavar="run", help="a run's id in runs/")
    again.set_defaults(run=read_again)

    seen_hub = commands.add_parser("hub", help="how the hub stood at the last look; nothing is looked at")
    seen_hub.add_argument("--found", choices=("on", "off"), help="write down what a look just found")
    seen_hub.set_defaults(run=hub)

    found = commands.add_parser("ideas", help="the ideas of an opening by where each stands")
    found.add_argument("claim_set", metavar="claim-set", help="such as tasks/475edf736ec8")
    found.add_argument("idea", nargs="?", help="the idea to change, such as R-4")
    found.add_argument("--above", metavar="IDEA", help="put it directly above this idea in the order")
    found.add_argument("--beneath", metavar="IDEA", help="put it directly beneath this idea in the order")
    found.add_argument("--candidate", action="store_true", help="make it the last of the candidates")
    found.add_argument("--below", action="store_true", help="make it the first idea below the line")
    found.add_argument("--aside", action="store_true", help="set it aside, with --reason and --why")
    found.add_argument("--reason", metavar="WORDS", help="one of the record's reasons to set an idea aside")
    found.add_argument("--add-reason", metavar="WORDS", help="a reason the record does not list yet")
    found.add_argument("--why", metavar="WORDS", help="why it stands there, in Claude's plain words")
    found.set_defaults(run=ideas)

    search = commands.add_parser("steps", help="the runs of the search on an opening, step by step")
    search.add_argument("claim_set", metavar="claim-set", help="such as tasks/475edf736ec8")
    search.add_argument("--begin", action="store_true", help="begin a step of the run that is going")
    search.add_argument("--start", metavar="IDEA", help="the idea it starts from; the opening when left out")
    search.add_argument(
        "--technique", metavar="CODE", action="append", help="a technique of its chain, in order"
    )
    search.add_argument(
        "--domain", metavar="NAME", action="append", help="a domain its frame collision collides"
    )
    search.add_argument("--earlier", action="store_true", help="it borrows from our own earlier work")
    search.add_argument("--new-run", action="store_true", help="begin it as the first step of a new run")
    search.add_argument("--made", metavar="IDEA", nargs="+", help="write the step in hand: the ideas it made")
    search.add_argument("--made-nothing", action="store_true", help="write the step in hand: it made no idea")
    search.add_argument("--rest", action="store_true", help="the run that is going rests")
    search.set_defaults(run=steps)

    served = commands.add_parser("serve", help="serve the pages on this computer only, until stopped")
    served.add_argument("--port", type=int, default=PAGES_PORT, help=f"default {PAGES_PORT}")
    served.set_defaults(run=serve)

    owners = commands.add_parser("desk", help="what the owner sent or stopped on the pages")
    owners.add_argument("--answer", metavar="ENTRY", help="the entry to answer, as the desk numbers it")
    owners.add_argument("--says", metavar="WORDS", help="what came of it, in plain words")
    owners.set_defaults(run=desk)

    going = commands.add_parser("text", help="the texts on their way to the hub, and whether one may go")
    going.add_argument("claim_set", nargs="?", metavar="claim-set", help="such as tasks/475edf736ec8")
    going.add_argument("name", nargs="?", metavar="text", help="the text's name; the one on its way if none")
    going.add_argument(
        "--question-read", choices=tuple(QUESTION_READ), help="how the question was just found"
    )
    going.add_argument("--posted", metavar="ID", help="the hub's name for the post just made")
    going.set_defaults(run=text)

    answering = (
        whole,
        trusted,
        claim,
        seen,
        stand,
        lines,
        one,
        traced,
        quoted,
        critic,
        lab,
        together,
        start,
        runs,
        again,
        seen_hub,
        owners,
        going,
        found,
        search,
    )
    for command in answering:
        command.add_argument("--json", action="store_true", help="answer in JSON")
    return top


def main(argv: Sequence[str] | None = None, suite: Suite | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        return int(args.run(suite or Suite(*app.places()), args))
    except (door.Refused, looks.NotALook, app.NotSetUp, NotThere, Broken, NotDone, Misplaced) as stop:
        print(f"refused: {stop}", file=sys.stderr)
        return REFUSED
