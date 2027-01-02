"""Guards: a run of the search. A domain comes in only with a frame collision; the tree; a run's changes."""

from __future__ import annotations

from typing import Any

import pytest
from pydantic import ValidationError

from suite.domain import explorations as rules
from suite.domain.explorations import (
    DOMAIN_TWICE,
    NO_COLLISION,
    NO_TECHNIQUE,
    OPENING,
    TOO_MANY_DOMAINS,
    Exploration,
    Link,
    NotDone,
    Step,
)
from suite.domain.ideas import Frame, MadeBy
from tests.search import COLLIDE, DRIFT, IN_HAND, MANUAL, PUSH, STEPS, SWAP, TURN, a_run, going, searched

PLACED = rules.steps_of([a_run()])


def test_a_step_that_names_a_domain_without_a_frame_collision_is_refused() -> None:
    with pytest.raises(ValidationError, match="A domain comes in with a frame collision"):
        Step(n=1, chain=(Link(technique=TURN),), domains=("clockwork",))
    # The same domain comes in once the chain has the frame collision, wherever in the chain it stands.
    for chain in ((COLLIDE, TURN), (TURN, COLLIDE)):
        step = Step(n=1, chain=tuple(Link(technique=code) for code in chain), domains=("clockwork",))
        assert step.collides and step.domains == ("clockwork",)
    assert rules.not_whole([TURN], ["clockwork"]) == NO_COLLISION
    assert rules.not_whole([TURN], []) == "" and rules.not_whole([COLLIDE], []) == ""
    with pytest.raises(NotDone, match="A domain comes in with a frame collision"):
        rules.begun(a_run(), OPENING, [TURN], ["clockwork"])


def test_a_step_needs_a_technique_and_collides_one_domain_or_two_each_once() -> None:
    assert rules.not_whole([], []) == NO_TECHNIQUE
    assert rules.not_whole([COLLIDE], ["a", "a"]) == DOMAIN_TWICE
    assert rules.not_whole([COLLIDE], ["a", "b", "c"]) == TOO_MANY_DOMAINS
    assert rules.not_whole([COLLIDE, TURN], ["a", "b"]) == ""
    with pytest.raises(ValidationError):
        Step(n=1, chain=())
    with pytest.raises(ValidationError):
        Step(n=1, chain=(Link(technique="L1-01"),))  # a technique goes by the manual's code


@pytest.mark.parametrize(
    ("changes", "says"),
    [
        ({"steps": (STEPS[0], STEPS[2])}, "not numbered 1, 2, 3"),
        ({"steps": (STEPS[0], STEPS[1].model_copy(update={"made": ("I-1",)}))}, "made by more than one step"),
        ({"steps": (STEPS[0].model_copy(update={"start": "I-2"}), STEPS[1])}, "which a later step makes"),
        ({"steps": (STEPS[0].model_copy(update={"start": "I-1"}),)}, "it names an idea twice"),
        ({"steps": (STEPS[0].model_copy(update={"made": ("I-1", "I-1")}),)}, "it names an idea twice"),
        ({"steps": (*STEPS, IN_HAND)}, "is in hand, and it is not the last step of a run that is going"),
        ({"going": True, "steps": (STEPS[0].model_copy(update={"in_hand": True}),)}, "has made nothing yet"),
        (
            {"going": True, "steps": (STEPS[0].model_copy(update={"in_hand": True, "made": ()}), STEPS[1])},
            "is in hand, and it is not the last step",
        ),
        ({"log": "log.md"}, "together with the heading"),
        ({"log_section": "The steps"}, "together with the heading"),
        ({"version": 2}, "version"),
        ({"surprise": 1}, "surprise"),
    ],
)
def test_a_run_that_does_not_hold_together_is_refused(changes: dict[str, Any], says: str) -> None:
    with pytest.raises(ValidationError, match=says):
        a_run(**changes)


def test_the_steps_make_a_tree_from_the_opening_down() -> None:
    assert [one.key for one in PLACED] == [(1, 1), (1, 2), (1, 3), (1, 4)]
    assert [one.step.n for one in rules.started_at(PLACED, OPENING)] == [1, 2]
    assert [one.step.n for one in rules.started_at(PLACED, "I-2")] == [3]
    assert rules.starts(PLACED) == ("I-2", "I-3")
    made = rules.maker(PLACED, "I-3")
    assert made is not None and made.key == (1, 3) and rules.maker(PLACED, "I-9") is None
    assert rules.line_to(PLACED, "I-4") == ("I-2", "I-3", "I-4") and rules.line_to(PLACED, "I-1") == ("I-1",)
    assert rules.furthest_line(PLACED) == ("I-2", "I-3", "I-4") and rules.furthest_line(()) == ()


def test_the_steps_of_two_runs_stand_in_the_order_they_were_taken() -> None:
    second = Exploration(
        version=1,
        run=2,
        on=a_run().on,
        steps=(Step(n=1, start="I-4", chain=(Link(technique=DRIFT),), made=("I-5",)),),
    )
    both = rules.steps_of([second, a_run()])
    assert [one.key for one in both] == [(1, 1), (1, 2), (1, 3), (1, 4), (2, 1)]
    assert rules.line_to(both, "I-5") == ("I-2", "I-3", "I-4", "I-5")


def test_the_collisions_of_some_domains_are_each_alone_and_each_pair() -> None:
    assert rules.collisions(["a", "b", "c"]) == (("a",), ("b",), ("c",), ("a", "b"), ("a", "c"), ("b", "c"))
    assert rules.collisions([]) == ()
    assert [one.step.n for one in rules.collided(PLACED, OPENING, ("clockwork",))] == [1]
    # A pair is the same collision in either order; weather alone was tried from I-2, not from the opening.
    assert [one.step.n for one in rules.collided(PLACED, OPENING, ("weather", "clockwork"))] == [2]
    assert rules.collided(PLACED, OPENING, ("weather",)) == ()
    assert [one.step.n for one in rules.collided(PLACED, "I-2", ("weather",))] == [3]


def test_a_step_is_found_again_by_its_start_its_techniques_and_its_domains() -> None:
    assert [one.step.n for one in rules.with_technique(PLACED, COLLIDE)] == [1, 2, 3]
    assert [one.step.n for one in rules.same_step(PLACED, OPENING, [TURN, COLLIDE], ["clockwork"])] == [1]
    assert rules.same_step(PLACED, OPENING, [COLLIDE], ["clockwork"]) == ()
    assert rules.same_step(PLACED, "I-2", [COLLIDE, TURN], ["clockwork"]) == ()
    assert STEPS[1].codes() == (COLLIDE, SWAP) and STEPS[1].codes(written_only=True) == (SWAP,)


def test_a_run_that_agrees_with_the_record_of_ideas_has_no_problem() -> None:
    assert rules.problems([a_run()], searched()) == []
    # A run the folder holds no record of is not judged: its ideas stand as the record of ideas has them.
    assert rules.problems([], searched()) == []


@pytest.mark.parametrize(
    ("at", "change", "says"),
    [
        (0, {"made": ("I-9",)}, "it made 'I-9', which the record of ideas does not hold"),
        (0, {"domains": ("clockwork", "tides")}, "it collides 'tides', which is not one of the record's"),
        (0, {"domains": ("weather",)}, "its domains are not those I-1 borrowed its pictures from"),
        (0, {"earlier": True}, "its domains are not those I-1 borrowed its pictures from"),
        (3, {"earlier": False}, "its domains are not those I-4 borrowed its pictures from"),
        (
            0,
            {"chain": (Link(technique=COLLIDE),)},
            "its written techniques are not those the record of ideas",
        ),
        (1, {"chain": (Link(technique=COLLIDE), Link(technique=SWAP))}, "its written techniques are not"),
        (0, {"made": ()}, "idea I-1: run 1 has a record, and no step of it made this idea"),
    ],
)
def test_where_a_run_and_the_record_of_ideas_differ_is_a_problem(
    at: int, change: dict[str, Any], says: str
) -> None:
    steps = list(STEPS)
    steps[at] = steps[at].model_copy(update=change)
    found = rules.problems([a_run(steps=tuple(steps))], searched())
    assert any(says in one for one in found), found


def test_an_idea_the_two_records_give_to_different_steps_and_a_run_kept_twice_are_problems() -> None:
    record = searched()
    moved = record.ideas[0].model_copy(update={"made_by": MadeBy(run=1, step=2)})
    found = rules.problems([a_run()], record.model_copy(update={"ideas": (moved, *record.ideas[1:])}))
    assert found == ["run 1, step 1: it made I-1, which the record of ideas gives to run 1, step 2"]
    assert "run 1 has more than one record" in rules.problems([a_run(), a_run()], record)
    # A start that no earlier step made: here the run that made I-4 is not among the records.
    later = Exploration(
        version=1, run=2, on=a_run().on, steps=(Step(n=1, start="I-4", chain=(Link(technique=DRIFT),)),)
    )
    assert rules.problems([later], None) == [
        "run 2, step 1: it starts from 'I-4', which no earlier step made"
    ]


def test_an_idea_with_a_picture_of_our_own_needs_a_step_that_says_it_borrowed_from_earlier_work() -> None:
    record = searched()
    fourth = record.ideas[3]
    assert fourth.frames == (Frame(picture="our own earlier count"),) and STEPS[3].earlier
    assert rules.problems([a_run()], record) == []


def test_what_a_log_tells_of_each_step_is_read_from_the_numbered_items_under_one_heading() -> None:
    log = (
        "# A log\n\n1. not a step\n\n## The steps\n\nSome words first.\n\n"
        "1. **Two Pictures** with clockwork.\n   Out: count by turning.\n2. Swap The Roles.\n\n"
        "## After\n\n3. not a step either\n"
    )
    assert rules.log_steps(log, "The steps") == {
        1: "Two Pictures with clockwork. Out: count by turning.",
        2: "Swap The Roles.",
    }
    assert rules.log_steps(log, "No such heading") == {}
    assert rules.log_steps("## The steps\n\nNo numbered item.\n", "The steps") == {}


def test_the_techniques_are_the_numbered_headings_of_the_manual_that_end_with_a_code() -> None:
    found = rules.techniques_of(MANUAL)
    assert [(one.code, one.name, one.level) for one in found] == [
        (TURN, "Turn It Over", "L1"),
        (PUSH, "Small Push", "L1"),
        (SWAP, "Swap The Roles", "L2"),
        (COLLIDE, "Two Pictures", "L3"),
        (DRIFT, "Slow Drift", "L3"),
    ]
    # A level is called what the manual heads the part its techniques are numbered under: "L1" alone
    # tells a reader nothing (a critic's point, 2027-01-01). A manual that heads no such part names none.
    assert [one.level_name for one in found] == [
        "The first level", "The first level", "The second level", "The third level", "The third level",
    ]  # fmt: skip
    (bare,) = rules.techniques_of("### 4.2.1 On Its Own (CEO-L4-01)\n")
    assert (bare.level, bare.level_name) == ("L4", "")
    assert rules.techniques_of("# A manual\n\n### A heading (CEO-L1-01)\n\nNo number before it.\n") == ()
    assert rules.code_of("CEO-L3-01 Two Pictures") == COLLIDE


def test_a_step_is_begun_then_written_and_then_the_run_rests() -> None:
    begun = rules.begun(going(), "I-4", [COLLIDE, DRIFT], ["weather"])
    step = rules.in_hand(begun)
    assert step is not None and (step.n, step.start, step.codes(), step.domains) == (
        5,
        "I-4",
        (COLLIDE, DRIFT),
        ("weather",),
    )
    assert begun.going and step.in_hand and step.made == () and all(link.written for link in step.chain)
    with pytest.raises(NotDone, match="step 5 of run 1 is in hand; it is written before another begins"):
        rules.begun(begun, OPENING, [TURN])
    with pytest.raises(NotDone, match="it is written before the run rests"):
        rules.rested(begun)
    done = rules.written_up(begun, ["I-5"])
    assert rules.in_hand(done) is None and done.steps[-1].made == ("I-5",) and done.going
    assert rules.written_up(begun, []).steps[-1].made == ()  # a step may make no idea
    with pytest.raises(NotDone, match="no step of run 1 is in hand"):
        rules.written_up(done, ["I-6"])
    rested = rules.rested(done)
    assert not rested.going and len(rested.steps) == 5
    # Every change gives the record as it would stand, and leaves the one it was handed as it was.
    assert len(going().steps) == 4 and rules.in_hand(going(IN_HAND)) == IN_HAND


def test_beginning_a_step_sets_a_run_that_rested_going_again() -> None:
    assert not a_run().going
    assert rules.begun(a_run(), OPENING, [TURN]).going


def test_a_run_is_named_on_the_desk_by_its_opening_and_its_number() -> None:
    assert rules.on_the_desk("tasks/widgets", 2) == "run:widgets/2" == rules.on_the_desk("widgets", 2)
