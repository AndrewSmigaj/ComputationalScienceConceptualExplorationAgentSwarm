"""The Lean check: a copy of the file, with an audit of the named theorems' axioms added, must compile.

The audit is what makes a pass mean something. A proof left out with `sorry` compiles with a warning and
`og lean` lets it pass; with the audit added the same file is refused (tried on 2026-12-29)."""

from __future__ import annotations

import shutil
from collections.abc import Sequence
from pathlib import Path

from pydantic import BaseModel, ValidationError

from suite.checks.commands import Commands, Done
from suite.checks.scratch import copy_of, last_lines
from suite.domain.checks import LeanCheck, Outcome, Verdict, could_not_run

ADDED = "-- Added by the suite: the named theorems may rest on the standard axioms only."
AUDIT = """\
open Lean Elab Command in
elab "#suite_assert_axioms " id:ident : command => do
  let name := id.getId
  unless (← getEnv).contains name do
    throwError "no declaration named {name}"
  for used in (← collectAxioms name) do
    unless used == ``propext || used == ``Classical.choice || used == ``Quot.sound do
      throwError "{name} rests on the axiom {used}, which is not on the allowed list"
"""
LONGEST = 600  # characters kept of one message of the compiler's
MOST_WARNINGS = 8
ERROR = "error"  # og's word for a message that stops the compile; any other severity is a warning
# og's word for a file that does not compile. Every other refusal means the check gave no verdict.
DOES_NOT_COMPILE = "lean-failed"


def warned(warnings: Sequence[str]) -> tuple[str, ...]:
    """The compiler's warnings as notes: the first of them, and how many more there were."""
    more = len(warnings) - MOST_WARNINGS
    return (*warnings[:MOST_WARNINGS], *([f"and {more} more warnings"] if more > 0 else []))


def audited(source: str, theorems: Sequence[str]) -> str:
    """The Lean file with the audit after it: one assertion for each named theorem."""
    asserts = "".join(f"#suite_assert_axioms {name}\n" for name in theorems)
    return f"{source.rstrip()}\n\n{ADDED}\n{AUDIT}\n{asserts}"


class Message(BaseModel):
    line: int
    col: int
    message: str
    severity: str = ERROR


class Said(BaseModel):
    """What `og lean --json` prints, as far as the suite reads it."""

    ok: bool
    image: str = ""
    refused: str = ""
    fact: str = ""
    errors: tuple[Message, ...] = ()
    warnings: tuple[Message, ...] = ()


def verdict_of(done: Done, check: LeanCheck, scratch: Path, limit: int) -> Verdict:
    """The verdict in og's answer."""

    def told(messages: Sequence[Message], longest: int) -> list[str]:
        return [f"{check.file}:{said.line}:{said.col}: {said.message.strip()[:longest]}" for said in messages]

    if done.timed_out:
        reasons: tuple[str, ...] = (f"it was stopped at its time limit of {limit} s",)
        return Verdict(outcome=Outcome.COULD_NOT_RUN, reasons=reasons, seconds=done.seconds)
    try:
        said = Said.model_validate_json(done.out)
    except ValidationError:
        reasons = ("og's answer could not be read", *last_lines(done.out + done.err, scratch))
        return Verdict(outcome=Outcome.COULD_NOT_RUN, reasons=reasons, seconds=done.seconds)
    # With --warnings, og lists a refused file's warnings among its errors.
    messages = (*said.errors, *said.warnings)
    errors = told([one for one in messages if one.severity == ERROR], LONGEST)
    warnings = told([one for one in messages if one.severity != ERROR], LONGEST)
    notes = warned([line.splitlines()[0] for line in warnings])
    if said.ok:
        return Verdict(outcome=Outcome.PASSED, notes=notes, seconds=done.seconds, by=said.image)
    fact = said.fact.replace(f"{scratch}/", "")
    if said.refused == DOES_NOT_COMPILE:
        reasons = tuple(errors) or (fact,)
        return Verdict(outcome=Outcome.FAILED, reasons=reasons, notes=notes, seconds=done.seconds)
    reasons = (f"og refused ({said.refused or 'no word for it'}): {fact}",)
    return Verdict(outcome=Outcome.COULD_NOT_RUN, reasons=reasons, seconds=done.seconds)


class LeanRunner:
    def __init__(self, root: Path, commands: Commands, og: str, seconds: int) -> None:
        self.root, self.commands, self.og, self.seconds = root, commands, og, seconds

    def run(self, claim_set_id: str, check: LeanCheck, inputs: Sequence[str]) -> Verdict:
        program = shutil.which(self.og)
        if program is None:
            return could_not_run(f"the program '{self.og}' is not on the PATH")
        with copy_of(self.root / claim_set_id, inputs) as scratch:
            copy = scratch / check.file
            copy.write_text(audited(copy.read_text(encoding="utf-8"), check.theorems), encoding="utf-8")
            done = self.commands.run(
                [program, "lean", str(copy), "--warnings", "--json"],
                cwd=scratch,
                seconds=self.seconds,
                why=f"{claim_set_id}: {check.id}",
            )
            return verdict_of(done, check, scratch, self.seconds)
