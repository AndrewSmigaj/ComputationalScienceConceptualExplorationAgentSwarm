"""Guards: the key and the marks that carry a rule. Every trust word is explained; a stage fills its boxes."""

from __future__ import annotations

import pytest

from suite.domain.trust import Attack, InAWord
from suite.views import key, marks, opening
from suite.views.marks import Stage, Trust
from tests.opening import some_work


def test_every_word_for_how_a_statement_stands_is_in_the_key_strongest_first() -> None:
    made = key.key()
    assert [one.mark.word for one in made.trust] == [word.value for word in marks.TRUST_WORDS]
    assert {one.mark.word for one in made.trust} == {word.value for word in InAWord}
    assert all(one.holds for one in made.trust)
    assert len({one.mark.colour for one in made.trust}) == len(InAWord)


def test_a_trust_word_has_its_own_colour() -> None:
    assert marks.trust(InAWord.CITED) == Trust(word="cited", colour="cited")
    assert marks.trust(InAWord.PARTLY) == Trust(word="partly checked", colour="partly")


@pytest.mark.parametrize(
    ("word", "filled"),
    [
        ("not worked on", 0),
        ("no statement yet", 0),
        ("written as a statement", 1),
        ("a check passes", 2),
        ("looked at", 3),
        ("in a text", 4),
        ("on the hub", 5),
    ],
)
def test_a_stage_fills_one_box_more_than_the_stage_before_it(word: str, filled: int) -> None:
    mark = marks.stage(word)
    assert mark == Stage(word=word, filled=filled)
    assert mark.boxes == tuple(box < filled for box in range(5))


def test_an_idea_that_was_closed_has_no_boxes_and_a_word_that_names_no_stage_is_a_mistake() -> None:
    assert marks.stage("dead end") == Stage(word="dead end", dead=True)
    with pytest.raises(ValueError):
        marks.stage("nearly there")


def test_the_key_shows_a_stage_part_filled_the_two_empty_ones_and_a_closed_one() -> None:
    made = key.key()
    assert 0 < made.reached.filled < 5
    assert [one.filled for one in made.empty] == [0, 0]
    assert made.closed.dead
    assert made.stages == marks.STAGES[2:]


def test_trouble_is_explained_with_the_very_marks_the_pages_draw_and_only_what_is_wrong_is_red() -> None:
    made = key.key()
    drawn = (opening.A_POINT_IS_OPEN, opening.OUT_OF_DATE, opening.FAILS)
    assert len(made.troubles) == len(drawn)
    assert all(one.mark is mark for one, mark in zip(made.troubles, drawn, strict=True))
    # The marks are the ones a statement's row and a check's row carry, not copies of their words.
    open_ = some_work().trusts["C1"].model_copy(update={"attack": Attack.OPEN})
    assert opening.looked(open_) is opening.A_POINT_IS_OPEN
    assert [one.mark.kind for one in made.troubles] == [opening.BAD, opening.WAITS, opening.BAD]
    assert all(one.means and one.shows for one in made.troubles)
    assert made.mathematics == ()  # no opening's words until its readings hold some
    handed = key.Mathematics(
        opening="Gears", href="/openings/widgets/summary", words=(("A gear", "a wheel"),)
    )
    assert key.key([handed]).mathematics == (handed,)


def test_each_word_of_the_key_is_explained_once_and_a_domain_is_never_called_a_lens() -> None:
    words = [word for word, _ in key.WORDS]
    assert len(set(words)) == len(words)
    assert all(means and not means.endswith(".") for _, means in key.WORDS)
    assert "A domain" in words
    assert not [pair for pair in key.WORDS if "lens" in " ".join(pair).lower()]
