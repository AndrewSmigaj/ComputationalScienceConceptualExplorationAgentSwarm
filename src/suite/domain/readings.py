"""Claude's plain words about an opening: where it stands in a line or two, each statement and each idea
in a sentence and under a short name, and a short name for each check (readings.json).

Nobody has checked these lines. Each is tied to what it reads: a statement's line to the statement as it
is worded, an idea's line to the idea as the record of ideas states it, a check's name to what the check
is declared to run, the opening's line to the exact text on its way out. When what a line reads
changes, the line stays and is marked as written for an earlier wording; it is never shown as if it spoke
for the new one. (What a text says and what its question asks are kept with the text, suite.domain.texts.)
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum
from typing import Literal

from pydantic import Field

from suite.domain.checks import Check, declaration
from suite.domain.claims import Claim, wording
from suite.domain.ideas import Idea
from suite.domain.shapes import Record


class OfOpening(Record):
    """Where the opening stands, written for one exact text on its way out."""

    text: str = Field(min_length=1)  # that text, by its name
    of: str = Field(min_length=1)  # what stands for it, word for word (suite.domain.texts.mark_of)
    plain: str = Field(min_length=1)  # where the opening stands, in a line or two
    found: str = ""  # what it found so far


class OfStatement(Record):
    id: str = Field(min_length=1)
    of: str = Field(min_length=1)  # what stands for the statement as it was worded (claims.wording)
    name: str = Field(min_length=1)  # a short name for it
    says: str = Field(min_length=1)  # the statement in plain words


class OfCheck(Record):
    id: str = Field(min_length=1)
    of: str = Field(min_length=1)  # what stands for the check as it was declared (checks.declaration)
    name: str = Field(min_length=1)


class OfIdea(Record):
    id: str = Field(min_length=1)
    of: str = Field(min_length=1)  # what stands for the idea as the record states it (claims.wording)
    name: str = Field(min_length=1)  # a short name for it
    says: str = Field(min_length=1)  # the idea in plain words
    gain: str = ""  # what is gained if it holds


class OfWord(Record):
    """A word of the opening's mathematics in plain words. It reads no record, so it cannot go out of
    date against one: it is written to explain, and nobody has checked it."""

    word: str = Field(min_length=1)
    means: str = Field(min_length=1)


class Readings(Record):
    """readings.json."""

    version: Literal[1]
    opening: OfOpening | None = None
    statements: tuple[OfStatement, ...] = ()
    checks: tuple[OfCheck, ...] = ()
    ideas: tuple[OfIdea, ...] = ()
    words: tuple[OfWord, ...] = ()  # the words of its mathematics, for the key


@dataclass(frozen=True)
class Plain:
    """One of Claude's lines as it stands against what it reads now."""

    says: str = ""
    name: str = ""
    more: str = ""
    earlier: bool = False  # what it reads has changed since it was written


def of_statement(readings: Readings | None, claim: Claim) -> Plain | None:
    """Claude's line on a statement, marked when the statement was worded anew since; None without one."""
    held = readings.statements if readings else ()
    one = next((one for one in held if one.id == claim.id), None)
    if one is None:
        return None
    return Plain(says=one.says, name=one.name, earlier=one.of != claim.wording)


def name_of(readings: Readings | None, claim: Claim) -> str:
    """What a statement goes by on every page: Claude's short name for it, or its record's title where
    none is written."""
    line = of_statement(readings, claim)
    return line.name if line else claim.title


def of_idea(readings: Readings | None, idea: Idea) -> Plain | None:
    """Claude's line on an idea, with what is gained if it holds as `more`; marked when the idea was
    stated anew since. None without one."""
    held = readings.ideas if readings else ()
    one = next((one for one in held if one.id == idea.id), None)
    if one is None:
        return None
    return Plain(says=one.says, name=one.name, more=one.gain, earlier=one.of != wording(idea.statement))


def idea_name(readings: Readings | None, idea: Idea) -> str:
    """What an idea goes by on every page: Claude's short name for it, or its record's title where none
    is written."""
    line = of_idea(readings, idea)
    return line.name if line else idea.title


def of_check(readings: Readings | None, check: Check) -> Plain | None:
    """Claude's name for a check, marked when the check was declared anew since; None without one."""
    held = readings.checks if readings else ()
    one = next((one for one in held if one.id == check.id), None)
    if one is None:
        return None
    return Plain(name=one.name, earlier=one.of != declaration(check))


def of_opening(readings: Readings | None, text: str, mark: str) -> Plain | None:
    """Claude's line on where the opening stands. `text` and `mark` are the text on its way out now, by
    its name and by what stands for its exact words; both are empty when none is. None without a line."""
    one = readings.opening if readings else None
    if one is None:
        return None
    return Plain(says=one.plain, more=one.found, earlier=(one.text, one.of) != (text, mark))


class Fits(StrEnum):
    """How a line stands against what it reads."""

    YES = "fits"
    EARLIER = "written for an earlier wording"
    NONE = "no line yet"


@dataclass(frozen=True)
class Row:
    """One thing Claude's lines are about: what stands for it now, and how its line stands."""

    kind: str  # opening, statement, check or idea
    id: str
    now: str  # what stands for it as it is now; a line that fits carries this
    fits: Fits


def _fits(line: Plain | None) -> Fits:
    if line is None:
        return Fits.NONE
    return Fits.EARLIER if line.earlier else Fits.YES


def rows(
    readings: Readings | None,
    claims: Sequence[Claim],
    checks: Sequence[Check],
    text: str,
    mark: str,
    ideas: Sequence[Idea] = (),
) -> tuple[Row, ...]:
    """Everything of an opening that a line is written about, each with how its line stands: what Claude
    goes through to keep the lines in step with what they read."""
    opening = [Row("opening", text, mark, _fits(of_opening(readings, text, mark)))] if text else []
    statements = [Row("statement", one.id, one.wording, _fits(of_statement(readings, one))) for one in claims]
    declared = [Row("check", one.id, declaration(one), _fits(of_check(readings, one))) for one in checks]
    found = [Row("idea", one.id, wording(one.statement), _fits(of_idea(readings, one))) for one in ideas]
    return (*opening, *statements, *declared, *found)


def problems(
    readings: Readings, claims: Sequence[Claim], checks: Sequence[Check], ideas: Sequence[Idea] = ()
) -> list[str]:
    """What in the lines does not hold together: two lines about one thing, or a line about something
    that is not there. A line written for an earlier wording is no problem: it is shown as that."""
    found = []
    for kind, ids, there in (
        ("statement", [one.id for one in readings.statements], {one.id for one in claims}),
        ("check", [one.id for one in readings.checks], {one.id for one in checks}),
        ("idea", [one.id for one in readings.ideas], {one.id for one in ideas}),
    ):
        twice = sorted(name for name, times in Counter(ids).items() if times > 1)
        found += [f"readings: the {kind} '{name}' has more than one line" for name in twice]
        found += [
            f"readings: a line is about the {kind} '{name}', which is not there"
            for name in sorted(set(ids) - there)
        ]
    return found
