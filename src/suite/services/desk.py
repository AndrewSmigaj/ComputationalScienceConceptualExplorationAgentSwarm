"""The two sides of the owner's desk.

The owner's side is what a page is handed: it keeps a press, sends what is kept, and takes an entry back.
Claude's side is what the command line is handed: it is shown what was sent or stopped, and answers. Neither
side can do the other's part, so no command of Claude's can give the owner's word, and no page can say that
Claude has read or answered."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime

from suite.domain import desk
from suite.domain.desk import Desk, Entry, Press, Stands
from suite.ports import DeskStore


def line(on_desk: Desk, read_with: str) -> str:
    """What Claude is handed as a turn begins: the desk in one line and the command that shows it; empty
    when nothing on the desk is new and no stop holds."""
    said = desk.told(on_desk)
    return f"{said} Read it with: {read_with}\n" if said else ""


@dataclass(frozen=True)
class Shown:
    """One entry as it stands now."""

    entry: Entry
    stands: Stands
    # It held something Claude had not been shown before this reading.
    new: bool
    # A stop that holds.
    holds: bool
    # An answer, a note or a request that Claude may act on.
    counts: bool
    # A yes to one of the three that waits for the owner's own message to Claude.
    waits: bool


@dataclass(frozen=True)
class Sheet:
    """The desk as one side sees it."""

    shown: tuple[Shown, ...]
    # When the owner last wrote to Claude in the conversation, as far as the suite is told.
    wrote: datetime | None
    # How many entries the owner keeps and has not sent. Claude is shown the number and nothing of them.
    unsent: int


def _sheet(on_desk: Desk, wrote: datetime | None, fresh: tuple[str, ...], with_unsent: bool) -> Sheet:
    shown = tuple(
        Shown(
            entry=entry,
            stands=desk.stands(entry),
            new=entry.id in fresh,
            holds=desk.in_force(entry, wrote),
            counts=desk.counts(entry, wrote),
            waits=desk.waits_for_word(entry, wrote),
        )
        for entry in on_desk.entries
        if with_unsent or entry.sent is not None
    )
    return Sheet(shown=shown, wrote=wrote, unsent=sum(1 for entry in on_desk.entries if entry.sent is None))


class OwnersDesk:
    """What a page can do with the desk, in the owner's name."""

    def __init__(self, store: DeskStore, now: Callable[[], datetime]) -> None:
        self.store, self.now = store, now

    def sheet(self) -> Sheet:
        """Everything on the desk, what is kept and not sent included."""
        return _sheet(self.store.read(), self.store.wrote(), (), with_unsent=True)

    def keep(self, press: Press) -> Entry:
        """Put a press on the desk. A stop holds from this moment; anything else waits for Send."""
        return self.store.change(lambda on_desk: desk.keep(on_desk, press, self.now()))

    def send(self) -> tuple[Entry, ...]:
        """Send everything kept, and say what went."""
        return self.store.change(lambda on_desk: desk.send(on_desk, self.now()))

    def take_back(self, entry_id: str) -> None:
        self.store.change(lambda on_desk: (desk.take_back(on_desk, entry_id, self.now()), None))


class ClaudesDesk:
    """What Claude can do with the desk, from the command line."""

    def __init__(self, store: DeskStore, now: Callable[[], datetime]) -> None:
        self.store, self.now = store, now

    def read(self) -> Sheet:
        """Show Claude what was sent or stopped, and mark what is new as picked up, in one step."""
        on_desk, fresh = self.store.change(lambda before: self._picked_up(before))
        return _sheet(on_desk, self.store.wrote(), fresh, with_unsent=False)

    def _picked_up(self, before: Desk) -> tuple[Desk, tuple[Desk, tuple[str, ...]]]:
        after, fresh = desk.pick_up(before, self.now())
        return after, (after, fresh)

    def answer(self, entry_id: str, says: str) -> Entry:
        """Write what came of an entry; the owner sees it beside the entry."""

        def answered(before: Desk) -> tuple[Desk, Entry]:
            after = desk.reply(before, entry_id, says, self.now())
            return after, next(entry for entry in after.entries if entry.id == entry_id)

        return self.store.change(answered)
