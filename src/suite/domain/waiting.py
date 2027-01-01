"""What waits for the owner's word, as Claude wrote it down (desk/questions.json): questions with their
choices and Claude's pick, what Claude decided itself, and what comes up later.

The wording is Claude's, and nobody has checked it. It is no record of what the owner said: that is the
decision log. Each entry names the entry of the log's waiting list it comes from, so that the page and the
log cannot drift apart unseen.

What the owner chooses on the page goes to their desk (suite.domain.desk), outside the project's folder.
Nothing of theirs is written here."""

from __future__ import annotations

from typing import Annotated, Literal, Self

from pydantic import Field, model_validator

from suite.domain.desk import Guarded, Named, Press
from suite.domain.desk import Kind as PressKind
from suite.domain.shapes import Record

SLUG = r"^[a-z0-9]+(-[a-z0-9]+)*$"
DECISION = r"^D[1-9][0-9]*$"
# How a question and a thing Claude decided are named on the owner's desk.
QUESTION, DECIDED = "question:", "decided:"


class Option(Record):
    """One choice of a question."""

    id: str = Field(pattern=SLUG)
    label: str = Field(min_length=1)
    # What taking it leads to, in a line.
    effect: str = Field(min_length=1)
    # What taking it costs, in a few words, where the question counts a cost.
    cost: str = ""
    # Set when taking it is a yes to a post, to an agent or to a question to another model.
    guards: Guarded | None = None


class Ask(Record):
    """One question for the owner, with what Claude would pick and why."""

    id: str = Field(pattern=SLUG)
    topic: str = Field(min_length=1)
    # Asked for now: something waits on the answer. The others can be answered whenever the owner likes.
    now: bool = False
    # How the entry of the waiting list it comes from begins.
    source: str = Field(min_length=1)
    question: str = Field(min_length=1)
    about: str = Field(min_length=1)
    options: tuple[Option, ...] = Field(min_length=2)
    # The option Claude would take, by its id, and why.
    pick: str
    why: str = Field(min_length=1)
    # The decisions behind it, by their numbers.
    more: tuple[Annotated[str, Field(pattern=DECISION)], ...] = ()

    @model_validator(mode="after")
    def _whole(self) -> Self:
        ids = [option.id for option in self.options]
        if len(set(ids)) != len(ids):
            raise ValueError(f"{self.id}: two of its choices share an id")
        if self.pick not in ids:
            raise ValueError(f"{self.id}: Claude's pick '{self.pick}' is none of its choices")
        return self

    def option(self, option_id: str) -> Option | None:
        return next((option for option in self.options if option.id == option_id), None)

    @property
    def picked(self) -> Option:
        return next(option for option in self.options if option.id == self.pick)


class Decided(Record):
    """Something Claude decided itself, because it is not the owner's to have to judge. They can disagree."""

    id: str = Field(pattern=SLUG)
    source: str = Field(min_length=1)
    what: str = Field(min_length=1)
    why: str = Field(min_length=1)


class Later(Record):
    """Something the owner will be asked when its time comes; nothing to do now."""

    id: str = Field(pattern=SLUG)
    source: str = Field(min_length=1)
    what: str = Field(min_length=1)
    # When it comes up, in a few words.
    when: str = Field(min_length=1)
    # What is said about it so far.
    so_far: str = ""


class Waiting(Record):
    """Everything that waits for the owner's word, in Claude's wording (desk/questions.json)."""

    version: Literal[1]
    asks: tuple[Ask, ...] = ()
    decided: tuple[Decided, ...] = ()
    later: tuple[Later, ...] = ()

    @model_validator(mode="after")
    def _named_once(self) -> Self:
        ids = [entry.id for entry in self._entries]
        if len(set(ids)) != len(ids):
            raise ValueError("two entries share an id")
        return self

    def ask(self, ask_id: str) -> Ask | None:
        return next((ask for ask in self.asks if ask.id == ask_id), None)

    @property
    def sources(self) -> tuple[str, ...]:
        """How each entry of the waiting list that something here comes from begins."""
        return tuple(entry.source for entry in self._entries)

    @property
    def _entries(self) -> tuple[Ask | Decided | Later, ...]:
        return (*self.asks, *self.decided, *self.later)


NOTHING = Waiting(version=1)


def on_the_desk(ask: Ask) -> Named:
    """A question as the owner's desk names it."""
    return Named(id=f"{QUESTION}{ask.id}", words=ask.question)


def answer(ask: Ask, option: Option, note: str = "", items: tuple[str, ...] = ()) -> Press:
    """What the owner's desk is handed when they take a choice of a question. Where the choice is a yes to
    one of the three, the press says so, and the desk makes it wait for the owner's own message to Claude.
    `items` is what the owner put into a choice of their own, one line each."""
    return Press(
        kind=PressKind.ANSWER,
        about=on_the_desk(ask),
        what=Named(id=option.id, words=option.label),
        items=items,
        note=note.strip(),
        guards=option.guards,
    )
