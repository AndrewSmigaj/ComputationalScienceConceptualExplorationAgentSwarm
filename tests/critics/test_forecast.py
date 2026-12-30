"""Guards: the recipe "forecast". The critic gets the question and the names wanted, never our answer."""

from __future__ import annotations

from suite.critics import forecast
from suite.critics.recipe import question
from suite.critics.table import RECIPES
from suite.critics.views import Blind, blind
from suite.domain.asking import Effort, Role
from suite.domain.reviews import Numbers
from tests.support import MODEL

SHOWN = Blind(question="How many gears can a widget of size 7 have at most?", wanted=("gears", "ratio"))


def test_the_question_is_made_of_the_blind_view_and_the_recipes_own_words() -> None:
    asked = question(forecast.RECIPE, SHOWN, MODEL, "About C1 of tasks/made-up.")
    assert (asked.role, asked.model, asked.effort) == (Role.CRITIC, "small", Effort.XHIGH)
    assert asked.system == forecast.SYSTEM
    assert asked.prompt == (
        "THE QUESTION\nHow many gears can a widget of size 7 have at most?\n\n"
        "GIVE THESE NUMBERS, IN THIS ORDER\n1. gears\n2. ratio\n\n" + forecast.TASK
    )
    assert asked.answer_schema == forecast.Reply.model_json_schema()
    assert "made-up" not in asked.sent


def test_it_is_shown_the_blind_view_and_told_that_no_answer_is_shown_to_it() -> None:
    assert forecast.RECIPE.shows is blind and RECIPES["forecast"] is forecast.RECIPE
    assert "Nobody else's answer is shown to you" in forecast.TASK
    assert "say in your working that it is not derived" in forecast.TASK


def test_the_answer_is_numbers_in_order_with_their_exact_forms() -> None:
    shape = forecast.Reply.model_json_schema()
    assert shape["properties"]["values"] == {"items": {"type": "number"}, "title": "Values", "type": "array"}
    assert shape["properties"]["forms"]["items"] == {"type": "string"}
    assert sorted(shape["required"]) == ["forms", "values", "working"]
    assert shape["additionalProperties"] is False
    # The shape is flat: the program that carries the question is handed nothing it must look up elsewhere.
    assert "$defs" not in shape
    reply = forecast.Reply(working="w", values=(7.0, 1.5), forms=("7", "3/2"))
    assert reply.said() == Numbers(values=(7.0, 1.5))


def test_a_claim_with_no_question_written_for_it_cannot_be_forecast() -> None:
    assert forecast.RECIPE.lacks(SHOWN) is None
    assert "no question is written for it" in (forecast.RECIPE.lacks(Blind()) or "")
