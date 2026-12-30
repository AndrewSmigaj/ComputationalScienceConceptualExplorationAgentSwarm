"""A colleague round: an opening shown to other models as colleagues, what each said, and Claude's answer to
every point.

A colleague is shown far more than a critic and is asked for a different view: what it would try that is not
there, where the reasoning looks weakest, and what known result the work resembles. Nothing it says counts
toward how far a claim is trusted. What it suggests is kept under its name; what it claims is checked like
any claim of Claude's.

A round's file holds only what cannot be worked out: which run answered each colleague, and Claude's answer
to each point (taken or not, and why; whether it was already in what the colleague was shown; what a first
check found). The points themselves are read out of the runs each time, so the file cannot misquote a
colleague, and the tally is counted each time, never stored.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Sequence
from enum import StrEnum
from typing import Literal, Self

from pydantic import model_validator

from suite.domain.shapes import Record


class Kind(StrEnum):
    """What kind of thing a colleague said."""

    TRY = "try"  # something to try that is not in the records
    WEAK = "weak"  # a place where the reasoning looks weak
    KNOWN = "known"  # a known result the work resembles


class Point(Record):
    """One thing a colleague said, as its answer holds it."""

    id: str  # the colleague, the kind and the number: fable/try/2
    model: str  # a key of config/models.toml
    kind: Kind
    parts: dict[str, str]  # what it said, each part under its name, in the order it was asked for


def point_id(model: str, kind: Kind, number: int) -> str:
    return f"{model}/{kind.value}/{number}"


class Taken(StrEnum):
    YES = "taken"
    NO = "not taken"


class Novelty(StrEnum):
    """Whether a point adds to what the colleague was shown."""

    NEW = "new"
    IN_LOG = "already in the log"
    IN_IDEAS = "already in the ideas"
    IN_LIBRARY = "already in the technique library"


class FirstCheck(StrEnum):
    NOT_CHECKED = "not checked"
    SURVIVES = "survives a first check"
    FAILS = "fails a first check"


class Response(Record):
    """Claude's answer to one point of a colleague's."""

    point: str  # the point's id
    taken: Taken
    why: str  # what is done with it, or why nothing is
    novelty: Novelty
    where: str = ""  # where in what the colleague was shown it already is; empty for a new point
    first_check: FirstCheck = FirstCheck.NOT_CHECKED
    found: str = ""  # what the first check was and what it found; empty when none was made

    @model_validator(mode="after")
    def _says_why_and_where_and_what_was_found(self) -> Self:
        if not self.why.strip():
            raise ValueError("an answer to a point says why it is taken or not")
        if (self.novelty is Novelty.NEW) == bool(self.where):
            raise ValueError("a point that is already there says where, and a new one names no place")
        if (self.first_check is FirstCheck.NOT_CHECKED) == bool(self.found):
            raise ValueError("a first check says what it found, and nothing is found without one")
        return self


class Asked(Record):
    """One colleague of a round."""

    model: str  # a key of config/models.toml
    run: str = ""  # the run that asked it last, by its id in runs/; empty until it is asked
    # The runs that asked it before and brought no answer, oldest first. A colleague is asked again only on
    # the owner's word, and what the earlier tries took is not forgotten.
    earlier: tuple[str, ...] = ()

    @property
    def runs(self) -> tuple[str, ...]:
        return (*self.earlier, self.run) if self.run else self.earlier


class Round(Record):
    """tasks/<opening>/colleagues/<id>.json."""

    version: Literal[1]
    id: str
    what: str  # what the round is for
    questions: tuple[Asked, ...]  # in the order they are asked
    responses: tuple[Response, ...] = ()

    @property
    def next(self) -> Asked | None:
        """The first colleague that has not been asked."""
        return next((one for one in self.questions if not one.run), None)

    def answered(self, question: Asked, run: str) -> Round:
        """This round with `question` asked by the run `run`. A run that asked it before goes among the
        earlier ones."""
        after = question.model_copy(update={"run": run, "earlier": question.runs})
        return self.model_copy(
            update={"questions": tuple(after if one == question else one for one in self.questions)}
        )

    @model_validator(mode="after")
    def _asks_each_colleague_once_and_answers_each_point_once(self) -> Self:
        for what, names in (
            ("asks each colleague", [one.model for one in self.questions]),
            ("answers each point", [one.point for one in self.responses]),
            ("names each run", [run for one in self.questions for run in one.runs]),
        ):
            twice = sorted(name for name, times in Counter(names).items() if times > 1)
            if twice:
                raise ValueError(f"a round {what} once; more than once here: {', '.join(twice)}")
        unasked = [one.model for one in self.questions if one.earlier and not one.run]
        if unasked:
            raise ValueError(f"a colleague with earlier runs has a last one; none here: {', '.join(unasked)}")
        return self


class Came(StrEnum):
    """What asking one colleague came to."""

    ANSWERED = "answered"
    DECLINED = "declined by the model asked"  # its maker's safeguards flagged the question
    NO_ANSWER = "no answer"
    NOT_ASKED = "not asked"


class Try(Record):
    """One run that put the round's question to a colleague, and what it came to."""

    run: str
    came: Came
    notes: tuple[str, ...] = ()  # why there is no answer
    read: int = 0  # tokens the model was shown
    written: int = 0  # tokens it wrote, its thinking among them
    estimated: bool = False  # the run was stopped and gave no count of its own: both are lower bounds
    seconds: float = 0.0


class Heard(Record):
    """One colleague of a round and what asking it came to: its last run, and the tries before that."""

    question: Asked
    came: Came
    reading: str = ""  # how the colleague read the work as a whole
    notes: tuple[str, ...] = ()  # why there is no answer
    read: int = 0
    written: int = 0
    estimated: bool = False
    seconds: float = 0.0
    earlier: tuple[Try, ...] = ()


class Entry(Record):
    """A point with Claude's answer to it, once there is one."""

    point: Point
    response: Response | None = None


def entries(points: Sequence[Point], responses: Sequence[Response]) -> tuple[Entry, ...]:
    """Each point beside the answer to it, in the order the points were made."""
    answers = {one.point: one for one in responses}
    return tuple(Entry(point=point, response=answers.get(point.id)) for point in points)


def strays(points: Sequence[Point], responses: Sequence[Response]) -> tuple[str, ...]:
    """The answers that are to no point any colleague of the round made, by the point they name."""
    made = {point.id for point in points}
    return tuple(one.point for one in responses if one.point not in made)


class Count(Record):
    """One line of a round's tally: what one colleague's points came to."""

    model: str
    points: int
    kinds: dict[Kind, int]  # how many of each kind; those that occur
    unanswered: int  # points Claude has not answered yet; the counts below are of the answered ones
    new: int
    taken: int
    survive: int
    fail: int

    @property
    def answered(self) -> int:
        return self.points - self.unanswered

    @property
    def unchecked(self) -> int:
        return self.answered - self.survive - self.fail


def tally(made: Sequence[Entry]) -> tuple[Count, ...]:
    """The entries counted by colleague, in the order the colleagues first occur."""
    lines = []
    for model in dict.fromkeys(entry.point.model for entry in made):
        mine = [entry for entry in made if entry.point.model == model]
        answers = [entry.response for entry in mine if entry.response is not None]
        lines.append(
            Count(
                model=model,
                points=len(mine),
                kinds={
                    kind: sum(entry.point.kind is kind for entry in mine)
                    for kind in Kind
                    if any(entry.point.kind is kind for entry in mine)
                },
                unanswered=len(mine) - len(answers),
                new=sum(one.novelty is Novelty.NEW for one in answers),
                taken=sum(one.taken is Taken.YES for one in answers),
                survive=sum(one.first_check is FirstCheck.SURVIVES for one in answers),
                fail=sum(one.first_check is FirstCheck.FAILS for one in answers),
            )
        )
    return tuple(lines)
