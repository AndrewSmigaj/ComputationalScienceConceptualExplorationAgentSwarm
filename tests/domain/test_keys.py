"""Guards: the answer key. An entry is sound or says all of what was planted; a key must fit its items."""

from __future__ import annotations

from typing import Any

import pytest
from pydantic import ValidationError

from suite.domain.claims import Step
from suite.domain.keys import Entry, Key, Mistake, mismatches
from suite.domain.shapes import Broken, read_as, written
from tests.support import a_claim, a_key, a_planted

TWO_STEPS = (Step(n=1, text="A widget of size 1 has one gear."), Step(n=2, text="Adding a part adds a gear."))
SOUND = Entry(item="C2", drawn_from="another made-up claim", rests_on="Proved in Lean.")


def planted(item: str = "C1", **changes: Any) -> Entry:
    return Entry(item=item, drawn_from="a made-up claim", planted=a_planted(**changes))


def test_an_entry_is_sound_or_says_what_was_planted_and_never_both() -> None:
    assert SOUND.sound and not planted().sound
    with pytest.raises(ValidationError, match="a sound item says what its soundness rests on"):
        Entry(item="C1", drawn_from="a made-up claim")
    with pytest.raises(ValidationError, match="an item with a planted mistake does not"):
        Entry(item="C1", drawn_from="a made-up claim", planted=a_planted(), rests_on="Proved in Lean.")


@pytest.mark.parametrize(
    ("changes", "said"),
    [
        ({"steps": ()}, "names its faulty steps"),
        ({"steps": (2, 1)}, "each once, in order"),
        ({"steps": (2, 2)}, "each once, in order"),
        ({"wrong": ""}, "says what is wrong"),
        ({"sound": ""}, "what the sound version says"),
        ({"check": ""}, "names the check that tells the two apart"),
        ({"kind": "a typo"}, "Input should be"),
    ],
)
def test_a_planted_mistake_that_leaves_something_out_is_refused(changes: dict[str, Any], said: str) -> None:
    with pytest.raises(ValidationError, match=said):
        a_planted(**changes)


def test_a_statement_that_says_more_than_its_evidence_covers_is_faulty_at_no_step() -> None:
    assert a_planted(kind=Mistake.SAYS_MORE, steps=()).steps == ()
    with pytest.raises(ValidationError, match="is faulty at no step"):
        a_planted(kind=Mistake.SAYS_MORE, steps=(2,))
    # It fits an item whose argument is not written out in steps at all.
    overstated = planted("C2", kind=Mistake.SAYS_MORE, steps=())
    items = (a_claim(proof=TWO_STEPS), a_claim(id="C2"))
    assert mismatches(a_key(planted(steps=(1, 2)), overstated), items) == ()


def test_a_key_is_read_back_as_written_and_a_field_it_does_not_know_is_refused() -> None:
    key = a_key(planted(kind=Mistake.MISSING_HYPOTHESIS, steps=(1, 2)), SOUND)
    assert read_as(Key, written(key), "lab/keys/key.json") == key
    with_a_stray = written(key).replace('"item": "C2"', '"item": "C2", "verdict": "sound"')
    with pytest.raises(Broken, match=r"lab/keys/key.json: entries.1.verdict: Extra inputs are not permitted"):
        read_as(Key, with_a_stray, "lab/keys/key.json")


def test_the_checks_of_a_key_are_those_its_planted_entries_name_each_once() -> None:
    key = a_key(planted(), planted("C3"), planted("C4", check="again"), SOUND)
    assert key.checks == ("again", "count")
    assert a_key(SOUND).checks == () and a_key(SOUND).elsewhere == ()


def test_a_check_another_claim_set_declares_is_not_one_of_the_keys_own() -> None:
    there = planted("C3", check="tally", declared_in="tasks/made-up")
    key = a_key(planted(), there, SOUND)
    assert key.checks == ("count",)
    assert key.elsewhere == (("C3", "tasks/made-up", "tally"),)


def test_a_key_that_fits_its_items_has_no_mismatches() -> None:
    items = (a_claim(proof=TWO_STEPS), a_claim(id="C2"))
    assert mismatches(a_key(planted(steps=(1, 2)), SOUND), items) == ()


@pytest.mark.parametrize(
    ("entries", "said"),
    [
        ((planted(),), "the key says nothing of 'C2'"),
        ((planted(), SOUND, SOUND), "the key speaks of 'C2' more than once"),
        ((planted(), SOUND, planted("C9")), "the key speaks of 'C9', which tasks/made-up does not hold"),
        ((planted(steps=(3,)), SOUND), "the key points at step 3 of C1, whose proof has 2 steps"),
        ((planted(steps=(0, 2)), SOUND), "the key points at step 0 of C1, whose proof has 2 steps"),
        ((planted("C2"), planted()), "the key points at step 2 of C2, whose proof has 0 steps"),
    ],
)
def test_each_way_a_key_does_not_fit_its_items_is_found_and_named(
    entries: tuple[Entry, ...], said: str
) -> None:
    items = (a_claim(proof=TWO_STEPS), a_claim(id="C2"))
    assert mismatches(a_key(*entries), items) == (said,)
