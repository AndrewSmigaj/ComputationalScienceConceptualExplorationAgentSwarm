"""Guards: the record of a text on its way out. A yes, a look and a reading each name the exact text."""

from __future__ import annotations

from typing import Any

import pytest
from pydantic import ValidationError

from suite.domain.texts import (
    Line,
    Miscut,
    Point,
    Posted,
    Sentence,
    cut,
    exact,
    in_hand,
    mark_of,
    on_the_desk,
)
from tests.support import NOON
from tests.texts import FILE, LINES, MARK, POINTS, SENTENCES, WORDS, a_text


def test_one_changed_letter_changes_what_stands_for_the_text() -> None:
    assert mark_of(exact(f"\n{WORDS}\n\n")) == MARK  # the white space round a text is not part of it
    assert mark_of(WORDS.replace("3 gears", "4 gears")) != MARK
    assert mark_of(WORDS.replace("gears. [argued]", "gears.  [argued]")) != MARK


def test_the_lines_are_cut_from_the_text_itself() -> None:
    pieces = cut(a_text(), WORDS)
    assert "".join(piece.words for piece in pieces) == WORDS
    assert [(piece.n, piece.sentences) for piece in pieces] == [(1, (0,)), (2, (1,)), (3, (2,)), (4, (3,))]
    assert [piece.ends_part for piece in pieces] == [True, False, True, False]
    assert cut(a_text(lines=(), sentences=()), WORDS) == ()


@pytest.mark.parametrize(
    ("lines", "says"),
    [
        (
            (Line(begins="The widget", sentences=(0, 1, 2, 3)),),
            "the first line does not begin where the text",
        ),
        (
            (LINES[0], LINES[2], LINES[1], LINES[3]),
            "line 3: its first words are not in the text after line 2",
        ),
        ((*LINES[:3], Line(begins="Left out:", sentences=(3,))), "line 4: its first words are not in the"),
    ],
)
def test_lines_that_do_not_cut_the_text_as_it_stands_are_refused(lines: tuple[Line, ...], says: str) -> None:
    with pytest.raises(Miscut, match=says):
        cut(a_text(lines=lines), WORDS)


@pytest.mark.parametrize(
    ("changes", "says"),
    [
        ({"name": "The Answer"}, "small letters and digits"),
        ({"file": "../elsewhere/text.txt"}, "paths inside the opening's folder"),
        ({"file": "/etc/text.txt"}, "paths inside the opening's folder"),
        ({"sentences": (*SENTENCES, SENTENCES[0])}, "sentence 0 is there more than once"),
        ({"lines": (*LINES, Line(begins="And", sentences=(9,)))}, "a line names sentence 9, which is not"),
        ({"lines": LINES[:3]}, "sentence 3 stands on no line"),
        ({"points": (POINTS[1],)}, "the points are numbered 1, 2, 3"),
        ({"yes": None, "posted": Posted(at=NOON, id="f-1")}, "a text that was posted had the owner's yes"),
    ],
)
def test_a_record_that_does_not_hold_together_is_refused(changes: dict[str, Any], says: str) -> None:
    with pytest.raises(ValidationError, match=says):
        a_text(**changes)


def test_a_point_says_what_became_of_it() -> None:
    assert Point(n=1, point="Unclear.", looks=("reader",)).open
    assert not POINTS[0].open
    with pytest.raises(ValidationError, match="a tested point says what changed"):
        Point(n=1, point="Unclear.", looks=("reader",), tested="Read again.")
    with pytest.raises(ValidationError, match="says what the test came to"):
        Point(n=1, point="Unclear.", looks=("reader",), tested="Read again.", changed="Nothing.", stood=False)
    with pytest.raises(ValidationError, match="says what the test came to"):
        Point(
            n=1, point="Unclear.", looks=("reader",), tested="Read again.", changed="Nothing.", verdict="No"
        )


def test_a_sentence_asserts_when_it_carries_a_word() -> None:
    assert [sentence.asserts for sentence in SENTENCES] == [False, True, True, False]
    assert a_text().claims() == ("C1", "C2")
    with pytest.raises(ValidationError):
        Sentence(n=1, short="Bare", rests="")


def test_the_text_in_hand_is_the_last_one_neither_set_aside_nor_posted() -> None:
    going = a_text()
    aside = a_text(name="draft", set_aside="never approved")
    posted = a_text(name="sent", posted=Posted(at=NOON, id="f-1"))
    assert in_hand((aside, going, posted)) == going
    assert in_hand((going, a_text(name="newer"))) == a_text(name="newer")
    assert in_hand((aside, posted)) is None
    assert (going.brief, a_text(short="").brief) == ("The answer", "The answer on gears")


def test_the_last_look_of_a_kind_is_the_one_that_counts() -> None:
    first, second = a_text().looks
    again = first.model_copy(update={"run": "20260102-130000-critic-small"})
    text = a_text(looks=(first, second, again))
    assert text.last_look("reader") == again and text.last_look("asker") == second
    assert text.last_look("scope") is None


def test_the_desk_names_a_text_by_its_opening_and_its_name() -> None:
    named = on_the_desk("tasks/widgets", a_text())
    assert (named.id, named.words) == ("text:tasks/widgets/answer", "The answer on gears")
    assert a_text().file == FILE
