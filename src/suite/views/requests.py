"""A press that asks Claude for work: what a page offers, and how a request of that kind stands on the
owner's desk.

A request does nothing by being pressed. It is kept on the desk, goes to Claude when the owner sends what
they keep, and is carried out by Claude in the conversation; the page shows how it stands and the way to
take it back."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from suite.domain import desk
from suite.domain.desk import Kind, Named, Shown
from suite.views import notes


@dataclass(frozen=True)
class Offer:
    """Something a page lets the owner ask for."""

    about: Named  # the thing it is asked of
    what: Named  # what is asked
    says: str  # what pressing it leads to
    then: str = ""  # what happens after the press, in a line
    off: str = ""  # why it cannot be pressed now; empty when it can


@dataclass(frozen=True)
class Asked:
    """An offer as the page shows it, with a request of that kind that is in play."""

    about: str
    what: str
    label: str
    says: str
    then: str
    off: bool
    state: str = ""  # how the request stands: not sent, sent, read by Claude; empty when none is in play
    entry: str = ""  # its number on the desk, by which it is taken back
    reply: str = ""  # what Claude answered to the last one


def _of(offer: Offer, sheet: Sequence[Shown]) -> list[Shown]:
    return [
        one
        for one in sheet
        if one.entry.kind is Kind.REQUEST
        and one.entry.about.id == offer.about.id
        and one.entry.what is not None
        and one.entry.what.id == offer.what.id
        and one.entry.taken_back is None
    ]


def asked(offer: Offer, sheet: Sequence[Shown] | None) -> Asked:
    """An offer with how a request of its kind stands. One that Claude has answered is done: its answer
    shows, and the offer can be pressed again."""
    made = _of(offer, sheet or ())
    last = made[-1] if made else None
    in_play = last if last is not None and last.entry.reply is None else None
    answered = next((one for one in reversed(made) if one.entry.reply is not None), None)
    return Asked(
        about=offer.about.id,
        what=offer.what.id,
        label=offer.what.words,
        says=offer.off or offer.says,
        then="" if offer.off else offer.then,
        off=bool(offer.off) or sheet is None,
        state=notes.stands(in_play) if in_play else "",
        entry=in_play.entry.id if in_play else "",
        reply=answered.entry.reply.says if answered and answered.entry.reply else "",
    )


def press(offer: Offer) -> desk.Press:
    """What the owner's desk is handed when they press an offer."""
    return desk.Press(kind=Kind.REQUEST, about=offer.about, what=offer.what)
