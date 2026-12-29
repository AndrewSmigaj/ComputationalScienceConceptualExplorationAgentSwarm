"""The numbers a text states, and where each comes from.

Each decimal in a finding's text names its source: a value in a file that a declared check wrote, a short
formula, or the reason it is taken as given. The rules are here: which numerals a text holds, when a value
is the numeral as written, and what a text's declared sources come to. Reading the files is not here."""

from __future__ import annotations

import math
import re
from collections import Counter
from collections.abc import Mapping, Sequence
from decimal import Decimal
from typing import Annotated, Literal, NamedTuple, Self, assert_never

from pydantic import AfterValidator, Field, model_validator

from suite.domain.checks import At, Check, Missing, Name, Standing, shown, value_at, writer
from suite.domain.formulas import Unreadable, value_of
from suite.domain.shapes import Record

# Digits, with at most one point inside: 14, 3.9694. Not a piece of something longer such as 2.3.43.
_NUMERAL = re.compile(r"(?<![\d.])\d+(?:\.\d+)?(?!\d|\.\d)")
_LETTER = re.compile(r"[A-Za-z_]")


class Found(NamedTuple):
    """A numeral standing in a text."""

    numeral: str
    start: int


def is_decimal(numeral: str) -> bool:
    return "." in numeral


def numerals(text: str) -> list[Found]:
    """Every numeral of a text, in order. A decimal always counts, also against a letter (1.5q). A whole
    number counts only where it touches no letter, so the 7 inside an id such as cd7d is not one."""
    found = []
    for match in _NUMERAL.finditer(text):
        around = text[max(match.start() - 1, 0) : match.start()] + text[match.end() : match.end() + 1]
        if is_decimal(match.group()) or not _LETTER.search(around):
            found.append(Found(match.group(), match.start()))
    return found


def reads_as(value: object, numeral: str) -> bool:
    """Whether a value is the numeral as written: rounded to the places written, it gives the numeral.
    Either way of rounding a value that lies exactly between two numerals is accepted."""
    if isinstance(value, bool) or not isinstance(value, int | float):
        return False
    if isinstance(value, float) and not math.isfinite(value):
        return False
    exact = Decimal(value) if isinstance(value, int) else Decimal(repr(value))
    places = len(numeral.partition(".")[2])
    return abs(exact - Decimal(numeral)) <= Decimal(5).scaleb(-places - 1)


def _numeral(text: str) -> str:
    if not re.fullmatch(r"\d+(\.\d+)?", text):
        raise ValueError(f"'{text}' is not a numeral as a text writes one: digits, with at most one point")
    return text


def _formula(text: str) -> str:
    try:
        value_of(text)
    except Unreadable as unreadable:
        raise ValueError(f"the formula '{text}' cannot be read: {unreadable}") from None
    return text


class _Source(Record):
    """What every source says: the numeral, and where in the text it speaks for it."""

    number: Annotated[str, AfterValidator(_numeral)]  # as the text writes it
    # The words of the text the numeral stands in, when the numeral alone would not say which is meant.
    # Without it the source speaks for the numeral wherever no source with such words does.
    where: str | None = None
    times: int = Field(default=1, ge=1)  # how often the text holds it; an added one must be looked at

    @model_validator(mode="after")
    def _the_words_hold_the_numeral(self) -> Self:
        if self.where is not None and [one.numeral for one in numerals(self.where)].count(self.number) != 1:
            raise ValueError(f"the words '{self.where}' must hold the numeral {self.number} exactly once")
        return self

    @property
    def label(self) -> str:
        return self.number if self.where is None else f"{self.number} in '{self.where}'"


class FromOutput(_Source):
    """The number is a value in a file that a declared check wrote."""

    kind: Literal["output"]
    file: Name
    at: At


class FromFormula(_Source):
    """The number is what a short formula comes to (suite.domain.formulas)."""

    kind: Literal["formula"]
    formula: Annotated[str, AfterValidator(_formula)]


class Given(_Source):
    """The number is taken as given: a theorem's number, a value chosen for a comparison, a figure from a
    named paper. Nothing checks it, and a trace lists it with its reason."""

    kind: Literal["given"]
    why: str = Field(min_length=1)


# A new kind of source is a new shape here and its case in `_wrong`.
Source = Annotated[FromOutput | FromFormula | Given, Field(discriminator="kind")]


class Sources(Record):
    """findings/<name>.sources.json: the declared sources of the numbers of one text."""

    version: Literal[1]
    text: Name
    numbers: tuple[Source, ...]

    @model_validator(mode="after")
    def _each_is_declared_once(self) -> Self:
        twice = [label for label, times in Counter(one.label for one in self.numbers).items() if times > 1]
        if twice:
            raise ValueError(f"declared more than once: {', '.join(twice)}")
        return self


class Trace(Record):
    """What the declared sources of one text come to. Worked out each time, never stored."""

    sources: str  # the file of declared sources
    text: str  # the text it speaks for
    decimals: int = 0  # how many decimals stand in the text
    declared: dict[str, int] = {}  # how many numbers are declared, by kind of source
    rests_on: tuple[str, ...] = ()  # the checks that wrote the files the sources name
    given: tuple[str, ...] = ()  # each number taken as given, with its reason
    problems: tuple[str, ...] = ()

    @property
    def holds(self) -> bool:
        """Every decimal has a source, and every declared source gives the number as written."""
        return not self.problems


def _places(text: str, words: str) -> list[int]:
    found, at = [], text.find(words)
    while at != -1:
        found.append(at)
        at = text.find(words, at + 1)
    return found


def _spoken_for(text: str, numbers: Sequence[_Source]) -> list[list[int]]:
    """For each source, the places in the text of the numerals it speaks for. A source with words speaks
    for the numeral inside each place its words stand; one without speaks for the rest."""
    stands: dict[str, list[int]] = {}
    for found in numerals(text):
        stands.setdefault(found.numeral, []).append(found.start)
    speaks: list[list[int]] = [[] for _ in numbers]
    worded: set[int] = set()
    for index, source in enumerate(numbers):
        if source.where is None:
            continue
        inside = next(one.start for one in numerals(source.where) if one.numeral == source.number)
        held = [at + inside for at in _places(text, source.where)]
        speaks[index] = [place for place in held if place in stands.get(source.number, ())]
        worded.update(speaks[index])
    for index, source in enumerate(numbers):
        if source.where is None:
            speaks[index] = [place for place in stands.get(source.number, ()) if place not in worded]
    return speaks


def _unmatched(text: str, numbers: Sequence[_Source]) -> list[str]:
    """Where the text and the declared sources do not speak of the same numerals."""
    speaks = _spoken_for(text, numbers)
    found = []
    for source, places in zip(numbers, speaks, strict=True):
        if not places:
            found.append(f"{source.label}: it is not in the text")
        elif len(places) != source.times:
            found.append(
                f"{source.label}: the text holds it {len(places)} times, its source says {source.times}"
            )
    by_place: dict[int, list[str]] = {}
    for source, places in zip(numbers, speaks, strict=True):
        for place in places:
            by_place.setdefault(place, []).append(source.label)
    found += [
        f"{' and '.join(labels)} speak for the same place in the text"
        for _, labels in sorted(by_place.items())
        if len(labels) > 1
    ]
    bare = Counter(
        one.numeral for one in numerals(text) if is_decimal(one.numeral) and one.start not in by_place
    )
    found += [
        f"{numeral} has no declared source" + (f" ({times} times in the text)" if times > 1 else "")
        for numeral, times in bare.items()
    ]
    return found


def _not_as_written(what: str, value: object, source: _Source) -> str:
    return f"{what} {value!r:.80}, which is not {source.number} as written"


def _wrong_output(
    source: FromOutput,
    documents: Mapping[str, object],
    checks: Sequence[Check],
    standings: Mapping[str, Standing],
) -> list[str]:
    found = []
    wrote = writer(source.file, checks)
    stands = standings.get(wrote.id) if wrote else None
    if wrote is None:
        found.append(f"{source.label}: {source.file} is written by no declared check")
    elif stands is None or not stands.holds:
        word = stands.word if stands else "never run"
        found.append(f"{source.label}: it rests on the check '{wrote.id}', which stands as: {word}")
    if source.file not in documents:
        return [*found, f"{source.label}: {source.file} is not there, or is not a JSON file"]
    try:
        value = value_at(documents[source.file], source.at)
    except Missing as missing:
        return [*found, f"{source.label}: {source.file}: {missing}"]
    if not reads_as(value, source.number):
        where = f"{source.file}: {shown(source.at)} is"
        found.append(f"{source.label}: {_not_as_written(where, value, source)}")
    return found


def _wrong(
    source: Source,
    documents: Mapping[str, object],
    checks: Sequence[Check],
    standings: Mapping[str, Standing],
) -> list[str]:
    """Why a declared source does not give its number, or nothing when it does."""
    match source:
        case FromOutput():
            return _wrong_output(source, documents, checks, standings)
        case FromFormula():
            value = value_of(source.formula)
            if reads_as(value, source.number):
                return []
            return [f"{source.label}: {_not_as_written(source.formula + ' comes to', value, source)}"]
        case Given():
            return []
    assert_never(source)


def trace(
    name: str,
    sources: Sources,
    text: str | None,
    documents: Mapping[str, object],
    checks: Sequence[Check],
    standings: Mapping[str, Standing],
) -> Trace:
    """What the declared sources of a text come to. `text` is what the text's file holds (None when it is
    not there), `documents` what each JSON file the sources name holds, `standings` where each declared
    check stands now."""
    if text is None:
        problem = f"{sources.text} is not there, or is not text"
        return Trace(sources=name, text=sources.text, problems=(problem,))
    wrote = (writer(one.file, checks) for one in sources.numbers if isinstance(one, FromOutput))
    problems = _unmatched(text, sources.numbers)
    for source in sources.numbers:
        problems += _wrong(source, documents, checks, standings)
    return Trace(
        sources=name,
        text=sources.text,
        decimals=sum(is_decimal(one.numeral) for one in numerals(text)),
        declared=dict(sorted(Counter(one.kind for one in sources.numbers).items())),
        rests_on=tuple(sorted({one.id for one in wrote if one is not None})),
        given=tuple(f"{one.label}: {one.why}" for one in sources.numbers if isinstance(one, Given)),
        problems=tuple(problems),
    )
