"""A note of the owner's: the places one can be left at, and how each note left there stands.

A place is a page, a line of a text, a statement, a step of its proof, an idea, a question, or something
Claude decided. Its name on the owner's desk says what kind it is, and the words beside it are what the
owner and Claude are both shown. A note is kept on the desk, outside the project's folder; nothing of it is
written here."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from suite.domain import desk
from suite.domain.desk import Kind, Named, Shown, Stands
from suite.domain.explorations import RUN_ON_DESK
from suite.views.wording import when

NOTE_MOST = 2000  # the most characters a note holds
PAGE, LINE = "page:", "line:"
# A statement of an opening, and one step of its proof.
STATEMENT, STEP = "statement:", "step:"
# What a request about the checks of an opening is kept under.
CHECKS = "checks:"
# One idea of an opening: a note on it, a request about where it stands, a stop.
IDEA = "idea:"
# One run of the search on an opening: a note on it while it is going, a pause, a stop.
RUN = RUN_ON_DESK
ON_THIS_PAGE = "✎ Note on this page"
ON_THIS_LINE = "✎ Note on this line"
WAITS_FOR_YOUR_MESSAGE = "counts from your next message to Claude"
KEPT_HERE = (
    "Kept on this computer, and listed on For you, ready to send with your answers. Nothing reaches Claude "
    "until you send it."
)


@dataclass(frozen=True)
class KeptNote:
    """One note as it stands."""

    id: str  # its number on the desk
    words: str
    state: str  # not sent, sent, read by Claude, answered
    reply: str = ""  # what Claude answered
    unsent: bool = False  # it can still be removed without a trace


@dataclass(frozen=True)
class Place:
    """Somewhere a note can be left, with the notes left there."""

    id: str
    words: str
    label: str  # what the press that opens the field says
    kept: tuple[KeptNote, ...] = ()


def of_page(key: str, label: str) -> Named:
    """One of the side bar's pages, as a place."""
    return Named(id=f"{PAGE}{key}", words=f"The page “{label}”")


def of_tab(opening: str, brief: str, tab: str, label: str) -> Named:
    """One page of an opening, as a place."""
    return Named(id=f"{PAGE}{opening}/{tab}", words=f"The page “{label}” of “{brief}”")


def of_line(opening: str, text: str, title: str, n: int) -> Named:
    """One line of a text on its way out, as a place."""
    return Named(id=f"{LINE}{opening}/{text}/{n}", words=f"“{title}”, line {n}")


def about_opening(about: str, opening: str, claim_set_id: str) -> bool:
    """Whether something on the desk is about one opening: a page of it, a line of its text, a statement,
    a step, its checks or its text. `about` is the name the desk keeps the thing under."""
    _, _, rest = about.partition(":")
    return rest == opening or rest.startswith((f"{opening}/", f"{claim_set_id}/"))


def stands(shown: Shown) -> str:
    """How an entry of the desk stands, in the few words every page uses."""
    entry = shown.entry
    words = {
        Stands.KEPT: "not sent",
        Stands.SENT: f"sent {when(entry.sent or entry.kept)}",
        Stands.PICKED_UP: f"read by Claude {when(entry.picked_up or entry.kept)}",
        Stands.ANSWERED: f"answered {when(entry.reply.at if entry.reply else entry.kept)}",
        Stands.TAKEN_BACK: f"taken back {when(entry.taken_back or entry.kept)}",
    }[shown.stands]
    return f"{words} · {WAITS_FOR_YOUR_MESSAGE}" if shown.waits and entry.kind is not Kind.STOP else words


def left_at(place_id: str, sheet: Sequence[Shown]) -> tuple[KeptNote, ...]:
    """The notes left at a place that the owner has not taken back, oldest first."""
    return tuple(
        KeptNote(
            id=one.entry.id,
            words=one.entry.note,
            state=stands(one),
            reply=one.entry.reply.says if one.entry.reply else "",
            unsent=one.entry.sent is None,
        )
        for one in sheet
        if one.entry.kind is Kind.NOTE and one.entry.about.id == place_id and one.entry.taken_back is None
    )


def place(named: Named, label: str, sheet: Sequence[Shown]) -> Place:
    return Place(id=named.id, words=named.words, label=label, kept=left_at(named.id, sheet))


def press(named: Named, words: str) -> desk.Press:
    """What the owner's desk is handed when they leave a note at a place."""
    return desk.Press(kind=Kind.NOTE, about=named, note=words.strip())


def unsent_words(sheet: Sequence[Shown]) -> str:
    """What the owner keeps and has not sent, counted in words: "2 answers, 3 notes". Empty when nothing."""
    kept = [one.entry for one in sheet if one.entry.sent is None]
    parts = []
    for kind, one, many in (
        (Kind.ANSWER, "answer", "answers"),
        (Kind.NOTE, "note", "notes"),
        (Kind.REQUEST, "request", "requests"),
    ):
        number = sum(1 for entry in kept if entry.kind is kind)
        if number:
            parts.append(f"{number} {one if number == 1 else many}")
    return ", ".join(parts)
