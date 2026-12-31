"""Reviews: what another model, asked about a claim, objected to, and what became of each objection."""

from __future__ import annotations

from enum import StrEnum
from typing import Literal, Self

from pydantic import model_validator

from suite.domain.asking import Role
from suite.domain.shapes import Record


class State(StrEnum):
    """Where an objection stands."""

    OPEN = "open"  # nobody has settled it
    ANSWERED = "answered"  # settled, and the claim stands as it is written now; `answer` says how
    UPHELD = "upheld"  # it stands against the claim as it is written now; `answer` says what was found


class Objection(Record):
    text: str
    step: int | None = None  # the step of the claim's proof it points at
    state: State = State.OPEN
    answer: str = ""

    @model_validator(mode="after")
    def _says_how_it_was_settled(self) -> Self:
        if (self.state is State.OPEN) == bool(self.answer):
            raise ValueError(
                "an objection that is answered or upheld says how, and an open one has no answer"
            )
        return self


class Review(Record):
    """One model's look at one claim, as the claim was worded then. A critic saw only the claim; a
    colleague saw more. A review with no objections is that model's agreement, with the whole statement
    unless `part` names less of it. When the statement is worded anew the look is of an earlier wording:
    it stays in the record, and its agreement no longer counts for the claim."""

    claim: str
    by: Role
    run: str  # the question it came from, by its id in runs/
    # What stands for the statement as it was worded for this look (suite.domain.claims.wording): the
    # wording a critic was shown, or, for a look that was shown less than the statement (the question of a
    # forecast, a colleague's log), the wording the statement had when the look was made.
    wording: str
    part: str = ""  # what of the statement the look was of, when it was not of all of it
    objections: tuple[Objection, ...] = ()

    @model_validator(mode="after")
    def _is_by_a_critic_or_a_colleague(self) -> Self:
        if self.by not in (Role.CRITIC, Role.COLLEAGUE):
            raise ValueError("a review is by a critic or by a colleague")
        return self


class Finding(Record):
    """What a critic who read a proof came to: an objection at a step, or none."""

    objects: bool
    step: int | None = None  # the step it points at
    text: str = ""  # what it objects to


class Numbers(Record):
    """What a critic who was asked for numbers gave, in the order they were asked for."""

    values: tuple[float, ...]


class Gathered(Record):
    """What a critic who read a text as a stranger would took it to claim, one sentence for each claim."""

    claims: tuple[str, ...]


class Unmet(Record):
    """What a critic who held a text against the question it answers found short: one line for each thing
    the question asks for that the text does not give in full, and none when it gives all of it."""

    lacking: tuple[str, ...]


# What a critic's reply comes to, whatever recipe asked for it.
Said = Finding | Numbers | Gathered | Unmet


class ReviewsFile(Record):
    """reviews.json. Version 2 gave every review the wording it is of."""

    version: Literal[2]
    reviews: tuple[Review, ...]
