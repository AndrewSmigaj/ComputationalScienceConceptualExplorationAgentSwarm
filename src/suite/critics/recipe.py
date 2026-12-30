"""A recipe: one way of asking a critic about a claim. Each is a module of its own; table.py lists them."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from suite.domain.asking import Effort, Question, Role, answer_shape
from suite.domain.claims import Claim
from suite.domain.reviews import Said
from suite.domain.shapes import Record


class Reply(Record):
    """What a critic gives back, in the shape its recipe asks for."""

    def said(self) -> Said:
        """What this reply comes to, in the words every recipe's replies are scored by."""
        raise NotImplementedError


@dataclass(frozen=True)
class Recipe[Shown]:
    id: str
    what: str  # what the critic is asked to do, in one line
    system: str  # the whole standing text the critic is given
    shows: Callable[[Claim], Shown]  # which view of a claim the critic gets (views.py)
    prompt: Callable[[Shown], str]  # the question, made of that view and of nothing else
    lacks: Callable[[Shown], str | None]  # what a claim lacks for this recipe to be asked of it, if anything
    answer: type[Reply]  # the shape the answer must have
    effort: Effort
    max_output_tokens: int  # the most the critic may write, its thinking included


def question[Shown](recipe: Recipe[Shown], shown: Shown, model_key: str, why: str) -> Question:
    """The question this recipe puts about a claim seen as `shown`. `why` says what it is asked about and
    why this model is asked; it goes into the record and is never sent."""
    return Question(
        role=Role.CRITIC,
        model=model_key,
        purpose=f"The recipe '{recipe.id}' ({recipe.what}). {why}".strip(),
        system=recipe.system,
        prompt=recipe.prompt(shown),
        effort=recipe.effort,
        max_output_tokens=recipe.max_output_tokens,
        answer_schema=answer_shape(recipe.answer),
    )
