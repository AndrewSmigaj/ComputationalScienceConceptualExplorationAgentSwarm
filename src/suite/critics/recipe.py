"""A recipe: one way of asking a critic about a claim. Each is a module of its own; table.py lists them."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from suite.critics.views import View
from suite.domain.asking import Effort, Question, Role
from suite.domain.shapes import Record


@dataclass(frozen=True)
class Recipe:
    id: str
    what: str  # what the critic is asked to do, in one line
    system: str  # the whole standing text the critic is given
    prompt: Callable[[View], str]  # the question, made of the view and of nothing else
    lacks: Callable[[View], str | None]  # what a claim lacks for this recipe to be asked of it, if anything
    answer: type[Record]  # the shape the answer must have
    effort: Effort
    max_output_tokens: int


def question(recipe: Recipe, shown: View, model_key: str, why: str) -> Question:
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
        answer_schema=recipe.answer.model_json_schema(),
    )
