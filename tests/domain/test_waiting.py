"""Guards: the record of what waits for the owner. A pick is one of the choices; a guarded choice says so."""

from __future__ import annotations

from typing import Any

import pytest
from pydantic import ValidationError

from suite.domain import waiting
from suite.domain.desk import Guarded, Kind, Named
from suite.domain.waiting import Option, Waiting
from tests.waiting import HELPER, LOOK, ROUNDED, TASKS, an_ask, some_questions


def test_a_question_knows_its_choices_and_claudes_pick() -> None:
    ask = an_ask()
    assert ask.picked.label == "Blue"
    assert ask.option("red") == ask.options[1] and ask.option("green") is None


@pytest.mark.parametrize(
    ("changes", "says"),
    [
        ({"pick": "green"}, "Claude's pick 'green' is none of its choices"),
        ({"options": (Option(id="blue", label="Blue", effect="x"),) * 2}, "two of its choices share an id"),
        ({"options": (Option(id="blue", label="Blue", effect="x"),)}, "at least 2 items"),
        ({"more": ("the seventh decision",)}, "String should match pattern"),
        ({"id": "Which colour?"}, "String should match pattern"),
        ({"question": ""}, "at least 1 character"),
    ],
)
def test_a_question_that_does_not_hold_together_is_refused(changes: dict[str, Any], says: str) -> None:
    with pytest.raises(ValidationError, match=says):
        an_ask(**changes)


def test_no_two_entries_share_a_name() -> None:
    with pytest.raises(ValidationError, match="two entries share an id"):
        Waiting(version=1, asks=(an_ask("rounded"),), decided=(ROUNDED,))
    assert some_questions().ask("look") == LOOK and some_questions().ask("rounded") is None


def test_every_entry_says_which_entry_of_the_waiting_list_it_comes_from() -> None:
    record = Waiting(version=1, asks=(an_ask(), HELPER), decided=(ROUNDED,), later=(TASKS,))
    assert record.sources == (
        "The colour of the widget",
        "A helper for the sources",
        "The colour of the widget",
        "Which tasks come next",
    )
    assert waiting.NOTHING.sources == ()


def test_an_answer_is_kept_under_the_questions_name_with_the_choice_in_words() -> None:
    press = waiting.answer(an_ask(), an_ask().options[1], "  Not blue, please.  ")
    assert press.kind is Kind.ANSWER
    assert press.about == Named(id="question:colour", words="Which colour is the widget?")
    assert press.what == Named(id="red", words="Red")
    assert (press.note, press.guards) == ("Not blue, please.", None)


def test_a_choice_that_is_a_yes_to_one_of_the_three_is_marked_so_on_the_desk() -> None:
    assert waiting.answer(LOOK, LOOK.options[1]).guards is Guarded.MODEL
    assert waiting.answer(LOOK, LOOK.options[0]).guards is None
    assert waiting.answer(HELPER, HELPER.picked).guards is Guarded.AGENT
