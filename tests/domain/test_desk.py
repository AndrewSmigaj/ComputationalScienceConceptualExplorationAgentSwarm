"""Guards: what a press counts for. A stop at once, the rest at Send, a guarded yes at the owner's message."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

import pytest
from pydantic import ValidationError

from suite.domain import desk
from suite.domain.desk import EMPTY, Desk, Entry, Guarded, Kind, Named, NotDone, Stands
from tests.support import NOON, a_press


def at(minutes: int) -> datetime:
    return NOON + timedelta(minutes=minutes)


def kept(*presses: Any) -> Desk:
    """A desk on which each press was made a minute after the one before, the first at noon."""
    on_desk = EMPTY
    for minute, press in enumerate(presses):
        on_desk, _ = desk.keep(on_desk, press, at(minute))
    return on_desk


def only(on_desk: Desk) -> Entry:
    (entry,) = on_desk.entries
    return entry


# ---------- the three rules of what a press counts for ----------


def test_a_stop_holds_from_the_press() -> None:
    on_desk, entry = desk.keep(EMPTY, a_press(Kind.STOP), NOON)

    # Nothing was sent and the owner has written nothing: it holds all the same.
    assert entry.sent == NOON
    assert desk.in_force(entry, None)
    assert desk.holding(on_desk, entry.about.id, None) == entry
    assert desk.news(entry)


@pytest.mark.parametrize("kind", [Kind.ANSWER, Kind.NOTE, Kind.REQUEST])
def test_everything_else_waits_for_send(kind: Kind) -> None:
    on_desk = kept(a_press(kind))
    entry = only(on_desk)

    assert desk.stands(entry) is Stands.KEPT
    assert not desk.counts(entry, at(30))
    assert not desk.news(entry)

    on_desk, went = desk.send(on_desk, at(1))

    assert went == on_desk.entries
    assert desk.stands(only(on_desk)) is Stands.SENT
    assert desk.counts(only(on_desk), None)
    assert desk.news(only(on_desk))


WROTE = [
    (None, False),  # the owner has written nothing
    (at(0), False),  # they wrote before the yes was sent
    (at(1), False),  # the same moment is not afterwards
    (at(2), True),  # they wrote after it
]


@pytest.mark.parametrize("guards", list(Guarded))
@pytest.mark.parametrize(("wrote", "counted"), WROTE)
def test_a_yes_to_one_of_the_three_waits_for_the_owners_message(
    guards: Guarded, wrote: datetime | None, counted: bool
) -> None:
    on_desk, _ = desk.send(kept(a_press(guards=guards)), at(1))
    entry = only(on_desk)

    assert desk.counts(entry, wrote) is counted
    assert desk.waits_for_word(entry, wrote) is not counted


@pytest.mark.parametrize(("wrote", "lifted"), WROTE)
def test_lifting_a_stop_on_one_of_the_three_is_such_a_yes(wrote: datetime | None, lifted: bool) -> None:
    on_desk = desk.take_back(kept(a_press(Kind.STOP, guards=Guarded.POST)), "d-1", at(1))
    entry = only(on_desk)

    assert desk.stands(entry) is Stands.TAKEN_BACK
    assert desk.in_force(entry, wrote) is not lifted
    assert (desk.holding(on_desk, entry.about.id, wrote) is None) is lifted


def test_a_stop_on_anything_else_is_lifted_at_once() -> None:
    on_desk = desk.take_back(kept(a_press(Kind.STOP, guards=None)), "d-1", at(1))

    assert not desk.in_force(only(on_desk), None)


def test_what_is_taken_back_counts_no_more() -> None:
    on_desk, _ = desk.send(kept(a_press()), at(1))
    on_desk, _ = desk.pick_up(on_desk, at(2))
    on_desk = desk.take_back(on_desk, "d-1", at(3))

    assert desk.stands(only(on_desk)) is Stands.TAKEN_BACK
    assert not desk.counts(only(on_desk), at(9))
    assert not desk.waits_for_word(only(on_desk), None)


# ---------- one place on the desk ----------


def test_an_unsent_answer_gives_way_to_a_new_one() -> None:
    on_desk = kept(a_press(what=Named(id="blue", words="Blue")), a_press(what=Named(id="red", words="Red")))

    entry = only(on_desk)
    assert (entry.id, entry.what) == ("d-2", Named(id="red", words="Red"))


def test_notes_stand_side_by_side() -> None:
    on_desk = kept(a_press(Kind.NOTE), a_press(Kind.NOTE, note="And this too."))

    assert [entry.note for entry in on_desk.entries] == ["Say this plainer.", "And this too."]


@pytest.mark.parametrize("read", [False, True])
def test_a_sent_answer_gives_way_when_the_new_one_is_sent(read: bool) -> None:
    on_desk, _ = desk.send(kept(a_press()), at(1))
    if read:
        on_desk, _ = desk.pick_up(on_desk, at(2))
    on_desk, _ = desk.keep(on_desk, a_press(what=Named(id="red", words="Red")), at(3))

    # Until Send the earlier answer is the one that counts.
    assert [entry.id for entry in on_desk.entries if desk.counts(entry, None)] == ["d-1"]

    on_desk, went = desk.send(on_desk, at(4))

    assert [entry.id for entry in went] == ["d-2"]
    assert [entry.id for entry in on_desk.entries if desk.counts(entry, None)] == ["d-2"]
    # What Claude had read stays, as taken back; what it had not read is gone.
    assert [(entry.id, desk.stands(entry)) for entry in on_desk.entries][:-1] == (
        [("d-1", Stands.TAKEN_BACK)] if read else []
    )


def test_a_new_stop_takes_the_place_of_the_one_before_it() -> None:
    hold = a_press(Kind.STOP, what=Named(id="hold", words="Hold it"))
    on_desk = kept(hold, a_press(Kind.STOP))
    first, second = on_desk.entries

    assert first.taken_back == second.kept
    assert desk.holding(on_desk, second.about.id, None) == second

    on_desk = desk.take_back(on_desk, "d-2", at(5))

    # Both held back a post, so the thing is free only once the owner has written after the lifting.
    assert desk.holding(on_desk, second.about.id, at(4)) is not None
    assert desk.holding(on_desk, second.about.id, at(6)) is None


def test_a_request_of_another_kind_on_the_same_thing_stands_beside_it() -> None:
    on_desk = kept(a_press(Kind.REQUEST), a_press(Kind.REQUEST, what=Named(id="stop", words="Set it aside")))

    assert [entry.id for entry in on_desk.entries] == ["d-1", "d-2"]


# ---------- taking back, reading, answering ----------


def test_taking_back_what_claude_was_never_shown_leaves_no_trace() -> None:
    unsent = desk.take_back(kept(a_press()), "d-1", at(1))
    sent, _ = desk.send(kept(a_press()), at(1))
    unread = desk.take_back(sent, "d-1", at(2))

    assert unsent.entries == unread.entries == ()
    # Its number is not given again.
    assert desk.keep(unsent, a_press(), at(3))[1].id == "d-2"


def test_taking_back_what_claude_has_read_is_told_to_claude() -> None:
    on_desk, _ = desk.send(kept(a_press()), at(1))
    on_desk, fresh = desk.pick_up(on_desk, at(2))
    assert fresh == ("d-1",)
    assert desk.pick_up(on_desk, at(3))[1] == ()

    on_desk = desk.take_back(on_desk, "d-1", at(4))

    assert desk.news(only(on_desk))
    assert desk.pick_up(on_desk, at(5))[1] == ("d-1",)


def test_reading_picks_up_what_was_sent_or_stopped_and_nothing_kept() -> None:
    on_desk, _ = desk.send(kept(a_press(), a_press(Kind.STOP)), at(2))
    on_desk, _ = desk.keep(on_desk, a_press(Kind.NOTE), at(3))

    on_desk, fresh = desk.pick_up(on_desk, at(4))

    assert fresh == ("d-1", "d-2")
    assert [desk.stands(entry) for entry in on_desk.entries] == [
        Stands.PICKED_UP,
        Stands.PICKED_UP,
        Stands.KEPT,
    ]


def test_claude_answers_only_what_it_was_shown() -> None:
    on_desk, _ = desk.send(kept(a_press()), at(1))
    with pytest.raises(NotDone, match="read the desk first"):
        desk.reply(on_desk, "d-1", "Done.", at(2))

    on_desk, _ = desk.pick_up(on_desk, at(2))
    with pytest.raises(NotDone, match="needs words"):
        desk.reply(on_desk, "d-1", "  ", at(3))
    on_desk = desk.reply(on_desk, "d-1", "Done: it is blue now.", at(3))

    entry = only(on_desk)
    assert desk.stands(entry) is Stands.ANSWERED
    assert entry.reply is not None and entry.reply.says == "Done: it is blue now."
    with pytest.raises(NotDone, match="Claude has answered d-1"):
        desk.take_back(on_desk, "d-1", at(4))


def test_a_stop_can_be_taken_back_however_far_claude_has_got_with_it() -> None:
    on_desk, _ = desk.pick_up(kept(a_press(Kind.STOP)), at(1))
    on_desk = desk.reply(on_desk, "d-1", "Seen: nothing was posted.", at(2))

    on_desk = desk.take_back(on_desk, "d-1", at(3))

    assert desk.stands(only(on_desk)) is Stands.TAKEN_BACK
    with pytest.raises(NotDone, match="already taken back"):
        desk.take_back(on_desk, "d-1", at(4))


def test_an_entry_that_is_not_there_is_refused() -> None:
    with pytest.raises(NotDone, match="no entry d-7"):
        desk.take_back(kept(a_press()), "d-7", at(1))
    with pytest.raises(NotDone, match="no entry d-7"):
        desk.reply(EMPTY, "d-7", "Done.", at(1))


# ---------- the one line for Claude ----------


def test_the_line_says_what_holds_and_what_claude_has_not_read() -> None:
    assert desk.told(EMPTY) == ""
    assert desk.told(kept(a_press(), a_press(Kind.NOTE))) == ""  # kept, not sent: nothing for Claude

    on_desk, _ = desk.send(kept(a_press(), a_press(Kind.NOTE), a_press(Kind.STOP)), at(3))
    line = desk.told(on_desk)
    assert "a stop is in force on the post of the note on widgets" in line
    assert "1 of the stops you have not read" in line
    assert "2 sent to you and not read" in line

    on_desk, _ = desk.pick_up(on_desk, at(4))
    # A stop that holds is said at every turn; what was read is not said again.
    assert desk.told(on_desk) == "The owner's desk: a stop is in force on the post of the note on widgets."

    on_desk = desk.take_back(on_desk, "d-3", at(5))
    assert desk.told(on_desk) == "The owner's desk: 1 taken back."


# ---------- the record ----------


def a_record(**changes: Any) -> dict[str, Any]:
    on_desk, _ = desk.send(kept(a_press()), at(1))
    return only(on_desk).model_dump() | changes


@pytest.mark.parametrize(
    ("changes", "said"),
    [
        ({"sent": None, "kind": Kind.STOP}, "a stop is in force from the press"),
        ({"sent": at(1), "kind": Kind.STOP}, "a stop is in force from the press"),
        ({"sent": None, "picked_up": at(2)}, "only what was sent"),
        ({"sent": None, "taken_back": at(2)}, "only what was sent"),
        ({"kept": at(2)}, "out of order"),
        ({"picked_up": at(0)}, "out of order"),
        ({"reply": {"at": at(3), "says": "Done."}}, "without having been picked up"),
        ({"what": None}, "what was chosen, asked or stopped is missing"),
        ({"kind": Kind.NOTE}, "a note is the owner's words"),
        ({"kind": Kind.NOTE, "what": None, "note": " "}, "a note is the owner's words"),
        ({"id": "7"}, "id"),
    ],
)
def test_an_entry_that_does_not_hold_together_is_refused(changes: dict[str, Any], said: str) -> None:
    with pytest.raises(ValidationError, match=said):
        Entry.model_validate(a_record(**changes))


def test_no_number_is_on_the_desk_twice_or_before_it_was_given() -> None:
    entry = Entry.model_validate(a_record())

    with pytest.raises(ValidationError, match="share a number"):
        Desk(version=1, next=5, entries=(entry, entry))
    with pytest.raises(ValidationError, match="not yet given out"):
        Desk(version=1, next=1, entries=(entry,))
