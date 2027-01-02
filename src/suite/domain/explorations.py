"""A run of the exploration on one opening, as exploration/run-<n>.json holds it (version 1): its steps,
each with where it started, the techniques it chained, the domains its frame collision collided and the
ideas it made.

The search on an opening is a tree. A step starts from the opening or from an idea already found, chains
one or more of the exploration techniques of the owner's manual, and brings a domain in only through a
frame collision: one domain is set against the starting point itself, two against each other. Every idea
found is a new place to start, so the tree has no fixed size.

A link of a chain that the run's own log does not write is marked so (`written` is false): it is Claude's
reading of the step, shown as a reading and never as what the log says.

Everything here is a rule on values. The files are the store's."""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from itertools import combinations
from typing import Annotated, Literal, Self

from pydantic import Field, model_validator

from suite.domain.ideas import Ideas
from suite.domain.shapes import Record

# How the owner's manual numbers its exploration techniques: the level, then the place on it.
CODE = r"CEO-L[1-9]-[0-9]{2}"
# The technique of the manual that brings a domain in.
FRAME_COLLISION = "CEO-L3-01"
# The start of a step that began at the opening itself.
OPENING = ""
# A frame collision sets one domain against the starting point, or two against each other.
DOMAINS_MOST = 2

NO_TECHNIQUE = "A step needs at least one technique."
NO_COLLISION = "A domain comes in with a frame collision, and this step's chain has none."
TOO_MANY_DOMAINS = (
    "A frame collision sets one domain against the starting point, or two against each other: not more."
)
DOMAIN_TWICE = "A step names each domain once."


RUN_ON_DESK = "run:"  # how the owner's desk begins the name of a run


def on_the_desk(opening: str, run: int) -> str:
    """A run as the owner's desk names it: a note, a pause or a stop on it is kept under this name.
    `opening` is the opening's folder, with or without the folders above it."""
    return f"{RUN_ON_DESK}{opening.rsplit('/', 1)[-1]}/{run}"


class NotDone(Exception):
    """A change to a run that is refused; the message says why."""


@dataclass(frozen=True)
class Technique:
    """One exploration technique of the owner's manual."""

    code: str
    name: str
    # What the manual calls the level it stands on: the title of the part its heading is numbered under.
    # Empty when the manual heads no such part.
    level_name: str = ""

    @property
    def level(self) -> str:
        """The level of the manual it stands on: L1 to L7."""
        return self.code.split("-")[1]


_HEADING = re.compile(rf"(?m)^\W*(\d+\.\d+)\.\d+ ([^\n(]+?) \(({CODE})\)")
# A part of the manual: a heading numbered one place shorter than a technique's.
_PART = re.compile(r"(?m)^\W*(\d+\.\d+) ([^\n]+?)[ \t]*$")


def techniques_of(manual: str) -> tuple[Technique, ...]:
    """The exploration techniques a manual names, in the order of their codes. Each stands in the manual
    as a numbered heading that ends with its code, under the heading of its level."""
    parts = dict(_PART.findall(manual))
    found = {code: (name.strip(), parts.get(part, "")) for part, name, code in _HEADING.findall(manual)}
    return tuple(Technique(code, name, level_name) for code, (name, level_name) in sorted(found.items()))


def code_of(operator: str) -> str:
    """The code of a technique as an idea's record writes it: the code, then the name."""
    return operator.split(" ", 1)[0]


class Link(Record):
    """One technique in a step's chain."""

    technique: str = Field(pattern=f"^{CODE}$")
    # True: the run's own records name the technique for this step: its log, or the record of the idea
    # the step made. False: neither does. It is Claude's reading of the step, and is shown as one.
    written: bool = True


def not_whole(chain: Sequence[str], domains: Sequence[str]) -> str:
    """Why a chain of techniques with these domains is no step; empty when it is one."""
    if not chain:
        return NO_TECHNIQUE
    if domains and FRAME_COLLISION not in chain:
        return NO_COLLISION
    if len(set(domains)) != len(domains):
        return DOMAIN_TWICE
    if len(domains) > DOMAINS_MOST:
        return TOO_MANY_DOMAINS
    return ""


class Step(Record):
    """One step of a run."""

    n: int = Field(ge=1)
    start: str = OPENING  # the idea it started from, by its number; empty for the opening itself
    chain: tuple[Link, ...]
    domains: tuple[str, ...] = ()  # the owner's domains its frame collision collided, by name
    earlier: bool = False  # it borrowed from our own earlier work, which is no domain
    made: tuple[str, ...] = ()  # the ideas it made, by their numbers
    in_hand: bool = False  # begun, and not yet written into the log

    @model_validator(mode="after")
    def _whole(self) -> Self:
        wrong = not_whole([link.technique for link in self.chain], self.domains)
        if wrong:
            raise ValueError(f"step {self.n}: {wrong}")
        if self.in_hand and self.made:
            raise ValueError(f"step {self.n}: a step in hand has made nothing yet")
        if len(set(self.made)) != len(self.made) or self.start in self.made:
            raise ValueError(f"step {self.n}: it names an idea twice")
        return self

    def codes(self, written_only: bool = False) -> tuple[str, ...]:
        """Its techniques in order; with `written_only`, those the log writes."""
        return tuple(link.technique for link in self.chain if link.written or not written_only)

    @property
    def collides(self) -> bool:
        return FRAME_COLLISION in self.codes()


class Exploration(Record):
    """exploration/run-<n>.json."""

    version: Literal[1]
    run: int = Field(ge=1)
    on: date  # the day it began
    others: tuple[Annotated[str, Field(min_length=1)], ...] = ()  # other models that took part, by name
    going: bool = False  # steps are being carried out now
    log: str = ""  # the file of the opening's folder that tells its steps
    log_section: str = ""  # the heading of that file the steps stand under, numbered
    steps: tuple[Step, ...] = ()

    @model_validator(mode="after")
    def _holds_together(self) -> Self:
        wrong = _wrong(self)
        if wrong:
            raise ValueError("; ".join(wrong))
        return self


def _wrong(run: Exploration) -> list[str]:
    """What in the record of one run does not hold together."""
    found = []
    if [step.n for step in run.steps] != list(range(1, len(run.steps) + 1)):
        found.append("its steps are not numbered 1, 2, 3 and so on, in order")
    made = Counter(idea for step in run.steps for idea in step.made)
    found += [f"the idea '{idea}' is made by more than one step" for idea, times in made.items() if times > 1]
    first = {idea: step.n for step in reversed(run.steps) for idea in step.made}
    found += [
        f"step {step.n} starts from '{step.start}', which a later step makes"
        for step in run.steps
        if first.get(step.start, 0) >= step.n
    ]
    found += [
        f"step {step.n} is in hand, and it is not the last step of a run that is going"
        for step in run.steps
        if step.in_hand and not (run.going and step is run.steps[-1])
    ]
    if bool(run.log) != bool(run.log_section):
        found.append("a run names the file that tells its steps together with the heading they stand under")
    return found


# ---------- the search: the steps of every run, as one tree ----------


@dataclass(frozen=True)
class Placed:
    """A step with the run it belongs to."""

    run: int
    step: Step

    @property
    def key(self) -> tuple[int, int]:
        return (self.run, self.step.n)


def steps_of(runs: Sequence[Exploration]) -> tuple[Placed, ...]:
    """Every step of the search, in the order they were taken: run by run, step by step."""
    placed = (Placed(run.run, step) for run in runs for step in run.steps)
    return tuple(sorted(placed, key=lambda one: one.key))


def maker(steps: Sequence[Placed], idea_id: str) -> Placed | None:
    """The step that made an idea."""
    return next((one for one in steps if idea_id in one.step.made), None)


def started_at(steps: Sequence[Placed], start: str) -> tuple[Placed, ...]:
    """The steps that started from one place: the opening, or an idea."""
    return tuple(one for one in steps if one.step.start == start)


def starts(steps: Sequence[Placed]) -> tuple[str, ...]:
    """The ideas a step started from, each once, in the order they were first started from."""
    return tuple(dict.fromkeys(one.step.start for one in steps if one.step.start != OPENING))


def line_to(steps: Sequence[Placed], idea_id: str) -> tuple[str, ...]:
    """The ideas from the opening down to one idea, each started from the one before it."""
    line: list[str] = []
    at: str = idea_id
    while at != OPENING and at not in line:
        line.insert(0, at)
        made = maker(steps, at)
        at = made.step.start if made else OPENING
    return tuple(line)


def furthest_line(steps: Sequence[Placed]) -> tuple[str, ...]:
    """The longest line of ideas from the opening; the first one found when several are as long."""
    lines = [line_to(steps, idea) for one in steps for idea in one.step.made]
    return max(lines, key=len, default=())


def collisions(domains: Sequence[str]) -> tuple[tuple[str, ...], ...]:
    """Every frame collision a set of domains allows from one start: each alone, against the start itself,
    then each pair."""
    return (*((name,) for name in domains), *combinations(domains, DOMAINS_MOST))


def collided(steps: Sequence[Placed], start: str, domains: Sequence[str]) -> tuple[Placed, ...]:
    """The steps from one start that collided exactly these domains."""
    return tuple(one for one in started_at(steps, start) if set(one.step.domains) == set(domains))


def with_technique(steps: Sequence[Placed], code: str) -> tuple[Placed, ...]:
    return tuple(one for one in steps if code in one.step.codes())


def same_step(
    steps: Sequence[Placed], start: str, chain: Sequence[str], domains: Sequence[str]
) -> tuple[Placed, ...]:
    """The steps already taken that are this step: the same start, techniques and domains, in any order."""
    return tuple(
        one
        for one in started_at(steps, start)
        if set(one.step.codes()) == set(chain) and set(one.step.domains) == set(domains)
    )


# ---------- a run against the ideas it made ----------


def problems(runs: Sequence[Exploration], ideas: Ideas | None) -> list[str]:
    """Where the runs of a search and the record of ideas say different things. A run the folder holds no
    record of is not judged: its ideas stand as the record of ideas has them."""
    found = [
        f"run {n} has more than one record" for n, times in Counter(r.run for r in runs).items() if times > 1
    ]
    steps = steps_of(runs)
    by_id = {} if ideas is None else {one.id: one for one in ideas.ideas}
    domains = set() if ideas is None else {one.name for one in ideas.domains}
    held = {run.run for run in runs}
    for one in steps:
        where = f"run {one.run}, step {one.step.n}"
        found += [
            f"{where}: it collides '{name}', which is not one of the record's domains"
            for name in one.step.domains
            if name not in domains
        ]
        start = maker(steps, one.step.start)
        if one.step.start != OPENING and (start is None or start.key >= one.key):
            found.append(f"{where}: it starts from '{one.step.start}', which no earlier step made")
        for idea_id in one.step.made:
            idea = by_id.get(idea_id)
            if idea is None:
                found.append(f"{where}: it made '{idea_id}', which the record of ideas does not hold")
                continue
            if (idea.made_by.run, idea.made_by.step) != one.key:
                found.append(
                    f"{where}: it made {idea_id}, which the record of ideas gives to run "
                    f"{idea.made_by.run}, step {idea.made_by.step}"
                )
            if tuple(code_of(name) for name in idea.operators) != one.step.codes(written_only=True):
                found.append(
                    f"{where}: its written techniques are not those the record of ideas gives {idea_id}"
                )
            borrowed = {frame.domain for frame in idea.frames}
            if borrowed - {""} != set(one.step.domains) or ("" in borrowed) != one.step.earlier:
                found.append(f"{where}: its domains are not those {idea_id} borrowed its pictures from")
    found += [
        f"idea {idea.id}: run {idea.made_by.run} has a record, and no step of it made this idea"
        for idea in by_id.values()
        if idea.made_by.run in held and maker(steps, idea.id) is None
    ]
    return found


def log_steps(markdown: str, section: str) -> dict[int, str]:
    """What a run's log tells of each step: the numbered items under one heading, each as one line."""
    under = re.search(rf"(?ms)^#+ {re.escape(section)}[ \t]*\n(.*?)(?=^#+ |\Z)", markdown)
    if under is None:
        return {}
    parts = re.split(r"(?m)^(\d+)\. ", under.group(1))[1:]
    told = zip(parts[0::2], parts[1::2], strict=True)
    return {int(number): " ".join(words.split()).replace("**", "") for number, words in told}


# ---------- changes: each gives the record as it would stand, and changes nothing ----------


def _last(run: Exploration) -> Step | None:
    return run.steps[-1] if run.steps else None


def in_hand(run: Exploration) -> Step | None:
    """The step that is begun and not yet written."""
    last = _last(run)
    return last if last is not None and last.in_hand else None


def _again(run: Exploration, **changed: object) -> Exploration:
    return Exploration.model_validate(run.model_dump() | changed)


def begun(
    run: Exploration, start: str, chain: Sequence[str], domains: Sequence[str] = (), earlier: bool = False
) -> Exploration:
    """The run with one more step, in hand, and going."""
    if in_hand(run) is not None:
        raise NotDone(
            f"step {len(run.steps)} of run {run.run} is in hand; it is written before another begins"
        )
    wrong = not_whole(chain, domains)
    if wrong:
        raise NotDone(wrong)
    step = {
        "n": len(run.steps) + 1,
        "start": start,
        "chain": [{"technique": code} for code in chain],
        "domains": list(domains),
        "earlier": earlier,
        "in_hand": True,
    }
    return _again(run, going=True, steps=[*(one.model_dump() for one in run.steps), step])


def written_up(run: Exploration, made: Sequence[str]) -> Exploration:
    """The run with its step in hand written: the ideas it made, or none."""
    step = in_hand(run)
    if step is None:
        raise NotDone(f"no step of run {run.run} is in hand")
    done = step.model_dump() | {"made": list(made), "in_hand": False}
    return _again(run, steps=[*(one.model_dump() for one in run.steps[:-1]), done])


def rested(run: Exploration) -> Exploration:
    """The run no longer going. A step in hand is written first."""
    if in_hand(run) is not None:
        raise NotDone(
            f"step {len(run.steps)} of run {run.run} is in hand; it is written before the run rests"
        )
    return _again(run, going=False)
