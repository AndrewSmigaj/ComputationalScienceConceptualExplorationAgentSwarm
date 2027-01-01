"""The owner's desk: what they keep, send, stop and take back on the pages, and how each entry stands.

A page records the owner's word here and does nothing else; acting on it stays with Claude, in the
conversation. What a press counts for (D30, choice 3):

- a press that stops something counts from the press;
- everything else waits until the owner presses Send;
- a yes to a post, to an agent or to a question to another model counts only once the owner has written to
  Claude after giving it, so it never arrives while Claude is working alone. Lifting a stop on one of the
  three is such a yes.

Everything here is a rule on values. The file is the store's, and the time of the owner's last message to
Claude is handed in."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from typing import Any, Literal, Self

from pydantic import AwareDatetime, Field, model_validator

from suite.domain.shapes import Record


class NotDone(Exception):
    """A change to the desk that is refused; the message says why."""


class Misplaced(Exception):
    """The desk would be kept where the owner's own words may not be."""


class Kind(StrEnum):
    ANSWER = "answer"  # a choice taken on a question, with or without a note
    NOTE = "note"  # the owner's words on a page, a line or a step
    REQUEST = "request"  # a press that asks Claude for work
    STOP = "stop"  # a press that stops something


class Guarded(StrEnum):
    """The three things a yes to which is the owner's alone to give, in the conversation."""

    POST = "a post"
    AGENT = "an agent"
    MODEL = "a question to another model"


class Stands(StrEnum):
    KEPT = "kept"
    SENT = "sent"
    PICKED_UP = "picked up"
    ANSWERED = "answered"
    TAKEN_BACK = "taken back"


class Named(Record):
    """A thing as the suite names it, and as the page said it to the owner."""

    id: str = Field(min_length=1)
    words: str = Field(min_length=1)


class Reply(Record):
    """What came of an entry, in Claude's words."""

    at: AwareDatetime
    says: str = Field(min_length=1)


class Press(Record):
    """What a page hands over when the owner presses: an entry before the desk has numbered and dated it."""

    kind: Kind
    # What it is about: a question, a place on a page, the thing a request or a stop is for.
    about: Named
    # The choice taken, or what is asked or stopped. A note has none.
    what: Named | None = None
    # What the owner put into a choice of their own, one line each.
    items: tuple[str, ...] = ()
    # The owner's own words.
    note: str = ""
    # Set when the entry gives a yes to one of the three, or is a stop that holds one back.
    guards: Guarded | None = None

    @model_validator(mode="after")
    def _whole(self) -> Self:
        if self.kind is Kind.NOTE:
            if self.what is not None or not self.note.strip():
                raise ValueError("a note is the owner's words on a place, and nothing else")
        elif self.what is None:
            raise ValueError(f"{self.kind.value}: what was chosen, asked or stopped is missing")
        return self


class Entry(Press):
    """A press on the desk, with the times of what has happened to it since."""

    id: str = Field(pattern=r"^d-[1-9][0-9]*$")
    kept: AwareDatetime
    sent: AwareDatetime | None = None
    picked_up: AwareDatetime | None = None
    reply: Reply | None = None
    taken_back: AwareDatetime | None = None

    @model_validator(mode="after")
    def _in_order(self) -> Self:
        if self.sent is None:
            if self.kind is Kind.STOP:
                raise ValueError(
                    f"{self.id}: a stop is in force from the press, so it is sent when it is kept"
                )
            if self.picked_up or self.reply or self.taken_back:
                raise ValueError(f"{self.id}: only what was sent can be picked up, answered or taken back")
            return self
        if self.kind is Kind.STOP and self.sent != self.kept:
            raise ValueError(f"{self.id}: a stop is in force from the press, so it is sent when it is kept")
        later = (self.picked_up, self.reply.at if self.reply else None, self.taken_back)
        if self.sent < self.kept or any(moment is not None and moment < self.sent for moment in later):
            raise ValueError(f"{self.id}: its times are out of order")
        if self.reply is not None and self.picked_up is None:
            raise ValueError(f"{self.id}: answered without having been picked up")
        return self


class Desk(Record):
    """Everything on the desk (desk.json, kept outside the project's folder)."""

    version: Literal[1]
    # The number the next entry gets. No number is given twice, also after an entry has gone.
    next: int = Field(default=1, ge=1)
    entries: tuple[Entry, ...] = ()

    @model_validator(mode="after")
    def _numbered(self) -> Self:
        numbers = [number_of(entry) for entry in self.entries]
        if len(set(numbers)) != len(numbers) or any(number >= self.next for number in numbers):
            raise ValueError("two entries share a number, or one has a number not yet given out")
        return self


EMPTY = Desk(version=1)


def number_of(entry: Entry) -> int:
    return int(entry.id.removeprefix("d-"))


# ---------- how an entry stands, and what it counts for ----------


def stands(entry: Entry) -> Stands:
    if entry.taken_back is not None:
        return Stands.TAKEN_BACK
    if entry.reply is not None:
        return Stands.ANSWERED
    if entry.picked_up is not None:
        return Stands.PICKED_UP
    return Stands.KEPT if entry.sent is None else Stands.SENT


def _written_since(wrote: datetime | None, moment: datetime) -> bool:
    return wrote is not None and wrote > moment


def waits_for_word(entry: Entry, wrote: datetime | None) -> bool:
    """Whether a yes to one of the three was given on a page and the owner has not written to Claude since.
    The yes is a guarded answer or request that was sent, or the lifting of a stop that held one back."""
    if entry.guards is None:
        return False
    given = entry.taken_back if entry.kind is Kind.STOP else entry.sent
    if given is None or (entry.kind is not Kind.STOP and entry.taken_back is not None):
        return False
    return not _written_since(wrote, given)


def in_force(entry: Entry, wrote: datetime | None) -> bool:
    """Whether a stop holds: from the press, until the owner takes it back. Where it holds back one of the
    three, the taking back is a yes, so the stop goes on holding until the owner has written to Claude."""
    if entry.kind is not Kind.STOP:
        return False
    return entry.taken_back is None or waits_for_word(entry, wrote)


def counts(entry: Entry, wrote: datetime | None) -> bool:
    """Whether Claude may act on an answer, a note or a request: it was sent, it was not taken back, and a
    yes to one of the three has been followed by a message of the owner's."""
    if entry.kind is Kind.STOP or entry.sent is None or entry.taken_back is not None:
        return False
    return not waits_for_word(entry, wrote)


def holding(desk: Desk, about: str, wrote: datetime | None) -> Entry | None:
    """The stop that holds the thing named `about`, the latest one when there are several; None when it is
    free to go on."""
    stops = [entry for entry in desk.entries if entry.about.id == about and in_force(entry, wrote)]
    return max(stops, key=number_of) if stops else None


def news(entry: Entry) -> bool:
    """Whether the entry holds something Claude has not been shown: it was sent or stopped and not picked
    up, or it was taken back after Claude picked it up."""
    if entry.sent is None:
        return False
    if entry.picked_up is None:
        return True
    return entry.taken_back is not None and entry.taken_back > entry.picked_up


def told(desk: Desk) -> str:
    """One line for Claude as a turn begins: every stop the owner has not taken back, and how much on the
    desk Claude has not been shown. Empty when there is neither."""
    fresh = [entry for entry in desk.entries if news(entry)]
    stops = [entry for entry in desk.entries if entry.kind is Kind.STOP and entry.taken_back is None]
    parts = [f"a stop is in force on {entry.about.words}" for entry in stops]
    sent = sum(1 for entry in fresh if entry.kind is not Kind.STOP and entry.taken_back is None)
    back = sum(1 for entry in fresh if entry.taken_back is not None)
    unread = sum(1 for entry in fresh if entry.kind is Kind.STOP and entry.taken_back is None)
    if unread:
        parts.append(f"{unread} of the stops you have not read")
    if sent:
        parts.append(f"{sent} sent to you and not read")
    if back:
        parts.append(f"{back} taken back")
    return "The owner's desk: " + "; ".join(parts) + "." if parts else ""


# ---------- the desk as one side is shown it ----------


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


def sheet(desk: Desk, wrote: datetime | None, fresh: tuple[str, ...] = (), with_unsent: bool = True) -> Sheet:
    """The desk as it stands. `fresh` names the entries that held something new at this reading; without
    `with_unsent` what the owner keeps and has not sent is counted and not shown."""
    shown = tuple(
        Shown(
            entry=entry,
            stands=stands(entry),
            new=entry.id in fresh,
            holds=in_force(entry, wrote),
            counts=counts(entry, wrote),
            waits=waits_for_word(entry, wrote),
        )
        for entry in desk.entries
        if with_unsent or entry.sent is not None
    )
    return Sheet(shown=shown, wrote=wrote, unsent=sum(1 for entry in desk.entries if entry.sent is None))


# ---------- what happens to the desk ----------


def slot(press: Press) -> str | None:
    """The one place on the desk an entry fills: a later entry in the same place takes the earlier one's.
    One answer a question, one stop a thing, one request of a kind a thing. A note fills none: any number
    stand side by side."""
    if press.kind is Kind.NOTE or press.what is None:
        return None
    if press.kind is Kind.REQUEST:
        return f"request {press.about.id} {press.what.id}"
    return f"{press.kind.value} {press.about.id}"


def _changed(entry: Entry, **changes: Any) -> Entry:
    return Entry.model_validate(entry.model_dump() | changes)


def _with(desk: Desk, entries: list[Entry]) -> Desk:
    return Desk(version=1, next=desk.next, entries=tuple(entries))


def _find(desk: Desk, entry_id: str) -> Entry:
    for entry in desk.entries:
        if entry.id == entry_id:
            return entry
    raise NotDone(f"there is no entry {entry_id} on the desk")


def _replaced(desk: Desk, new: Entry) -> Desk:
    return _with(desk, [new if entry.id == new.id else entry for entry in desk.entries])


def keep(desk: Desk, press: Press, now: datetime) -> tuple[Desk, Entry]:
    """The desk with what the owner just pressed on it, and the entry it became. A stop is in force from
    `now`; anything else is kept until Send. In its place on the desk an unsent entry gives way to the new
    one, and a stop gives way to a new stop on the same thing."""
    stop = press.kind is Kind.STOP
    entry = Entry.model_validate(
        press.model_dump() | {"id": f"d-{desk.next}", "kept": now, "sent": now if stop else None}
    )
    place = slot(press)
    others: list[Entry] = []
    for other in desk.entries:
        if place is None or slot(other) != place:
            others.append(other)
        elif stop:
            others.append(other if other.taken_back is not None else _changed(other, taken_back=now))
        elif other.sent is not None:
            others.append(other)  # what was sent stays until the new one is sent too
    return Desk(version=1, next=desk.next + 1, entries=(*others, entry)), entry


def send(desk: Desk, now: datetime) -> tuple[Desk, tuple[Entry, ...]]:
    """The desk after Send, and what went: everything kept becomes sent. An earlier entry in the same place
    that Claude has not answered gives way: not yet picked up it goes, picked up it shows as taken back."""
    going = {slot(entry) for entry in desk.entries if entry.sent is None} - {None}
    entries: list[Entry] = []
    gone: list[Entry] = []
    for entry in desk.entries:
        if entry.sent is None:
            gone.append(_changed(entry, sent=now))
            entries.append(gone[-1])
        elif slot(entry) in going and entry.taken_back is None and entry.reply is None:
            if entry.picked_up is not None:
                entries.append(_changed(entry, taken_back=now))
        else:
            entries.append(entry)
    return _with(desk, entries), tuple(gone)


def take_back(desk: Desk, entry_id: str, now: datetime) -> Desk:
    """The desk after the owner took an entry back. What Claude was never shown goes as if it had not been
    written; what it has picked up stays and shows as taken back, so that Claude is told. A stop always
    stays, so the record says what was held and until when."""
    entry = _find(desk, entry_id)
    if entry.taken_back is not None:
        raise NotDone(f"{entry_id} is already taken back")
    if entry.kind is Kind.STOP:
        return _replaced(desk, _changed(entry, taken_back=now))
    if entry.reply is not None:
        raise NotDone(f"Claude has answered {entry_id}, so it cannot be taken back")
    if entry.picked_up is None:
        return _with(desk, [other for other in desk.entries if other.id != entry_id])
    return _replaced(desk, _changed(entry, taken_back=now))


def pick_up(desk: Desk, now: datetime) -> tuple[Desk, tuple[str, ...]]:
    """The desk after Claude was shown it, and the numbers of the entries that held something new: each of
    those is picked up at `now`. Being shown and being picked up are one step, so nothing Claude has read
    can go from the desk without a trace."""
    fresh = tuple(entry.id for entry in desk.entries if news(entry))
    entries = [_changed(entry, picked_up=now) if entry.id in fresh else entry for entry in desk.entries]
    return _with(desk, entries), fresh


def reply(desk: Desk, entry_id: str, says: str, now: datetime) -> Desk:
    """The desk with Claude's answer to an entry; a later answer takes the earlier one's place."""
    entry = _find(desk, entry_id)
    if entry.picked_up is None:
        raise NotDone(f"{entry_id} has not been picked up: read the desk first")
    if not says.strip():
        raise NotDone("an answer needs words")
    return _replaced(desk, _changed(entry, reply=Reply(at=now, says=says.strip())))
