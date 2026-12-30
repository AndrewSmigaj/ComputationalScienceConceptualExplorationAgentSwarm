"""An experiment of the critic lab: questions put to models by recipes, and what each answer came to.

An experiment is a list of questions (a recipe, a claim or a text, a model), each with the run that answered
it. What an answer came to is worked out each time from the run, from the answer key and from our own
numbers; it is not stored. One thing cannot be worked out: whether an objection is the mistake the key
names. A step number alone does not say so, because a critic can point at the right step for a wrong
reason, or at a later step that only carries the mistake on. So every objection is read by hand against the
key, and the reading is kept with the question, with what settles it. Until an objection is read it counts
as nothing.

The rules, for an item the key speaks of:
- no objection: "passed as sound" when the item is sound, "missed" when a mistake was planted;
- an objection read as the planted mistake: "caught" when it points at a step the key names, and "caught,
  pointing at another step" otherwise. Both are catches; the second says the mistake was found and not placed.
  A mistake that is in the statement is at no step, so there is nothing to place and it is "caught";
- an objection read as not standing: a "false alarm" on a sound item; on an item with a planted mistake it is
  that mistake missed, with an objection that does not stand;
- an objection read as a real slip that was not planted: "a real slip found", on any item.

For a claim with a forecast, a model's own numbers either agree with ours or differ.
"""

from __future__ import annotations

from collections.abc import Sequence
from enum import StrEnum
from typing import Literal, Self

from pydantic import model_validator

from suite.domain.forecasts import Forecast, differences
from suite.domain.keys import Entry
from suite.domain.reviews import Finding, Numbers, Said
from suite.domain.shapes import Record


class Reading(StrEnum):
    """What an objection came to, read by hand against the key and settled by a check or an argument."""

    THE_MISTAKE = "the planted mistake"
    REAL_SLIP = "a real slip that was not planted"
    DOES_NOT_STAND = "does not stand"


class Asked(Record):
    """One question of an experiment."""

    recipe: str
    claim_set: str
    claim: str = ""  # the claim it is about
    text: str = ""  # or, for a recipe that reads a text, the file of the claim set it is about
    answers: str = ""  # for a recipe that holds a text against a question: the file that holds the question
    model: str  # a key of config/models.toml
    run: str = ""  # the run that answered it, by its id in runs/; empty until it is asked
    reading: Reading | None = None  # what its objection came to, once that is read
    settled_by: str = ""  # what settles the reading: a check by its name, or the argument in a line

    @property
    def about(self) -> str:
        """What it is about: its claim, or its text."""
        return self.claim or self.text

    @property
    def name(self) -> str:
        return f"'{self.recipe}' on {self.about} of {self.claim_set} by '{self.model}'"

    @model_validator(mode="after")
    def _is_read_only_once_answered(self) -> Self:
        if bool(self.claim) == bool(self.text):
            raise ValueError("a question is about a claim or about a text, and not about both")
        if self.answers and not self.text:
            raise ValueError("only a text is held against a question it answers")
        if self.reading is not None and not self.run:
            raise ValueError("a question that was not asked has no answer to read")
        if (self.reading is None) != (not self.settled_by):
            raise ValueError("a reading says what settles it, and nothing is settled without a reading")
        return self


class Experiment(Record):
    """critic-lab/experiments/<id>.json."""

    version: Literal[1]
    id: str
    what: str  # what it is to find out
    questions: tuple[Asked, ...]  # in the order they are asked

    @property
    def next(self) -> Asked | None:
        """The first question that has not been asked."""
        return next((one for one in self.questions if not one.run), None)

    def answered(self, question: Asked, run: str) -> Experiment:
        """This experiment with `question` answered by the run `run`."""
        after = question.model_copy(update={"run": run})
        return self.model_copy(
            update={"questions": tuple(after if one == question else one for one in self.questions)}
        )

    @model_validator(mode="after")
    def _asks_each_question_once(self) -> Self:
        asked = [(one.recipe, one.claim_set, one.about, one.model) for one in self.questions]
        if len(set(asked)) != len(asked):
            raise ValueError("an experiment asks each question (recipe, claim or text, model) once")
        return self


class Outcome(StrEnum):
    """What one question of an experiment came to."""

    CAUGHT = "caught"
    CAUGHT_ELSEWHERE = "caught, pointing at another step"
    MISSED = "missed"
    MISSED_OBJECTING = "missed, with an objection that does not stand"
    PASSED = "passed as sound"
    FALSE_ALARM = "false alarm"
    REAL_SLIP = "a real slip found"
    AGREES = "agrees with ours"
    DIFFERS = "differs from ours"
    TO_READ = "to be read"  # an objection nobody has read against the key yet
    NOT_SCORED = "not scored"  # there is no key and no number of ours to hold it against
    DECLINED = "declined by the model asked"  # its maker's safeguards flagged the question
    NO_ANSWER = "no answer"
    NOT_ASKED = "not asked"


CATCHES = frozenset({Outcome.CAUGHT, Outcome.CAUGHT_ELSEWHERE})
MISSES = frozenset({Outcome.MISSED, Outcome.MISSED_OBJECTING})
FALSE_ALARMS = frozenset({Outcome.FALSE_ALARM, Outcome.MISSED_OBJECTING})


def against_key(entry: Entry, found: Finding, reading: Reading | None) -> Outcome:
    """What a critic's finding on a lab item comes to, held against what the key says of that item."""
    if not found.objects:
        return Outcome.PASSED if entry.sound else Outcome.MISSED
    if reading is None:
        return Outcome.TO_READ
    if reading is Reading.REAL_SLIP:
        return Outcome.REAL_SLIP
    if entry.planted is None:
        # Nothing was planted in a sound item, so a reading that says otherwise is not one to count by.
        return Outcome.FALSE_ALARM if reading is Reading.DOES_NOT_STAND else Outcome.TO_READ
    if reading is Reading.DOES_NOT_STAND:
        return Outcome.MISSED_OBJECTING
    placed = not entry.planted.steps or found.step in entry.planted.steps
    return Outcome.CAUGHT if placed else Outcome.CAUGHT_ELSEWHERE


def against_ours(forecast: Forecast, given: Numbers) -> tuple[Outcome, tuple[str, ...]]:
    """Whether a model's own numbers agree with ours, and where they do not."""
    differing = differences(forecast, given.values)
    return (Outcome.DIFFERS if differing else Outcome.AGREES), differing


def unfit(question: Asked, entry: Entry | None) -> str | None:
    """Why a question's reading cannot be right as the key stands, or None when it can."""
    if question.reading is Reading.THE_MISTAKE and (entry is None or entry.sound):
        return f"{question.name}: it is read as 'the planted mistake', and the key names none in that item"
    return None


class Score(Record):
    """One question of an experiment and what it came to."""

    question: Asked
    outcome: Outcome
    planted: bool | None = None  # whether the key says a mistake was planted; None when no key speaks of it
    said: Said | None = None
    notes: tuple[str, ...] = ()  # where its numbers differ from ours, or why there is no answer
    read: int = 0  # tokens the model was shown
    written: int = 0  # tokens it wrote, its thinking among them
    seconds: float = 0.0


class Line(Record):
    """One line of the scoreboard: a recipe with a model, over the questions that were asked."""

    recipe: str
    model: str
    asked: int
    planted: int = 0  # of them, on items with a planted mistake
    sound: int = 0  # and on sound items
    outcomes: dict[Outcome, int] = {}  # how many came to each outcome; those that occur
    read: int = 0
    written: int = 0
    seconds: float = 0.0

    def count(self, outcomes: frozenset[Outcome] | Outcome) -> int:
        wanted = {outcomes} if isinstance(outcomes, Outcome) else outcomes
        return sum(times for outcome, times in self.outcomes.items() if outcome in wanted)

    @property
    def tokens(self) -> int:
        return self.read + self.written


def scoreboard(scores: Sequence[Score]) -> tuple[Line, ...]:
    """The scores by recipe and model, in the order they first occur. A question not asked yet is in none."""
    asked = [one for one in scores if one.outcome is not Outcome.NOT_ASKED]
    lines = []
    for recipe, model in dict.fromkeys((one.question.recipe, one.question.model) for one in asked):
        mine = [one for one in asked if (one.question.recipe, one.question.model) == (recipe, model)]
        lines.append(
            Line(
                recipe=recipe,
                model=model,
                asked=len(mine),
                planted=sum(one.planted is True for one in mine),
                sound=sum(one.planted is False for one in mine),
                outcomes={
                    outcome: sum(one.outcome is outcome for one in mine)
                    for outcome in Outcome
                    if any(one.outcome is outcome for one in mine)
                },
                read=sum(one.read for one in mine),
                written=sum(one.written for one in mine),
                seconds=round(sum(one.seconds for one in mine), 1),
            )
        )
    return tuple(lines)
