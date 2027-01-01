"""Guards: the record of ideas. Where each idea stands, the order, the line, and every change to them."""

from __future__ import annotations

from typing import Any

import pytest
from pydantic import ValidationError

from suite.domain import ideas as rules
from suite.domain.ideas import (
    STATUS_WORDS,
    Frame,
    Idea,
    Ideas,
    MadeBy,
    NotDone,
    Reached,
    Stage,
    Stands,
    Where,
)
from suite.domain.trust import InAWord
from tests.support import A_REASON, an_idea, put_aside, ranked, some_ideas

OTHER_REASON = "Did not pass the filter"


def numbered(count: int, first: int = 1) -> tuple[Idea, ...]:
    """Made-up ideas R-<first> onward, each made by the step of its number."""
    return tuple(
        an_idea(id=f"R-{n}", title=f"Idea {n}", made_by=MadeBy(run=1, step=n))
        for n in range(first, first + count)
    )


def a_record(candidates: int = 3, below: int = 2, aside: int = 1) -> Ideas:
    """R-1.. as candidates, the next as ideas below the line, the last set aside."""
    kept = ranked(*numbered(candidates + below), below=below)
    gone = tuple(put_aside(one) for one in numbered(aside, first=candidates + below + 1))
    return some_ideas(*kept, *gone)


def ids(ideas: tuple[Idea, ...]) -> list[str]:
    return [one.id for one in ideas]


def test_the_ideas_are_told_apart_by_where_they_stand_and_the_kept_ones_are_in_order() -> None:
    record = a_record()
    assert ids(rules.candidates(record)) == ["R-1", "R-2", "R-3"]
    assert ids(rules.below(record)) == ["R-4", "R-5"]
    assert ids(rules.kept(record)) == ["R-1", "R-2", "R-3", "R-4", "R-5"]
    assert ids(rules.aside(record)) == ["R-6"]
    assert rules.steps(record) == 6


def test_the_order_is_the_ranks_and_not_the_order_written() -> None:
    first, second = ranked(*numbered(2))
    assert ids(rules.kept(some_ideas(second, first))) == ["R-1", "R-2"]


def test_ideas_set_aside_are_grouped_by_reason_in_the_records_order_and_an_empty_reason_is_left_out() -> None:
    one, two, three = numbered(3)
    record = some_ideas(
        put_aside(one, OTHER_REASON),
        put_aside(two, A_REASON),
        put_aside(three, OTHER_REASON),
        reasons=(A_REASON, "Never used", OTHER_REASON),
    )
    assert [(reason, ids(under)) for reason, under in rules.by_reason(record)] == [
        (A_REASON, ["R-2"]),
        (OTHER_REASON, ["R-1", "R-3"]),
    ]


def stands(where: Where, **said: Any) -> Stands:
    return Stands(where=where, **({"why": "made up"} | said))


@pytest.mark.parametrize(
    ("ideas", "changes", "said"),
    [
        ((an_idea(), an_idea()), {}, "the idea 'R-1' is there more than once"),
        ((an_idea(status="proved"),), {}, "its status 'proved' is not one of"),
        ((an_idea(made_by=MadeBy(run=2, step=1)),), {}, "run 2, which the record does not list"),
        ((an_idea(frames=(Frame(domain="weather", picture="a front"),)),), {}, "borrows from 'weather'"),
        ((put_aside(an_idea(), "Out of fashion"),), {}, "'Out of fashion' is not one of"),
        ((an_idea(stands=stands(Where.CANDIDATE, rank=2)),), {}, "not ranked 1, 2, 3 and so on"),
        ((*ranked(*numbered(2)), an_idea(id="R-3")), {}, "not ranked 1, 2, 3 and so on"),
        (
            (
                an_idea(id="R-1", stands=stands(Where.BELOW, rank=1)),
                an_idea(id="R-2", stands=stands(Where.CANDIDATE, rank=2)),
            ),
            {},
            "a candidate is ranked after an idea below the line",
        ),
        ((an_idea(),), {"reasons": (A_REASON, A_REASON)}, "more than once"),
        ((an_idea(),), {"version": 2}, "version"),
    ],
)  # fmt: skip
def test_a_record_that_does_not_hold_together_is_refused(
    ideas: tuple[Idea, ...], changes: dict[str, Any], said: str
) -> None:
    with pytest.raises(ValidationError) as stop:
        some_ideas(*ideas, **changes)
    assert said in str(stop.value)


@pytest.mark.parametrize(
    "said",
    [
        {"where": Where.ASIDE, "rank": 1, "reason": A_REASON},  # set aside, and ranked
        {"where": Where.ASIDE},  # set aside with no reason
        {"where": Where.CANDIDATE},  # kept with no rank
        {"where": Where.BELOW, "rank": 1, "reason": A_REASON},  # kept, with a reason to set it aside
    ],
)
def test_where_an_idea_stands_is_kept_with_a_rank_or_set_aside_with_a_reason(said: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        Stands(**({"why": "made up"} | said))


def test_a_kept_idea_is_moved_above_or_beneath_another_on_its_side_of_the_line() -> None:
    record = a_record()
    assert ids(rules.kept(rules.moved(record, "R-3", above="R-1"))) == ["R-3", "R-1", "R-2", "R-4", "R-5"]
    assert ids(rules.kept(rules.moved(record, "R-1", beneath="R-2"))) == ["R-2", "R-1", "R-3", "R-4", "R-5"]
    down = rules.moved(record, "R-4", beneath="R-5")
    assert ids(rules.below(down)) == ["R-5", "R-4"] and ids(rules.candidates(down)) == ["R-1", "R-2", "R-3"]
    assert [one.stands.rank for one in rules.kept(down)] == [1, 2, 3, 4, 5]
    assert rules.kept(record)[0].stands.rank == 1  # the record handed in is not changed


@pytest.mark.parametrize(
    ("idea", "to", "said"),
    [
        ("R-1", {"above": "R-4"}, "do not stand on the same side of the line"),
        ("R-1", {"above": "R-6"}, "do not stand on the same side of the line"),
        ("R-6", {"beneath": "R-1"}, "do not stand on the same side of the line"),
        ("R-1", {"above": "R-1"}, "one idea and one other idea"),
        ("R-1", {"above": "R-2", "beneath": "R-3"}, "one idea and one other idea"),
        ("R-9", {"above": "R-1"}, "R-9"),
        ("R-1", {"above": "R-9"}, "R-9"),
    ],
)
def test_a_move_that_does_not_fit_is_not_done(idea: str, to: dict[str, str], said: str) -> None:
    with pytest.raises(NotDone) as stop:
        rules.moved(a_record(), idea, **to)
    assert said in str(stop.value)


def test_an_idea_brought_back_is_the_last_of_the_candidates_and_keeps_its_line_unless_given_one() -> None:
    record = a_record()
    back = rules.to_candidates(record, "R-6")
    assert ids(rules.candidates(back)) == ["R-1", "R-2", "R-3", "R-6"] and rules.aside(back) == ()
    assert ids(rules.below(back)) == ["R-4", "R-5"]
    assert rules.candidates(back)[-1].stands == Stands(where=Where.CANDIDATE, rank=4, why="It led nowhere.")
    up = rules.to_candidates(record, "R-5", why="  Worth a look after all. ")
    assert ids(rules.candidates(up)) == ["R-1", "R-2", "R-3", "R-5"] and ids(rules.below(up)) == ["R-4"]
    assert rules.candidates(up)[-1].stands.why == "Worth a look after all."
    with pytest.raises(NotDone, match="is a candidate already"):
        rules.to_candidates(record, "R-1")


def test_a_candidate_put_below_the_line_is_the_first_there() -> None:
    record = a_record()
    down = rules.below_the_line(record, "R-1")
    assert ids(rules.candidates(down)) == ["R-2", "R-3"] and ids(rules.below(down)) == ["R-1", "R-4", "R-5"]
    with pytest.raises(NotDone, match="is not a candidate"):
        rules.below_the_line(record, "R-4")
    with pytest.raises(NotDone, match="is not a candidate"):
        rules.below_the_line(record, "R-6")


def test_an_idea_is_set_aside_under_one_of_the_records_reasons_with_a_line_that_says_why() -> None:
    record = a_record()
    gone = rules.set_aside(record, "R-2", A_REASON, " Nothing came of it. ")
    assert ids(rules.kept(gone)) == ["R-1", "R-3", "R-4", "R-5"] and ids(rules.aside(gone)) == ["R-2", "R-6"]
    assert [one.stands.rank for one in rules.kept(gone)] == [1, 2, 3, 4]
    held = next(one for one in gone.ideas if one.id == "R-2")
    assert held.stands == Stands(where=Where.ASIDE, reason=A_REASON, why="Nothing came of it.")
    for reason, why, said in (
        ("Out of fashion", "x", "is not one of the record's reasons"),
        (A_REASON, "  ", "one line that says why"),
    ):
        with pytest.raises(NotDone, match=said):
            rules.set_aside(record, "R-2", reason, why)
    with pytest.raises(NotDone, match="is set aside already"):
        rules.set_aside(record, "R-6", A_REASON, "x")


def test_a_reason_is_added_once_and_listed_last() -> None:
    record = a_record()
    assert rules.with_reason(record, OTHER_REASON).reasons == (A_REASON, OTHER_REASON)
    assert rules.with_reason(record, A_REASON) is record and rules.with_reason(record, "  ") is record
    gone = rules.set_aside(rules.with_reason(record, OTHER_REASON), "R-1", OTHER_REASON, "Filtered.")
    assert [reason for reason, _ in rules.by_reason(gone)] == [A_REASON, OTHER_REASON]


def test_three_hundred_ideas_keep_the_candidates_on_top_whatever_is_changed() -> None:
    record = a_record(candidates=12, below=55, aside=233)
    assert len(record.ideas) == 300
    record = rules.moved(record, "R-12", above="R-1")
    record = rules.to_candidates(record, "R-300")
    record = rules.below_the_line(record, "R-2")
    record = rules.set_aside(record, "R-40", A_REASON, "Filtered out.")
    kept = rules.kept(record)
    assert [one.stands.rank for one in kept] == list(range(1, len(kept) + 1))
    line = len(rules.candidates(record))
    assert all(one.stands.where is Where.CANDIDATE for one in kept[:line])
    assert all(one.stands.where is Where.BELOW for one in kept[line:])
    assert (
        ids(rules.candidates(record))[:2] == ["R-12", "R-1"] and ids(rules.candidates(record))[-1] == "R-300"
    )
    assert ids(rules.below(record))[0] == "R-2" and len(rules.aside(record)) == 233
    assert len(record.ideas) == 300  # nothing is lost


@pytest.mark.parametrize(
    ("status", "reached", "stage"),
    [
        ("idea only", Reached(), Stage.NOT_WORKED_ON),
        ("by hand", Reached(), Stage.NO_STATEMENT),
        ("checked", Reached(statements=1), Stage.STATED),
        ("checked", Reached(statements=2, passes=True), Stage.CHECK_PASSES),
        ("checked", Reached(statements=1, looked=True), Stage.LOOKED_AT),
        ("checked", Reached(statements=1, passes=True, looked=True), Stage.LOOKED_AT),
        ("checked", Reached(statements=1, looked=True, in_text=True), Stage.IN_A_TEXT),
        ("checked", Reached(statements=1, in_text=True, posted=True), Stage.ON_THE_HUB),
        ("dead end", Reached(statements=1, looked=True), Stage.DEAD_END),
        ("dead end", Reached(), Stage.DEAD_END),
    ],
)
def test_how_far_the_work_on_an_idea_got_is_the_furthest_any_statement_of_it_reached(
    status: str, reached: Reached, stage: Stage
) -> None:
    assert rules.stage(an_idea(status=status), reached) is stage


def test_the_stages_are_in_order_and_a_dead_end_is_none_of_them() -> None:
    assert [one.value for one in rules.STAGES] == [
        "not worked on",
        "no statement yet",
        "written as a statement",
        "a check passes",
        "looked at",
        "in a text",
        "on the hub",
    ]
    assert Stage.DEAD_END not in rules.STAGES


def test_the_status_words_are_the_words_for_trust_and_the_word_for_a_dead_end() -> None:
    assert set(STATUS_WORDS) == {one.value for one in InAWord} | {rules.DEAD_END}
    assert InAWord.IDEA.value == rules.NOT_WORKED_ON
