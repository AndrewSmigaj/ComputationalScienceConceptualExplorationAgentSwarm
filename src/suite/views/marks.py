"""The marks that carry a rule: how far a statement is trusted, and how far the work on an idea has got.

Each is worked out here and drawn in one place by the web face, so a page cannot draw one its own way. The
marks that are only a shape round some words (a chip, a dashed outline) need no record.
"""

from __future__ import annotations

from dataclasses import dataclass

from suite.domain.trust import InAWord

# The name each trust word's colour has in the style sheet. A trust colour is used for nothing else.
_COLOUR = {
    InAWord.CHECKED: "checked",
    InAWord.PARTLY: "partly",
    InAWord.BY_HAND: "hand",
    InAWord.CITED: "cited",
    InAWord.IDEA: "idea",
}
# Strongest first: the order every page lists them in.
TRUST_WORDS = (InAWord.CHECKED, InAWord.PARTLY, InAWord.BY_HAND, InAWord.CITED, InAWord.IDEA)

# How far the work on an idea has got, in order. Neither of the first two fills a box; each one after
# fills one more of five.
STAGES = (
    "not worked on",
    "no statement yet",
    "written as a statement",
    "a check passes",
    "looked at",
    "in a text",
    "on the hub",
)
DEAD_END = "dead end"
BOXES = 5


@dataclass(frozen=True)
class Trust:
    """How far a statement is trusted: a dot of the word's colour and the word, always both."""

    word: str
    colour: str


@dataclass(frozen=True)
class Stage:
    """How far the work on an idea has got: five boxes, filled up to the stage reached, and the word. An
    idea that was closed has no boxes."""

    word: str
    filled: int = 0
    dead: bool = False

    @property
    def boxes(self) -> tuple[bool, ...]:
        return tuple(box < self.filled for box in range(BOXES))


def trust(word: InAWord) -> Trust:
    return Trust(word=word.value, colour=_COLOUR[word])


def stage(word: str) -> Stage:
    """The mark of a stage by its word. A word that names no stage is a mistake of the caller's."""
    if word == DEAD_END:
        return Stage(word=word, dead=True)
    return Stage(word=word, filled=max(STAGES.index(word) - 1, 0))
