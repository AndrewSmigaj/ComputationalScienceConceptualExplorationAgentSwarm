"""Guards: a round's first question. It holds the three things shown and the task, and its reply is points."""

from __future__ import annotations

import json

import pytest
from pydantic import ValidationError

from suite.colleagues import first
from suite.colleagues.views import Shown
from suite.domain.asking import Effort, Role
from suite.domain.rounds import Kind
from tests.project import A_VIEW
from tests.support import MODEL

SHOWN = Shown(log="THE-LOG", ideas="THE-IDEAS", techniques="THE-INDEX")


def test_the_question_is_a_colleagues_and_holds_what_is_shown_then_the_task_and_nothing_else() -> None:
    asked = first.question(SHOWN, MODEL, "The first question of a made-up round.")
    assert (asked.role, asked.model) == (Role.COLLEAGUE, "small")
    # As Claude itself works: its own thinking setting, and no limit on what it writes but its maker's.
    assert (asked.effort, asked.max_output_tokens) == (Effort.XHIGH, MODEL.most_written)
    assert asked.system == first.SYSTEM
    assert asked.prompt == (
        "THE LOG OF THE RUN\nTHE-LOG\n\n"
        "THE IDEAS OF THE RUN\nTHE-IDEAS\n\n"
        f"THE INDEX OF OUR TECHNIQUE LIBRARY\n{first.INDEX_LEAD}\n\nTHE-INDEX\n\n"
        f"{first.TASK}"
    )
    # Why it is asked is kept with the record and never sent.
    assert asked.purpose == "The first question of a made-up round." and "made-up round" not in asked.sent


def test_the_answer_shape_names_every_field_the_task_asks_for_and_points_nowhere() -> None:
    shape = first.question(SHOWN, MODEL, "why").answer_schema
    assert shape is not None and "$ref" not in json.dumps(shape) and "$defs" not in shape
    assert shape["required"] == ["reading", "to_try", "weakest", "resembles"]
    fields = {name: list(shape["properties"][name]["items"]["properties"]) for name in shape["required"][1:]}
    assert fields == {
        "to_try": ["what", "why", "first_step"],
        "weakest": ["where", "what", "settle"],
        "resembles": ["where", "result", "says", "sure"],
    }
    for name, parts in fields.items():
        for part in parts:
            assert f'"{part}"' in first.TASK, f"the task does not name '{part}' of '{name}'"
    assert shape["properties"]["resembles"]["items"]["properties"]["sure"]["enum"] == [
        "sure",
        "fairly sure",
        "unsure",
    ]


def test_an_opening_with_something_missing_cannot_be_put_to_a_colleague() -> None:
    assert first.lacks(SHOWN) is None
    assert first.lacks(Shown(log="THE-LOG")) == (
        "there is nothing to show for: ideas, the technique library's index"
    )
    assert first.lacks(Shown()) == (
        "there is nothing to show for: a log its claims are written down in, ideas, "
        "the technique library's index"
    )


def test_a_reply_is_read_as_points_under_the_colleagues_name_numbered_by_kind() -> None:
    more = A_VIEW | {"to_try": [*A_VIEW["to_try"], {"what": "Bound size 5.", "why": "w", "first_step": "s"}]}
    reply = first.Reply.model_validate(more)
    points = reply.points("small")
    assert [(point.id, point.kind) for point in points] == [
        ("small/try/1", Kind.TRY),
        ("small/try/2", Kind.TRY),
        ("small/weak/1", Kind.WEAK),
        ("small/known/1", Kind.KNOWN),
    ]
    assert all(point.model == "small" for point in points)
    assert points[0].parts == {
        "what": "Count the widget of size 4.",
        "why": "One case is thin.",
        "first step": "Run it for 4.",
    }
    assert list(points[2].parts) == ["where", "what", "what would settle it"]
    assert points[3].parts["how sure"] == "unsure" and list(points[3].parts)[:3] == [
        "where",
        "result",
        "what it says",
    ]
    assert (
        first.Reply.model_validate(A_VIEW | {"to_try": [], "weakest": [], "resembles": []}).points("s") == ()
    )


def test_a_reply_with_a_field_missing_or_a_made_up_degree_of_sureness_is_not_a_reply() -> None:
    with pytest.raises(ValidationError):
        first.Reply.model_validate({name: value for name, value in A_VIEW.items() if name != "reading"})
    unsure = [A_VIEW["resembles"][0] | {"sure": "certain"}]
    with pytest.raises(ValidationError):
        first.Reply.model_validate(A_VIEW | {"resembles": unsure})
