"""Checks: what can be run again to support a claim, what a run came to, and whether that still stands.

The rules are here: which files a check may read, when a value it produced is the value expected, and when
an old result no longer speaks for the check. Running a check is not here (suite.checks)."""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Iterable, Mapping, Sequence
from datetime import datetime
from enum import StrEnum
from typing import Annotated, Any, Literal, Self, assert_never

from pydantic import AfterValidator, Field, model_validator

from suite.domain.shapes import Record

# A Lean name as our files use them: Maj3Level.count_law. It is written into Lean source, so nothing else
# may pass.
LEAN_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_']*(\.[A-Za-z_][A-Za-z0-9_']*)*")
LONGEST_SHOWN = 80


def fingerprint(content: bytes) -> str:
    """What stands for a file's content: it changes whenever the content does."""
    return hashlib.sha256(content).hexdigest()


def _inside(name: str) -> str:
    if "\\" in name or any(part in ("", ".", "..") for part in name.split("/")):
        raise ValueError(f"'{name}' is not a plain path from the claim set's folder")
    return name


def _lean_name(name: str) -> str:
    if not LEAN_NAME.fullmatch(name):
        raise ValueError(f"'{name}' is not a Lean name the suite will write into a file")
    return name


# A file of the claim set, as its path from the claim set's folder.
Name = Annotated[str, AfterValidator(_inside)]
Scalar = bool | int | float | str
# The way to a value inside a JSON file: a name for an entry of a table, a position from 0 in a list.
At = tuple[str | int, ...]


def shown(at: Sequence[str | int]) -> str:
    """An address as a person reads it: two_level[297].top"""
    parts = [f"[{step}]" if isinstance(step, int) else f".{step}" for step in at]
    return "".join(parts).removeprefix(".") or "the whole file"


class Expect(Record):
    """One value a script must produce: where it is in a file the script writes, and what it must be.
    Exactly one of `equals`, `within` and `count` says what."""

    file: Name
    at: At
    equals: Scalar | None = None  # exactly this value
    within: tuple[float, float] | None = None  # a number in this band, both ends allowed
    count: int | None = None  # a list or a table with this many entries

    @model_validator(mode="after")
    def _says_one_thing(self) -> Self:
        if sum(given is not None for given in (self.equals, self.within, self.count)) != 1:
            raise ValueError("an expected value says exactly one of: equals, within, count")
        if self.within is not None and self.within[0] > self.within[1]:
            raise ValueError("a band is written from its low end to its high end")
        return self


class LeanCheck(Record):
    """A Lean file that must compile, with the theorems that must rest on the standard axioms only."""

    kind: Literal["lean compile"]
    id: str
    what: str
    file: Name
    theorems: tuple[Annotated[str, AfterValidator(_lean_name)], ...]  # full names, namespace included


class ScriptCheck(Record):
    """A script of the claim set that must run to its end without an error, within its time limit, and
    produce the values expected of it. It runs on a copy of the files it declares and no others, so a file
    it reads without declaring is not there."""

    kind: Literal["script"]
    id: str
    what: str
    script: Name
    args: tuple[str, ...] = ()
    seconds: int = Field(gt=0)  # the time limit
    code: tuple[Name, ...] = ()  # the other Python files it uses; left empty, every Python file counts
    reads: tuple[Name, ...] = ()  # the other files it reads: a table an earlier check wrote
    writes: tuple[Name, ...] = ()  # the files it writes; a passing run leaves them in the claim set
    expects: tuple[Expect, ...] = ()

    @model_validator(mode="after")
    def _expects_only_what_it_writes(self) -> Self:
        strays = sorted({expect.file for expect in self.expects} - set(self.writes))
        if strays:
            raise ValueError(f"values are expected in {', '.join(strays)}, which the check does not write")
        return self


# A new kind of check is a new shape here and its runner in suite.checks.
Check = Annotated[LeanCheck | ScriptCheck, Field(discriminator="kind")]


class ChecksFile(Record):
    """checks.json."""

    version: Literal[1]
    checks: tuple[Check, ...]


def named(check: Check) -> tuple[str, ...]:
    """The files a check names as there to be read. Each must be in the claim set."""
    match check:
        case LeanCheck():
            return (check.file,)
        case ScriptCheck():
            return (check.script, *check.code, *check.reads)
    assert_never(check)


def inputs(check: Check, files: Iterable[str]) -> tuple[str, ...]:
    """The files a check can read when it runs, given every file its claim set holds. A script that does
    not say which Python files it uses can read all of them, so a forgotten one cannot hide a change."""
    if isinstance(check, ScriptCheck) and not check.code:
        return tuple(sorted({*named(check), *(name for name in files if name.endswith(".py"))}))
    return tuple(sorted(set(named(check))))


def writer(file: str, checks: Iterable[Check]) -> ScriptCheck | None:
    """The declared check that writes a file, if one does."""
    return next((one for one in checks if isinstance(one, ScriptCheck) and file in one.writes), None)


def declaration(check: Check) -> str:
    """The fingerprint of what a check says is to be run. Its description is not part of that."""
    said = check.model_dump(mode="json", exclude={"what"}, exclude_defaults=True)
    return fingerprint(json.dumps(said, sort_keys=True).encode())


class Missing(LookupError):
    """There is no value at an address."""


def _has(holder: object, step: str | int) -> bool:
    if isinstance(step, str):
        return isinstance(holder, dict) and step in holder
    return isinstance(holder, list) and 0 <= step < len(holder)


def value_at(document: object, at: Sequence[str | int]) -> object:
    """The value at an address in what a JSON file holds, or `Missing`."""
    here: Any = document
    for depth, step in enumerate(at, start=1):
        if not _has(here, step):
            raise Missing(f"there is nothing at {shown(at[:depth])}")
        here = here[step]
    return here


def _number(value: object) -> bool:
    return isinstance(value, int | float) and not isinstance(value, bool)


def _same(found: object, wanted: Scalar) -> bool:
    """Equal as values of one kind: 3 is 3.0, and true is not 1."""
    if _number(found) and _number(wanted):
        return found == wanted
    return type(found) is type(wanted) and found == wanted


def unmet(expect: Expect, document: object) -> str | None:
    """Why what a file holds is not what was expected of it, or None when it is."""
    try:
        found = value_at(document, expect.at)
    except Missing as missing:
        return f"{expect.file}: {missing}"
    where = f"{expect.file}: {shown(expect.at)}"
    seen = repr(found) if len(repr(found)) <= LONGEST_SHOWN else repr(found)[:LONGEST_SHOWN] + "..."
    if expect.count is not None:
        if not isinstance(found, list | dict):
            return f"{where} is {seen}, which has no entries to count"
        return None if len(found) == expect.count else f"{where} has {len(found)} entries, not {expect.count}"
    if expect.within is not None:
        low, high = expect.within
        if not isinstance(found, int | float) or isinstance(found, bool):
            return f"{where} is {seen}, not a number"
        return None if low <= found <= high else f"{where} is {seen}, outside {low} to {high}"
    assert expect.equals is not None
    return None if _same(found, expect.equals) else f"{where} is {seen}, not {expect.equals!r}"


class Outcome(StrEnum):
    PASSED = "pass"
    FAILED = "fail"
    # The check gave no verdict: its program is missing, it was stopped at its time limit, the tool broke.
    COULD_NOT_RUN = "could not run"


class Verdict(Record):
    """What running a check came to, as its runner reports it."""

    outcome: Outcome
    reasons: tuple[str, ...] = ()  # why it failed or could not run
    notes: tuple[str, ...] = ()  # what else it said: a compiler's warnings
    seconds: float  # by the clock, the wait for this computer's turn included
    wrote: dict[str, str] = {}  # each file a passing run left in the claim set, with its fingerprint
    by: str = ""  # what ran it: the judge image, the version of Python


def could_not_run(*reasons: str) -> Verdict:
    """The verdict on a check that was never started."""
    return Verdict(outcome=Outcome.COULD_NOT_RUN, reasons=reasons, seconds=0.0)


class Result(Record):
    """One line of checks/results.jsonl: a check was run."""

    check: str
    at: datetime
    declared: str  # the fingerprint of the check's declaration at that time
    read: dict[str, str]  # each file it could read, with its fingerprint when the run started
    verdict: Verdict


def out_of_date(
    check: Check, result: Result, files: Iterable[str], now: Mapping[str, str]
) -> tuple[str, ...]:
    """Why a result no longer speaks for its check: what has changed since. Empty while it still does.
    `files` is every file of the claim set, `now` the fingerprint of each file that matters and is there."""
    changes = []
    if result.declared != declaration(check):
        changes.append("the check's declaration has changed")
    readable = set(inputs(check, files))
    for name in sorted(readable | set(result.read)):
        if name not in result.read:
            changes.append(f"{name} is new among the files it reads")
        elif name not in now:
            changes.append(f"{name} is gone")
        elif name in readable and now[name] != result.read[name]:
            changes.append(f"{name} has changed")
    changes += [
        f"{name} is not as the check left it"
        for name, left in sorted(result.verdict.wrote.items())
        if now.get(name) != left
    ]
    return tuple(changes)


class Standing(Record):
    """Where a declared check stands: its last result, and what has changed since that was made."""

    check: str
    last: Result | None = None
    changed: tuple[str, ...] = ()

    @property
    def fresh(self) -> bool:
        """A result is there and nothing it rests on has changed."""
        return self.last is not None and not self.changed

    @property
    def holds(self) -> bool:
        """The check passed, and that still speaks for it."""
        return self.last is not None and not self.changed and self.last.verdict.outcome is Outcome.PASSED

    @property
    def word(self) -> str:
        if self.last is None:
            return "never run"
        return self.last.verdict.outcome.value + (", stale" if self.changed else "")


def matters(check: Check, last: Result | None, files: Iterable[str]) -> set[str]:
    """The files whose fingerprints decide whether `last` still speaks for the check."""
    earlier = set() if last is None else {*last.read, *last.verdict.wrote}
    return {*inputs(check, files), *earlier}


def last_of(results: Sequence[Result], check_id: str) -> Result | None:
    """The latest result of a check: the results are kept in the order they were made."""
    return next((result for result in reversed(results) if result.check == check_id), None)


def standing(
    check: Check, results: Sequence[Result], files: Iterable[str], now: Mapping[str, str]
) -> Standing:
    last = last_of(results, check.id)
    changed = () if last is None else out_of_date(check, last, tuple(files), now)
    return Standing(check=check.id, last=last, changed=changed)
