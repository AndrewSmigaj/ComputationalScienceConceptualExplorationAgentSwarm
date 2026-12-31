"""Claims: a statement, its proof as numbered steps, and the evidence for it."""

from __future__ import annotations

from enum import StrEnum
from typing import Literal, Self

from pydantic import model_validator

from suite.domain.checks import fingerprint
from suite.domain.forecasts import Forecast
from suite.domain.shapes import Record


class Kind(StrEnum):
    """What a piece of evidence is."""

    LEAN = "lean"
    SCRIPT = "script"
    BY_HAND = "by hand"
    LITERATURE = "literature"
    HUB = "hub"


RUNNABLE = frozenset({Kind.LEAN, Kind.SCRIPT})


class Covers(StrEnum):
    """How much of the statement a piece of evidence supports."""

    WHOLE = "the whole statement"
    PART = "a part"
    INSTANCES = "instances only"


class Evidence(Record):
    """One thing a claim rests on. Lean and script evidence names a check that can be run again; evidence
    from the literature or the hub names its source; evidence by hand is the argument itself."""

    kind: Kind
    covers: Covers
    what: str = ""  # which part or which instances, in words; needed unless it covers the whole statement
    check: str = ""  # lean, script: the check's id in checks.json
    # lean, script: the claim set that declares the check, when it is not the claim's own. An item drawn from
    # a claim of another claim set rests on that claim's checks, which are run there and not here.
    declared_in: str = ""
    source: str = ""  # literature: the work; hub: the note or task
    opened: bool | None = None  # literature: whether the source itself was opened and read
    reference: str = ""  # literature: the opened source it was read in, by its id in references.json
    passages: tuple[int, ...] = ()  # literature: the passages kept from that source which it rests on

    @model_validator(mode="after")
    def _fits_its_kind(self) -> Self:
        wrong = []
        if self.covers is not Covers.WHOLE and not self.what:
            wrong.append("evidence for a part or for instances says which, in 'what'")
        if (self.kind in RUNNABLE) != bool(self.check):
            wrong.append("lean and script evidence names a check, and no other kind does")
        if self.declared_in and not self.check:
            wrong.append("only evidence that names a check says which claim set declares it")
        if (self.kind in {Kind.LITERATURE, Kind.HUB}) != bool(self.source):
            wrong.append("evidence from the literature or the hub names its source, and no other kind does")
        if (self.kind is Kind.LITERATURE) != (self.opened is not None):
            wrong.append(
                "evidence from the literature says whether the source was opened, and no other kind does"
            )
        if self.reference and not self.opened:
            wrong.append("only evidence from a source that was opened names a reference")
        if bool(self.reference) != bool(self.passages):
            wrong.append(
                "evidence that names a reference says which of its passages it rests on, and no other does"
            )
        if wrong:
            raise ValueError("; ".join(wrong))
        return self


def wording(statement: str) -> str:
    """What stands for a statement as it is worded: it changes whenever a word of the statement does, and
    not when only its spacing or its line breaks do."""
    return fingerprint(" ".join(statement.split()).encode("utf-8"))


class Step(Record):
    """One numbered step of a proof, so that a critic can point at it."""

    n: int
    text: str


class Place(Record):
    """Where a claim was written down first: a heading in one of the claim set's Markdown files."""

    file: str
    heading: str


class Claim(Record):
    id: str
    title: str
    statement: str
    place: Place
    label: str  # how far to trust it, in the words typed by hand where it was written down
    ideas: tuple[str, ...] = ()  # the ideas in ideas.json it came from
    proof: tuple[Step, ...] = ()
    evidence: tuple[Evidence, ...] = ()
    looked_in: tuple[str, ...] = ()  # sources opened in which it was looked for and not found
    forecast: Forecast | None = None  # the question it answers, without our answer, if one is written

    @property
    def wording(self) -> str:
        """What stands for its statement as it is worded now. A look at the claim keeps the wording it was
        of, so that a look at an earlier wording can be told from a look at this one."""
        return wording(self.statement)

    @property
    def checks(self) -> tuple[str, ...]:
        """The checks of its own claim set that its evidence names, each once. A check declared in another
        claim set is run there, and how it stands is said there."""
        return tuple(sorted({one.check for one in self.evidence if one.check and not one.declared_in}))

    @model_validator(mode="after")
    def _steps_are_numbered_from_one(self) -> Self:
        if [step.n for step in self.proof] != list(range(1, len(self.proof) + 1)):
            raise ValueError("the steps of a proof are numbered 1, 2, 3, ... in order")
        return self


class ClaimsFile(Record):
    """claims.json."""

    version: Literal[1]
    claims: tuple[Claim, ...]
