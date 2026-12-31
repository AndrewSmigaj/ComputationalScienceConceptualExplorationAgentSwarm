"""A recipe: one way of asking a critic about a claim or about a text. Each is a module of its own;
table.py lists them."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from suite.critics.subjects import Claimed, Written
from suite.domain.asking import AS_CLAUDE_WORKS, Model, Question, Role, answer_shape
from suite.domain.reviews import Said
from suite.domain.shapes import Record

# The thinking setting every critic is asked at: Claude's own, by the owner's choice of 2026-12-30 (D24),
# which replaced the setting one below it (D22). It is a setting and not a cap: the model still ends its
# answer itself, and nothing limits what it may write but its maker. Measured at the lower setting: a
# critic's question took 3,000 to 13,400 tokens and both models caught every planted mistake of the first
# experiment. Nothing is measured for a critic at this one yet; the one colleague question at it, with far
# more to read, took 88,000 and 119,000.
EFFORT = AS_CLAUDE_WORKS


class Reply(Record):
    """What a critic gives back, in the shape its recipe asks for."""

    def said(self) -> Said:
        """What this reply comes to, in the words every recipe's replies are scored by."""
        raise NotImplementedError


@dataclass(frozen=True)
class Recipe[Laid: (Claimed, Written), Shown]:
    id: str
    what: str  # what the critic is asked to do, in one line
    system: str  # the whole standing text the critic is given
    of: type[Laid]  # what it is asked about: a claim with what it rests on, or a text (subjects.py)
    shows: Callable[[Laid], Shown]  # which view of that the critic gets (views.py)
    prompt: Callable[[Shown], str]  # the question, made of that view and of nothing else
    lacks: Callable[[Shown], str | None]  # what is lacking for this recipe to be asked of it, if anything
    answer: type[Reply]  # the shape the answer must have
    # What of a claim a look by this recipe is of, when that is less than the whole statement with its
    # proof. It is written into the review that records such a look.
    part: str = ""


def question[Laid: (Claimed, Written), Shown](
    recipe: Recipe[Laid, Shown], shown: Shown, model: Model, why: str
) -> Question:
    """The question this recipe puts about what is seen as `shown`. `why` says what it is asked about and
    why this model is asked; it goes into the record and is never sent."""
    return Question(
        role=Role.CRITIC,
        model=model.key,
        purpose=f"The recipe '{recipe.id}' ({recipe.what}). {why}".strip(),
        system=recipe.system,
        prompt=recipe.prompt(shown),
        effort=EFFORT,
        # No limit of ours on what a critic writes: a reply cut off at one is lost, and paid for.
        max_output_tokens=model.most_written,
        answer_schema=answer_shape(recipe.answer),
    )
