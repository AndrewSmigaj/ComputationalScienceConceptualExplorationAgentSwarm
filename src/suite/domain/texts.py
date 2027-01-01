"""A text on its way out to the hub: its lines, how each sentence is known, the looks at it, and the owner's
yes for the exact text.

The text itself is a file of the opening, word for word as it would go. This record is what is known about
that text: where each line begins, which statement each sentence states and which of the six words it
carries, who looked at the text and what became of each point, and the yes that was given for it. A yes, a
look and a line of Claude's plain words each name the exact text they were of, so that none of them
outlives a change of a single letter. Whether the text may go is never written here; it is worked out each
time (suite.domain.ready).
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from enum import StrEnum
from typing import Literal, Self

from pydantic import AwareDatetime, Field, model_validator

from suite.domain.checks import fingerprint
from suite.domain.desk import Named
from suite.domain.shapes import Record

# A text's name is also the name of its folder: hand-in/<name>/.
NAME = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
# The two kinds of look that read a text, by the names of their recipes (suite.critics).
READER, ASKER = "reader", "asker"
# The two presses that stop a text, as the desk names them.
TAKE_BACK, HOLD = "take-back", "hold"


class Word(StrEnum):
    """How a sentence is known. Every sentence that asserts something carries at least one of these."""

    PROVED = "proved"  # a Lean file compiles
    COMPUTED = "computed"  # a script's output
    ARGUED = "argued"  # a proof by hand in numbered steps, no machine
    OBSERVED = "observed"  # a pattern from cases
    CITED = "cited"  # an opened source, the passage kept
    NOT_CHECKED = "not checked"


class Known(Record):
    word: Word
    reach: str = ""  # how far the word reaches, where that is less than the sentence: "for one gate"


class Sentence(Record):
    """One sentence of the text, by the number its trace gives it."""

    n: int = Field(ge=0)
    short: str = Field(min_length=1)  # the sentence in a few words, for a table
    known: tuple[Known, ...] = ()  # empty when it asserts nothing: a definition, a pointer, a limit
    claims: tuple[str, ...] = ()  # the statements it states or leans on
    rests: str = Field(min_length=1)  # what it rests on, in words
    holds: str = ""  # what holds it: the checks, the steps of a proof, the passages

    @property
    def asserts(self) -> bool:
        return bool(self.known)


class Line(Record):
    """One line of the page that shows the text. Where a line begins is Claude's reading; the words
    themselves are cut from the text."""

    begins: str = Field(min_length=1)  # its first words, exactly as the text has them
    sentences: tuple[int, ...] = Field(min_length=1)  # the sentences that stand on it, by their numbers


class Since(Record):
    """What was changed in a text after a look at it. It speaks for one wording of the text: the one the
    change led to."""

    to: str = Field(min_length=1)  # what stands for that wording
    what: str = Field(min_length=1)


class Look(Record):
    """One look at the text by another model, which saw the text and nothing of how it was made."""

    recipe: str = Field(min_length=1)
    run: str = Field(min_length=1)  # the question it came from, by its id in runs/
    saw: str = Field(min_length=1)  # what stands for the text as the look was shown it
    since: Since | None = None


class Point(Record):
    """Something a look raised, and what became of it. A point is open until it is tested."""

    n: int
    point: str = Field(min_length=1)
    looks: tuple[str, ...] = Field(min_length=1)  # the kinds of look that raised it
    tested: str = ""  # how it was tested
    stood: bool = True  # whether it was right when tested
    verdict: str = ""  # what the test came to, where the point did not simply stand
    changed: str = ""  # what changed in the text, or why nothing did

    @property
    def open(self) -> bool:
        return not self.tested

    @model_validator(mode="after")
    def _says_what_became_of_it(self) -> Self:
        if bool(self.tested) != bool(self.changed):
            raise ValueError(
                f"point {self.n}: a tested point says what changed, and an open one says neither"
            )
        if self.stood == bool(self.verdict):
            raise ValueError(f"point {self.n}: a point that did not simply stand says what the test came to")
        return self


class Yes(Record):
    """The owner's yes to posting one exact text."""

    at: AwareDatetime
    of: str = Field(min_length=1)  # what stands for the text it was given for
    where: str = Field(min_length=1)  # where it was given: in the conversation, or on which page
    note: str = ""  # what the yes was said to cover, where that needs saying, in plain words


class Reading(Record):
    """Claude's plain words about something. Nobody has checked them, and they speak for one wording."""

    of: str = Field(min_length=1)  # what stands for the words they are a reading of
    lead: str = Field(min_length=1)
    parts: tuple[str, ...] = ()


class Answers(Record):
    """The question on the hub that the text answers."""

    hub: str = Field(min_length=1)
    question: str = Field(min_length=1)  # the hub's own name for it
    file: str = Field(min_length=1)  # the question as it was put, kept in the opening's folder
    asks: Reading | None = None  # what it asks, in Claude's plain words


class Asked(StrEnum):
    """How the question was found when it was read again."""

    AS_IT_WAS = "open, and as it was"
    CHANGED = "changed"
    CLOSED = "closed"
    ANSWERED = "answered by another"


class Reread(Record):
    """The question read again on the hub, just before posting."""

    at: AwareDatetime
    found: Asked


class Posted(Record):
    at: AwareDatetime
    id: str = Field(min_length=1)  # the hub's name for the post


def _inside(file: str) -> bool:
    return "\\" not in file and all(part not in ("", ".", "..") for part in file.split("/"))


class Text(Record):
    """hand-in/<name>/text.json."""

    version: Literal[1]
    name: str
    title: str = Field(min_length=1)
    short: str = ""  # the same in a few words, for a list of texts; the title where there is none
    file: str  # the text itself, as a path from the opening's folder
    limit: int = Field(default=0, ge=0)  # the most characters the hub takes; 0 where it sets no limit
    answers: Answers | None = None
    says: Reading | None = None  # what the text says, in Claude's plain words
    lines: tuple[Line, ...] = ()
    sentences: tuple[Sentence, ...] = ()
    looks: tuple[Look, ...] = ()  # in the order they were made
    points: tuple[Point, ...] = ()
    yes: Yes | None = None
    reread: Reread | None = None
    posted: Posted | None = None
    set_aside: str = ""  # why it will not go, in a few words; empty while it is on its way

    @property
    def brief(self) -> str:
        return self.short or self.title

    @property
    def in_hand(self) -> bool:
        """It is on its way out: neither set aside nor posted."""
        return not self.set_aside and self.posted is None

    def claims(self) -> tuple[str, ...]:
        """Every statement a sentence of it names, each once, in the order of the text."""
        return tuple(dict.fromkeys(name for sentence in self.sentences for name in sentence.claims))

    def last_look(self, recipe: str) -> Look | None:
        return next((look for look in reversed(self.looks) if look.recipe == recipe), None)

    @model_validator(mode="after")
    def _holds_together(self) -> Self:
        wrong = []
        if not NAME.fullmatch(self.name):
            wrong.append("a text's name is small letters and digits, joined by hyphens")
        if not _inside(self.file) or (self.answers is not None and not _inside(self.answers.file)):
            wrong.append("a text and its question are named by paths inside the opening's folder")
        numbers = [sentence.n for sentence in self.sentences]
        wrong += [
            f"sentence {n} is there more than once" for n, times in Counter(numbers).items() if times > 1
        ]
        on_lines = {n for line in self.lines for n in line.sentences}
        wrong += [f"a line names sentence {n}, which is not there" for n in sorted(on_lines - set(numbers))]
        if self.lines:
            wrong += [f"sentence {n} stands on no line" for n in sorted(set(numbers) - on_lines)]
        if [point.n for point in self.points] != list(range(1, len(self.points) + 1)):
            wrong.append("the points are numbered 1, 2, 3, ... in order")
        if self.yes is None and self.posted is not None:
            wrong.append("a text that was posted had the owner's yes")
        if wrong:
            raise ValueError("; ".join(wrong))
        return self


class Miscut(Exception):
    """The lines of a text's record do not cut the text as it stands. The message says where."""


@dataclass(frozen=True)
class Cut:
    """One line of the text, cut from the text itself."""

    n: int  # its number in the order the text is read, from 1
    sentences: tuple[int, ...]
    words: str  # its exact words, with the white space that follows them

    @property
    def ends_part(self) -> bool:
        """An empty line follows it in the text."""
        return self.words.endswith("\n\n")


def exact(held: str) -> str:
    """The text as it would go: what its file holds, without the white space round it."""
    return held.strip()


def mark_of(words: str) -> str:
    """What stands for an exact wording: it changes whenever a single letter does."""
    return fingerprint(words.encode("utf-8"))


def cut(text: Text, words: str) -> tuple[Cut, ...]:
    """The exact text cut into the lines its record names. The pieces are taken from the text, so put
    together again they are the text. A line whose first words are not found after the line before it, or
    a first line that does not begin the text, refuses the cut."""
    if not text.lines:
        return ()
    starts: list[int] = []
    for number, line in enumerate(text.lines, start=1):
        found = words.find(line.begins, starts[-1] + 1 if starts else 0)
        if found < 0:
            raise Miscut(f"line {number}: its first words are not in the text after line {number - 1}")
        starts.append(found)
    if starts[0] != 0:
        raise Miscut("the first line does not begin where the text begins")
    ends = [*starts[1:], len(words)]
    return tuple(
        Cut(n=number, sentences=line.sentences, words=words[start:end])
        for number, (line, start, end) in enumerate(zip(text.lines, starts, ends, strict=True), start=1)
    )


def in_hand(texts: tuple[Text, ...]) -> Text | None:
    """The text of an opening that is on its way out: the last of those neither set aside nor posted."""
    return next((text for text in reversed(texts) if text.in_hand), None)


# How a text is named on the owner's desk: this, its claim set and its own name.
TEXT_ON_DESK = "text:"


def on_the_desk(claim_set_id: str, text: Text) -> Named:
    """The text as the owner's desk names it: a stop on it is kept under this name."""
    return Named(id=f"{TEXT_ON_DESK}{claim_set_id}/{text.name}", words=text.title)
