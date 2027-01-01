"""Guards: the owner's notes. Where one can be left, how each stands in words, and what is counted unsent."""

from __future__ import annotations

from suite.domain.desk import Guarded, Kind, Named
from suite.views import notes
from tests.support import ADesk, a_press

HERE = notes.of_page("key", "Marks and words")


def test_a_place_is_named_by_its_kind_and_said_in_words_both_sides_can_read() -> None:
    assert Named(id="page:key", words="The page “Marks and words”") == HERE
    assert notes.of_tab("widgets", "Gears", "text", "Text") == Named(
        id="page:widgets/text", words="The page “Text” of “Gears”"
    )
    assert notes.of_line("widgets", "answer", "The answer on gears", 4) == Named(
        id="line:widgets/answer/4", words="“The answer on gears”, line 4"
    )


def test_a_note_is_kept_without_the_space_round_it() -> None:
    press = notes.press(HERE, "  Say this plainer.\n")
    assert (press.kind, press.about, press.note, press.what) == (Kind.NOTE, HERE, "Say this plainer.", None)


def test_each_note_left_at_a_place_says_how_it_stands() -> None:
    desk = ADesk()
    first = desk.keep(notes.press(HERE, "First."))  # 12:01
    desk.send()  # 12:02
    desk.read()  # 12:03
    desk.answer(first.id, "Done.")  # 12:04
    second = desk.keep(notes.press(HERE, "Second."))  # 12:05
    desk.send()  # 12:06
    third = desk.keep(notes.press(HERE, "Third."))
    desk.keep(notes.press(notes.of_page("for-you", "For you"), "Elsewhere."))
    desk.keep(a_press())  # an answer, not a note
    assert notes.left_at(HERE.id, desk.shown) == (
        notes.KeptNote(id=first.id, words="First.", state="answered 2 Jan, 12:04", reply="Done."),
        notes.KeptNote(id=second.id, words="Second.", state="sent 2 Jan, 12:06"),
        notes.KeptNote(id=third.id, words="Third.", state="not sent", unsent=True),
    )
    place = notes.place(HERE, notes.ON_THIS_PAGE, desk.shown)
    assert (place.id, place.words, place.label, len(place.kept)) == (
        HERE.id,
        HERE.words,
        "✎ Note on this page",
        3,
    )


def test_a_note_taken_back_is_no_longer_shown_at_its_place() -> None:
    desk = ADesk()
    note = desk.keep(notes.press(HERE, "Never mind."))
    desk.send()
    desk.read()
    desk.take_back(note.id)  # Claude has read it, so it stays on the desk, as taken back
    assert [one.stands.value for one in desk.shown] == ["taken back"]
    assert notes.left_at(HERE.id, desk.shown) == ()


def test_a_yes_to_one_of_the_three_says_that_it_waits_for_the_owners_message() -> None:
    desk = ADesk()
    desk.keep(a_press(guards=Guarded.AGENT))
    desk.send()  # 12:02
    (yes,) = desk.shown
    assert notes.stands(yes) == "sent 2 Jan, 12:02 · counts from your next message to Claude"
    desk.read()  # 12:03
    (yes,) = desk.shown
    assert notes.stands(yes) == "read by Claude 2 Jan, 12:03 · counts from your next message to Claude"
    desk.writes()
    (yes,) = desk.shown
    assert notes.stands(yes) == "read by Claude 2 Jan, 12:03"


def test_what_is_kept_and_not_sent_is_counted_in_words() -> None:
    desk = ADesk()
    assert notes.unsent_words(desk.shown) == ""
    desk.keep(a_press(Kind.NOTE))
    assert notes.unsent_words(desk.shown) == "1 note"
    desk.keep(a_press())
    desk.keep(a_press(about=Named(id="q-size", words="Which size?")))
    desk.keep(a_press(Kind.REQUEST))
    desk.keep(a_press(Kind.STOP))  # a stop is recorded at once, so it is never "not sent"
    assert notes.unsent_words(desk.shown) == "2 answers, 1 note, 1 request"
    desk.send()
    assert notes.unsent_words(desk.shown) == ""
