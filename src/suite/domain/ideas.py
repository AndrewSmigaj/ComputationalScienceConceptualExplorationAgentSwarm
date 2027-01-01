"""The ideas a search made on one opening, as ideas.json holds them (version 1): each with the step that
made it and where it stands.

A search is meant to make hundreds of ideas and keep a handful. An idea stands in one of three places: a
candidate, worked on in the order of its rank; kept below the line, ranked and not worked on now; or set
aside under one of the record's reasons, with one line that says why. Nothing is deleted: an idea set aside
can be brought back, and a step can still start from it. The reasons are the record's own list, so they
change without the program changing.

Everything here is a rule on values. The file is the store's."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from datetime import date
from enum import StrEnum
from typing import Literal, Self

from pydantic import Field, model_validator

from suite.domain.shapes import Record

DEAD_END = "dead end"
# How far an idea's support got, as it is typed by hand: the words for how far a statement is trusted, and
# the word for an idea that was closed.
STATUS_WORDS = ("checked", "partly checked", "by hand", "cited", "idea only", DEAD_END)
NOT_WORKED_ON = "idea only"


class NotDone(Exception):
    """A change to the ideas that is refused; the message says why."""


class Cost(StrEnum):
    """What an idea's next check costs, in a word."""

    NONE = "none"
    SMALL = "small"
    MEDIUM = "medium"
    LARGE = "large"


class Where(StrEnum):
    CANDIDATE = "candidate"  # above the line: worked on, in the order of its rank
    BELOW = "below the line"  # kept and ranked, not worked on now
    ASIDE = "set aside"  # behind its reason


class Stage(StrEnum):
    """How far the work on an idea has got: the furthest any of its statements has reached."""

    NOT_WORKED_ON = "not worked on"
    NO_STATEMENT = "no statement yet"
    STATED = "written as a statement"
    CHECK_PASSES = "a check passes"
    LOOKED_AT = "looked at"
    IN_A_TEXT = "in a text"
    ON_THE_HUB = "on the hub"
    DEAD_END = DEAD_END  # closed: it has no place in the order of the others


# The stages in the order the work goes through them.
STAGES = tuple(stage for stage in Stage if stage is not Stage.DEAD_END)


class Frame(Record):
    """A picture a step borrowed, and where it came from."""

    domain: str = ""  # one of the record's domains, by name; empty when it came from our own earlier work
    picture: str = Field(min_length=1)


class MadeBy(Record):
    """The step of the search that made an idea."""

    run: int = Field(ge=1)
    step: int = Field(ge=1)


class Stands(Record):
    """Where an idea stands, and one line that says why."""

    where: Where
    rank: int | None = Field(default=None, ge=1)  # its place among the ideas kept; none when set aside
    reason: str = ""  # which of the record's reasons it was set aside under
    why: str = Field(min_length=1)

    @model_validator(mode="after")
    def _whole(self) -> Self:
        aside = self.where is Where.ASIDE
        if aside != (self.rank is None) or aside != bool(self.reason):
            raise ValueError(
                "an idea set aside has a reason and no rank; an idea kept has a rank and no reason"
            )
        return self


class Idea(Record):
    id: str = Field(min_length=1)
    title: str = Field(min_length=1)
    made_by: MadeBy
    operators: tuple[str, ...]  # the exploration techniques of the step, as the run wrote them
    frames: tuple[Frame, ...]
    statement: str
    result: str
    status: str  # typed by hand: one of STATUS_WORDS
    trust: tuple[str, ...]
    known: str
    evidence: tuple[str, ...]
    next_check: str
    next_cost: Cost
    stands: Stands


class Domain(Record):
    """A field the owner lends to the search. The ideas name it by `name`."""

    name: str = Field(min_length=1)
    short: str = Field(min_length=1)  # a few letters, for a tag
    given_as: str = Field(min_length=1)  # as the owner gave it


class RunMade(Record):
    n: int = Field(ge=1)
    on: date


class Ideas(Record):
    """ideas.json."""

    version: Literal[1]
    opening: str
    hub: str
    title: str
    runs: tuple[RunMade, ...]  # the runs of the search that made these ideas
    domains: tuple[Domain, ...]  # the owner's; a step borrows a picture from one
    reasons: tuple[str, ...] = ()  # what an idea can be set aside under, in the order they are listed
    ideas: tuple[Idea, ...]

    @model_validator(mode="after")
    def _holds_together(self) -> Self:
        wrong = _wrong(self)
        if wrong:
            raise ValueError("; ".join(wrong))
        return self


def _twice(names: list[str]) -> list[str]:
    return sorted(name for name, times in Counter(names).items() if times > 1)


def _wrong(ideas: Ideas) -> list[str]:
    """What in the record does not hold together."""
    found = [f"the idea '{name}' is there more than once" for name in _twice([one.id for one in ideas.ideas])]
    found += [f"run {n} is there more than once" for n in _twice([str(run.n) for run in ideas.runs])]
    found += [f"the reason '{name}' is there more than once" for name in _twice(list(ideas.reasons))]
    found += [
        f"the domain '{name}' is there more than once" for name in _twice([d.name for d in ideas.domains])
    ]
    runs, domains = {run.n for run in ideas.runs}, {domain.name for domain in ideas.domains}
    for idea in ideas.ideas:
        if idea.status not in STATUS_WORDS:
            found.append(f"idea {idea.id}: its status '{idea.status}' is not one of the status words")
        if idea.made_by.run not in runs:
            found.append(
                f"idea {idea.id}: it was made by run {idea.made_by.run}, which the record does not list"
            )
        found += [
            f"idea {idea.id}: it borrows from '{frame.domain}', which is not one of the record's domains"
            for frame in idea.frames
            if frame.domain and frame.domain not in domains
        ]
        if idea.stands.reason and idea.stands.reason not in ideas.reasons:
            found.append(f"idea {idea.id}: '{idea.stands.reason}' is not one of the record's reasons")
    ranked = sorted((one for one in ideas.ideas if one.stands.rank is not None), key=_rank)
    if [_rank(one) for one in ranked] != list(range(1, len(ranked) + 1)):
        found.append("the ideas kept are not ranked 1, 2, 3 and so on, each rank once")
    places = [one.stands.where for one in ranked]
    if Where.BELOW in places and Where.CANDIDATE in places[places.index(Where.BELOW) :]:
        found.append("a candidate is ranked after an idea below the line")
    return found


def _rank(idea: Idea) -> int:
    return idea.stands.rank or 0


# ---------- the ideas, by where they stand ----------


def kept(ideas: Ideas) -> tuple[Idea, ...]:
    """The ideas that were not set aside, in the order of their ranks: the candidates, then those below
    the line."""
    return tuple(sorted((one for one in ideas.ideas if one.stands.where is not Where.ASIDE), key=_rank))


def candidates(ideas: Ideas) -> tuple[Idea, ...]:
    return tuple(one for one in kept(ideas) if one.stands.where is Where.CANDIDATE)


def below(ideas: Ideas) -> tuple[Idea, ...]:
    return tuple(one for one in kept(ideas) if one.stands.where is Where.BELOW)


def aside(ideas: Ideas) -> tuple[Idea, ...]:
    return tuple(one for one in ideas.ideas if one.stands.where is Where.ASIDE)


def by_reason(ideas: Ideas) -> tuple[tuple[str, tuple[Idea, ...]], ...]:
    """The ideas set aside, under the reason of each: the reasons in the record's order, those without an
    idea left out."""
    put = aside(ideas)
    groups = ((reason, tuple(one for one in put if one.stands.reason == reason)) for reason in ideas.reasons)
    return tuple((reason, under) for reason, under in groups if under)


def steps(ideas: Ideas) -> int:
    """How many steps of the search made these ideas."""
    return len({(one.made_by.run, one.made_by.step) for one in ideas.ideas})


# ---------- how far the work on an idea has got ----------


@dataclass(frozen=True)
class Reached:
    """What the statements an idea was worked into have reached, taken together."""

    statements: int = 0
    passes: bool = False  # a check that can be run again covers one of them, at least in part
    looked: bool = False  # another model was shown one of them
    in_text: bool = False  # the text on its way out rests on one of them
    posted: bool = False  # a posted text rests on one of them


def stage(idea: Idea, reached: Reached) -> Stage:
    if idea.status == DEAD_END:
        return Stage.DEAD_END
    if not reached.statements:
        return Stage.NOT_WORKED_ON if idea.status == NOT_WORKED_ON else Stage.NO_STATEMENT
    steps_up = (
        (reached.posted, Stage.ON_THE_HUB),
        (reached.in_text, Stage.IN_A_TEXT),
        (reached.looked, Stage.LOOKED_AT),
        (reached.passes, Stage.CHECK_PASSES),
    )
    return next((reached_stage for so, reached_stage in steps_up if so), Stage.STATED)


# ---------- changes: each gives the record as it would stand, and changes nothing ----------


def _one(ideas: Ideas, idea_id: str) -> Idea:
    found = next((one for one in ideas.ideas if one.id == idea_id), None)
    if found is None:
        raise NotDone(f"there is no idea '{idea_id}'")
    return found


def _ordered(ideas: Ideas, order: list[Idea], changed: dict[str, Stands] | None = None) -> Ideas:
    """The record with its kept ideas ranked in `order`, and with the ideas named in `changed` standing as
    given there. The ideas stay in the order of the file."""
    stands = dict(changed or {})
    for rank, idea in enumerate(order, start=1):
        had = stands.get(idea.id, idea.stands)
        stands[idea.id] = had.model_copy(update={"rank": rank})
    new = tuple(one.model_copy(update={"stands": stands.get(one.id, one.stands)}) for one in ideas.ideas)
    return Ideas.model_validate(ideas.model_dump() | {"ideas": [one.model_dump() for one in new]})


def moved(ideas: Ideas, idea_id: str, *, above: str = "", beneath: str = "") -> Ideas:
    """The record with one kept idea moved to stand just above another, or just beneath it. Both stand on
    the same side of the line before and after."""
    idea, other = _one(ideas, idea_id), _one(ideas, above or beneath)
    if bool(above) == bool(beneath) or idea.id == other.id:
        raise NotDone("a move names one idea and one other idea, to stand above or beneath")
    if Where.ASIDE in (idea.stands.where, other.stands.where) or idea.stands.where is not other.stands.where:
        raise NotDone(
            f"{idea.id} and {other.id} do not stand on the same side of the line, so one cannot be moved "
            "next to the other"
        )
    order = [one for one in kept(ideas) if one.id != idea.id]
    at = next(n for n, one in enumerate(order) if one.id == other.id)
    order.insert(at if above else at + 1, idea)
    return _ordered(ideas, order)


def to_candidates(ideas: Ideas, idea_id: str, why: str = "") -> Ideas:
    """The record with an idea from below the line, or one set aside, made a candidate: the last of the
    candidates. `why` is its new line; without one it keeps the line it has."""
    idea = _one(ideas, idea_id)
    if idea.stands.where is Where.CANDIDATE:
        raise NotDone(f"{idea.id} is a candidate already")
    order = [one for one in kept(ideas) if one.id != idea.id]
    order.insert(len(candidates(ideas)), idea)
    stands = Stands(where=Where.CANDIDATE, rank=1, why=why.strip() or idea.stands.why)
    return _ordered(ideas, order, {idea.id: stands})


def below_the_line(ideas: Ideas, idea_id: str, why: str = "") -> Ideas:
    """The record with a candidate put below the line: the first of those kept there."""
    idea = _one(ideas, idea_id)
    if idea.stands.where is not Where.CANDIDATE:
        raise NotDone(f"{idea.id} is not a candidate, so it cannot be put below the line")
    order = [one for one in kept(ideas) if one.id != idea.id]
    order.insert(len(candidates(ideas)) - 1, idea)
    stands = Stands(where=Where.BELOW, rank=1, why=why.strip() or idea.stands.why)
    return _ordered(ideas, order, {idea.id: stands})


def set_aside(ideas: Ideas, idea_id: str, reason: str, why: str) -> Ideas:
    """The record with an idea set aside under one of its reasons, with the line that says why."""
    idea = _one(ideas, idea_id)
    if idea.stands.where is Where.ASIDE:
        raise NotDone(f"{idea.id} is set aside already")
    if reason not in ideas.reasons:
        listed = "; ".join(ideas.reasons) or "none"
        raise NotDone(f"'{reason}' is not one of the record's reasons (they are: {listed})")
    if not why.strip():
        raise NotDone("an idea is set aside with one line that says why")
    order = [one for one in kept(ideas) if one.id != idea.id]
    return _ordered(ideas, order, {idea.id: Stands(where=Where.ASIDE, reason=reason, why=why.strip())})


def with_reason(ideas: Ideas, reason: str) -> Ideas:
    """The record with one more reason an idea can be set aside under, listed last."""
    if reason in ideas.reasons or not reason.strip():
        return ideas
    return ideas.model_copy(update={"reasons": (*ideas.reasons, reason.strip())})
