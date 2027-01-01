"""Guards: the desk's two sides. The owner keeps, sends, takes back; Claude reads and answers; never mixed."""

from __future__ import annotations

from datetime import timedelta

import pytest

from suite.domain.desk import Guarded, Kind, Stands
from suite.services import desk as service
from suite.services.desk import ClaudesDesk, OwnersDesk
from tests.support import NOON, Clock, MemoryDesk, a_press


def two_sides() -> tuple[OwnersDesk, ClaudesDesk, MemoryDesk]:
    store, clock = MemoryDesk(), Clock()
    return OwnersDesk(store, clock), ClaudesDesk(store, clock), store


def test_neither_side_can_do_the_other_s_part() -> None:
    # No command of Claude's can give the owner's word; no page can say Claude has read or answered.
    for owners_part in ("keep", "send", "take_back"):
        assert hasattr(OwnersDesk, owners_part) and not hasattr(ClaudesDesk, owners_part)
    for claudes_part in ("read", "answer"):
        assert hasattr(ClaudesDesk, claudes_part) and not hasattr(OwnersDesk, claudes_part)


def test_claude_is_shown_what_was_sent_or_stopped_and_only_the_number_of_the_rest() -> None:
    owner, claude, _ = two_sides()
    owner.keep(a_press())
    went = owner.send()
    owner.keep(a_press(Kind.NOTE, note="Not for Claude yet."))
    owner.keep(a_press(Kind.STOP))

    sheet = claude.read()

    assert [entry.id for entry in went] == ["d-1"]
    assert [(one.entry.id, one.new, one.holds, one.counts) for one in sheet.shown] == [
        ("d-1", True, False, True),
        ("d-3", True, True, False),
    ]
    assert sheet.unsent == 1
    assert all("Not for Claude yet." not in one.entry.note for one in sheet.shown)


def test_reading_is_picking_up_and_the_owner_sees_it() -> None:
    owner, claude, _ = two_sides()
    owner.keep(a_press())
    owner.send()

    claude.read()

    assert [one.stands for one in owner.sheet().shown] == [Stands.PICKED_UP]
    assert [one.new for one in claude.read().shown] == [False]  # read once, it is new no more

    owner.take_back("d-1")
    (again,) = claude.read().shown
    assert (again.new, again.stands, again.counts) == (True, Stands.TAKEN_BACK, False)


def test_the_owner_sees_what_is_kept_and_claude_s_answer() -> None:
    owner, claude, _ = two_sides()
    owner.keep(a_press())
    assert [one.stands for one in owner.sheet().shown] == [Stands.KEPT]

    owner.send()
    claude.read()
    answered = claude.answer("d-1", "Done: it is blue now.")

    (shown,) = owner.sheet().shown
    assert shown.stands is Stands.ANSWERED
    assert shown.entry == answered and shown.entry.reply is not None


@pytest.mark.parametrize("guards", list(Guarded))
def test_a_yes_to_one_of_the_three_counts_only_after_the_owner_wrote(guards: Guarded) -> None:
    owner, claude, store = two_sides()
    owner.keep(a_press(guards=guards))
    (sent,) = owner.send()

    (before,) = claude.read().shown
    assert (before.counts, before.waits) == (False, True)

    assert sent.sent is not None
    store.wrote_at = sent.sent + timedelta(seconds=1)
    (after,) = claude.read().shown
    assert (after.counts, after.waits) == (True, False)


def test_a_lifted_stop_on_a_post_holds_until_the_owner_wrote() -> None:
    owner, claude, store = two_sides()
    stop = owner.keep(a_press(Kind.STOP))
    owner.take_back(stop.id)

    (before,) = claude.read().shown
    assert (before.holds, before.waits, before.stands) == (True, True, Stands.TAKEN_BACK)

    store.wrote_at = NOON + timedelta(hours=1)
    (after,) = claude.read().shown
    assert (after.holds, after.waits) == (False, False)


def test_the_line_names_the_command_that_shows_the_desk() -> None:
    owner, _, store = two_sides()
    assert service.line(store.read(), "suite desk") == ""

    owner.keep(a_press(Kind.STOP))

    line = service.line(store.read(), "suite desk")
    assert line.startswith("The owner's desk: a stop is in force on ")
    assert line.endswith(" Read it with: suite desk\n")
