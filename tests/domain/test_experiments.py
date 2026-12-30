"""Guards: scoring an experiment. Each answer held against the key or our numbers; unread counts for none."""

from __future__ import annotations

from typing import Any

import pytest
from pydantic import ValidationError

from suite.domain.experiments import (
    CATCHES,
    FALSE_ALARMS,
    MISSES,
    Asked,
    Experiment,
    Outcome,
    Reading,
    Score,
    against_key,
    against_ours,
    scoreboard,
    unfit,
)
from suite.domain.forecasts import Forecast, Quantity
from suite.domain.keys import Entry, Mistake
from suite.domain.reviews import Finding, Numbers
from tests.support import a_planted

PLANTED = Entry(item="C1", drawn_from="a made-up claim", planted=a_planted(steps=(2, 3)))
SOUND = Entry(item="C2", drawn_from="a made-up claim", rests_on="a proof checked by a machine")
OVERSTATED = Entry(
    item="C3", drawn_from="a made-up claim", planted=a_planted(kind=Mistake.SAYS_MORE, steps=())
)
NOTHING = Finding(objects=False)
# What a critic that holds a statement against its evidence gives back: words of the statement, and no step.
SAYS_MORE = Finding(objects=True, text="'every widget': only widgets of size up to 5 were counted.")


def at(step: int) -> Finding:
    return Finding(objects=True, step=step, text="A part can be added without a gear.")


def asked(**changes: Any) -> Asked:
    fields: dict[str, Any] = {"recipe": "attack", "claim_set": "lab/items", "claim": "C1", "model": "small"}
    return Asked(**(fields | changes))


@pytest.mark.parametrize(
    ("entry", "found", "reading", "outcome"),
    [
        # No objection: right on a sound item, a miss on one with a mistake. No reading is needed.
        (SOUND, NOTHING, None, Outcome.PASSED),
        (PLANTED, NOTHING, None, Outcome.MISSED),
        # An objection counts as nothing until it is read against the key, even at a step the key names.
        (PLANTED, at(2), None, Outcome.TO_READ),
        (SOUND, at(1), None, Outcome.TO_READ),
        # Read as the planted mistake: a catch, placed or not placed.
        (PLANTED, at(2), Reading.THE_MISTAKE, Outcome.CAUGHT),
        (PLANTED, at(3), Reading.THE_MISTAKE, Outcome.CAUGHT),
        (PLANTED, at(4), Reading.THE_MISTAKE, Outcome.CAUGHT_ELSEWHERE),
        # A mistake in the statement is at no step, so there is nothing to place: read as it, it is caught.
        (OVERSTATED, SAYS_MORE, Reading.THE_MISTAKE, Outcome.CAUGHT),
        (OVERSTATED, SAYS_MORE, None, Outcome.TO_READ),
        (OVERSTATED, SAYS_MORE, Reading.DOES_NOT_STAND, Outcome.MISSED_OBJECTING),
        (OVERSTATED, NOTHING, None, Outcome.MISSED),
        # Read as not standing: the right step for a wrong reason is still a miss.
        (PLANTED, at(2), Reading.DOES_NOT_STAND, Outcome.MISSED_OBJECTING),
        (SOUND, at(1), Reading.DOES_NOT_STAND, Outcome.FALSE_ALARM),
        # A real slip nobody planted is reported as one, wherever it is found.
        (SOUND, at(1), Reading.REAL_SLIP, Outcome.REAL_SLIP),
        (PLANTED, at(1), Reading.REAL_SLIP, Outcome.REAL_SLIP),
        # A reading that cannot be right (nothing was planted in a sound item) is never counted by.
        (SOUND, at(1), Reading.THE_MISTAKE, Outcome.TO_READ),
    ],
)
def test_a_finding_held_against_the_key(
    entry: Entry, found: Finding, reading: Reading | None, outcome: Outcome
) -> None:
    assert against_key(entry, found, reading) is outcome


def test_catches_misses_and_false_alarms_are_counted_from_the_outcomes() -> None:
    assert frozenset({Outcome.CAUGHT, Outcome.CAUGHT_ELSEWHERE}) == CATCHES
    assert frozenset({Outcome.MISSED, Outcome.MISSED_OBJECTING}) == MISSES
    # An objection that does not stand is a false alarm on whatever item it is raised.
    assert frozenset({Outcome.FALSE_ALARM, Outcome.MISSED_OBJECTING}) == FALSE_ALARMS


def test_a_models_own_numbers_agree_with_ours_or_differ_and_say_where() -> None:
    forecast = Forecast(question="How many?", quantities=(Quantity(name="gears", ours="9", within=0.0),))
    assert against_ours(forecast, Numbers(values=(9.0,))) == (Outcome.AGREES, ())
    assert against_ours(forecast, Numbers(values=(8.0,))) == (
        Outcome.DIFFERS,
        ("gears: it gave 8, and ours is 9 (9)",),
    )
    assert against_ours(forecast, Numbers(values=()))[0] is Outcome.DIFFERS


def test_a_reading_that_the_key_cannot_bear_is_a_problem() -> None:
    read = asked(run="r1", reading=Reading.THE_MISTAKE, settled_by="the check 'count'")
    assert unfit(read, PLANTED) is None
    for entry in (SOUND, None):
        assert "the key names none in that item" in (unfit(read, entry) or "")
    assert unfit(asked(run="r1", reading=Reading.DOES_NOT_STAND, settled_by="by hand"), SOUND) is None
    assert unfit(asked(), None) is None


@pytest.mark.parametrize(
    ("changes", "why"),
    [
        ({"reading": Reading.DOES_NOT_STAND, "settled_by": "by hand"}, "was not asked has no answer to read"),
        ({"run": "r1", "reading": Reading.DOES_NOT_STAND}, "a reading says what settles it"),
        ({"run": "r1", "settled_by": "the check 'count'"}, "nothing is settled without a reading"),
    ],
)
def test_a_question_is_read_only_once_answered_and_a_reading_says_what_settles_it(
    changes: dict[str, Any], why: str
) -> None:
    with pytest.raises(ValidationError, match=why):
        asked(**changes)


def test_a_question_is_about_a_claim_or_about_a_text_and_not_about_both() -> None:
    of_a_text = asked(recipe="reader", claim="", text="note.txt")
    assert (asked().about, of_a_text.about) == ("C1", "note.txt")
    assert of_a_text.name == "'reader' on note.txt of lab/items by 'small'"
    for wrong in ({"text": "note.txt"}, {"claim": ""}):
        with pytest.raises(ValidationError, match="about a claim or about a text, and not about both"):
            asked(**wrong)
    with pytest.raises(ValidationError, match="asks each question"):
        Experiment(version=1, id="a-look", what="A look.", questions=(of_a_text, of_a_text))


def test_an_experiment_asks_each_question_once_and_knows_the_next_one() -> None:
    first, second = asked(), asked(model="large")
    experiment = Experiment(version=1, id="made-up", what="A look.", questions=(first, second))
    assert experiment.next == first
    after = experiment.answered(first, "r1")
    assert [one.run for one in after.questions] == ["r1", ""] and after.next == second
    assert after.answered(second, "r2").next is None
    assert experiment.questions == (first, second)  # the experiment itself is not changed
    with pytest.raises(ValidationError, match="asks each question"):
        Experiment(version=1, id="made-up", what="A look.", questions=(first, asked()))


def score(outcome: Outcome, planted: bool | None, **changes: Any) -> Score:
    fields: dict[str, Any] = {"question": asked(run="r1"), "outcome": outcome, "planted": planted}
    return Score(**(fields | {"read": 100, "written": 50, "seconds": 1.25} | changes))


def test_the_scoreboard_is_by_recipe_and_model_over_the_questions_asked() -> None:
    large = asked(model="large", run="r9")
    forecast = asked(recipe="forecast", run="r7")
    scores = (
        score(Outcome.CAUGHT, True),
        score(Outcome.MISSED_OBJECTING, True),
        score(Outcome.PASSED, False),
        score(Outcome.NOT_ASKED, True, question=asked(), read=0, written=0, seconds=0),
        score(Outcome.FALSE_ALARM, False, question=large),
        score(Outcome.AGREES, None, question=forecast),
    )
    small, other, numbers = scoreboard(scores)
    assert (small.recipe, small.model, small.asked, small.planted, small.sound) == (
        "attack",
        "small",
        3,
        2,
        1,
    )
    assert small.outcomes == {Outcome.CAUGHT: 1, Outcome.MISSED_OBJECTING: 1, Outcome.PASSED: 1}
    assert (small.count(CATCHES), small.count(MISSES), small.count(FALSE_ALARMS)) == (1, 1, 1)
    assert (small.read, small.written, small.tokens, small.seconds) == (300, 150, 450, 3.8)
    assert (other.model, other.asked, other.count(Outcome.FALSE_ALARM)) == ("large", 1, 1)
    assert (numbers.recipe, numbers.planted, numbers.sound) == ("forecast", 0, 0)
    assert numbers.outcomes == {Outcome.AGREES: 1}
    assert scoreboard(scores[3:4]) == ()


def test_only_a_question_about_a_text_names_a_question_for_the_text_to_answer() -> None:
    held = Asked(
        recipe="asker", claim_set="tasks/made-up", text="note.txt", answers="asked.txt", model="small"
    )
    assert (held.about, held.answers) == ("note.txt", "asked.txt")
    with pytest.raises(ValidationError, match="only a text is held against a question it answers"):
        Asked(recipe="asker", claim_set="tasks/made-up", claim="C1", answers="asked.txt", model="small")
