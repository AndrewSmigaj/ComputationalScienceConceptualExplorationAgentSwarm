"""Guards: the recipe "reader". Its question is the text alone; it asks what a stranger takes it to claim."""

from __future__ import annotations

from suite.critics import reader
from suite.critics.recipe import question
from suite.critics.subjects import Written
from suite.critics.table import RECIPES
from suite.critics.views import Read, read
from suite.domain.asking import Effort, Role
from suite.domain.reviews import Gathered

SHOWN = Read(text="Finding: every widget of size n has at most n gears. [argued]\n")


def test_the_question_is_the_text_and_the_recipes_own_words() -> None:
    asked = question(reader.RECIPE, SHOWN, "small", "About note.txt of tasks/made-up.")
    assert (asked.role, asked.model, asked.effort) == (Role.CRITIC, "small", Effort.HIGH)
    assert asked.system == reader.SYSTEM
    assert asked.prompt == (
        "THE TEXT\nFinding: every widget of size n has at most n gears. [argued]\n\n" + reader.TASK
    )
    assert "made-up" not in asked.sent and "note.txt" not in asked.sent


def test_the_reader_is_a_stranger_and_is_not_asked_whether_the_text_is_true() -> None:
    assert "knows nothing of how the text was made" in reader.SYSTEM
    task = " ".join(reader.TASK.split())
    assert "You are not asked whether any of it is true." in task
    assert "Include what the text only implies" in task
    assert "also where the two pull apart" in task


def test_it_is_shown_a_text_and_no_claim() -> None:
    assert reader.RECIPE.shows is read and reader.RECIPE.of is Written
    assert reader.RECIPE.max_output_tokens == 32_000 and RECIPES["reader"] is reader.RECIPE


def test_a_reply_comes_to_what_the_reader_took_the_text_to_claim() -> None:
    reply = reader.Reply.model_validate(
        {
            "headline": "Widgets have few gears.",
            "claims": [
                {
                    "says": "A widget of size n has at most n gears.",
                    "how_firmly": "argued",
                    "words": "at most",
                },
                {"says": "The bound holds for every n.", "how_firmly": "proved", "words": "every widget"},
            ],
            "two_ways": [],
            "unexplained": ["gear"],
        }
    )
    assert reply.said() == Gathered(
        claims=("A widget of size n has at most n gears.", "The bound holds for every n.")
    )


def test_the_answer_says_of_each_claim_how_firmly_it_is_taken_and_on_which_words() -> None:
    shape = question(reader.RECIPE, SHOWN, "small", "").answer_schema
    assert shape is not None and "$defs" not in shape
    taken = shape["properties"]["claims"]["items"]
    assert taken["properties"]["how_firmly"]["enum"] == ["proved", "argued", "computed", "cited", "asserted"]
    assert sorted(taken["required"]) == ["how_firmly", "says", "words"]
    assert sorted(shape["required"]) == ["claims", "headline", "two_ways", "unexplained"]


def test_an_empty_text_cannot_be_read() -> None:
    assert reader.RECIPE.lacks(SHOWN) is None
    assert "the text is empty" in (reader.RECIPE.lacks(Read(text=" \n")) or "")
