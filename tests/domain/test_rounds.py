"""Guards: the shape of a colleague round and its tally. Each point answered once, with why."""

from __future__ import annotations

from typing import Any

import pytest
from pydantic import ValidationError

from suite.domain.rounds import (
    Asked,
    Count,
    FirstCheck,
    Kind,
    Novelty,
    Point,
    Response,
    Round,
    Taken,
    entries,
    point_id,
    strays,
    tally,
)
from suite.domain.shapes import read_as, written


def a_point(model: str = "small", kind: Kind = Kind.TRY, number: int = 1) -> Point:
    return Point(id=point_id(model, kind, number), model=model, kind=kind, parts={"what": "Count size 4."})


def a_response(point: str = "small/try/1", **changes: Any) -> Response:
    fields: dict[str, Any] = {
        "point": point,
        "taken": Taken.YES,
        "why": "One case is thin.",
        "novelty": Novelty.NEW,
    }
    return Response(**(fields | changes))


def a_round(**changes: Any) -> Round:
    fields: dict[str, Any] = {
        "version": 1,
        "id": "round-1",
        "what": "A first look by two colleagues.",
        "questions": (Asked(model="small"), Asked(model="large")),
    }
    return Round(**(fields | changes))


def test_a_round_is_read_back_as_it_was_written() -> None:
    checked = a_response(first_check=FirstCheck.SURVIVES, found="Size 4 has 4 gears, by count.py.")
    there = a_response("large/weak/1", taken=Taken.NO, novelty=Novelty.IN_LOG, where="What was not checked")
    held = a_round(
        questions=(Asked(model="small", run="20260102-120000-colleague-small"), Asked(model="large")),
        responses=(checked, there),
    )
    assert read_as(Round, written(held), "round-1.json") == held


@pytest.mark.parametrize(
    ("changes", "said"),
    [
        ({"why": "  "}, "says why it is taken or not"),
        ({"novelty": Novelty.IN_IDEAS}, "already there says where"),
        ({"where": "I-1"}, "a new one names no place"),
        ({"first_check": FirstCheck.FAILS}, "a first check says what it found"),
        ({"found": "Size 4 has 4 gears."}, "nothing is found without one"),
    ],
)
def test_an_answer_says_why_and_where_and_what_a_check_found(changes: dict[str, Any], said: str) -> None:
    with pytest.raises(ValidationError, match=said):
        a_response(**changes)


def test_a_round_asks_each_colleague_once_and_answers_each_point_once() -> None:
    with pytest.raises(ValidationError, match="asks each colleague once; more than once here: small"):
        a_round(questions=(Asked(model="small"), Asked(model="small")))
    with pytest.raises(ValidationError, match="answers each point once; more than once here: small/try/1"):
        a_round(responses=(a_response(), a_response(taken=Taken.NO)))


def test_a_colleague_asked_again_keeps_the_runs_that_asked_it_before() -> None:
    once = a_round().answered(Asked(model="small"), "run-1")
    twice = once.answered(once.questions[0], "run-2")
    thrice = twice.answered(twice.questions[0], "run-3")
    assert twice.questions[0] == Asked(model="small", run="run-2", earlier=("run-1",))
    assert thrice.questions[0] == Asked(model="small", run="run-3", earlier=("run-1", "run-2"))
    assert thrice.next == Asked(model="large")


@pytest.mark.parametrize(
    ("questions", "said"),
    [
        (
            (Asked(model="small", run="run-1"), Asked(model="large", run="run-2", earlier=("run-1",))),
            "a round names each run once; more than once here: run-1",
        ),
        (
            (Asked(model="small", earlier=("run-1",)),),
            "a colleague with earlier runs has a last one; none here: small",
        ),
    ],
)
def test_a_round_that_names_a_run_twice_or_only_earlier_runs_is_refused(
    questions: tuple[Asked, ...], said: str
) -> None:
    with pytest.raises(ValidationError, match=said):
        a_round(questions=questions)


def test_the_next_colleague_is_the_first_not_asked_and_an_answered_one_keeps_its_run() -> None:
    held = a_round()
    assert held.next == Asked(model="small")
    after = held.answered(Asked(model="small"), "20260102-120000-colleague-small")
    assert after.questions[0].run == "20260102-120000-colleague-small" and after.next == Asked(model="large")
    assert after.answered(Asked(model="large"), "20260102-120100-colleague-large").next is None


def test_each_point_stands_beside_its_answer_and_an_answer_to_no_point_is_a_stray() -> None:
    points = (a_point(), a_point(kind=Kind.WEAK))
    answers = (a_response(), a_response("small/known/1"), a_response("large/try/1"))
    made = entries(points, answers)
    assert [(one.point.id, one.response) for one in made] == [
        ("small/try/1", answers[0]),
        ("small/weak/1", None),
    ]
    assert strays(points, answers) == ("small/known/1", "large/try/1")


def test_the_tally_counts_by_colleague_and_only_what_was_answered() -> None:
    points = (
        a_point(),
        a_point(number=2),
        a_point(kind=Kind.WEAK),
        a_point(kind=Kind.KNOWN),
        a_point("large"),
    )
    answers = (
        a_response(first_check=FirstCheck.SURVIVES, found="It holds at size 4."),
        a_response("small/try/2", taken=Taken.NO, first_check=FirstCheck.FAILS, found="Dead at size 2."),
        a_response("small/weak/1", novelty=Novelty.IN_LOG, where="What was not checked"),
    )
    small, large = tally(entries(points, answers))
    assert small == Count(
        model="small",
        points=4,
        kinds={Kind.TRY: 2, Kind.WEAK: 1, Kind.KNOWN: 1},
        unanswered=1,
        new=2,
        taken=2,
        survive=1,
        fail=1,
    )
    assert (small.answered, small.unchecked) == (3, 1)
    assert large == Count(
        model="large", points=1, kinds={Kind.TRY: 1}, unanswered=1, new=0, taken=0, survive=0, fail=0
    )
    assert tally(()) == ()
