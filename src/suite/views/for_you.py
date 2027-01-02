"""The page For you: everything that waits for the owner's word, what they keep and have not sent, and what
they sent to Claude with how each stands.

The questions are Claude's wording (suite.domain.waiting). The owner's choices and notes lie on their desk.
A choice is kept by the press and waits there until Send. A choice that is a yes to a post, to an agent or
to a question to another model counts for Claude only from the owner's next message to it, and the page
says so where it applies. Nothing here acts: the page records, and Claude reads the desk."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from suite.domain import desk, waiting
from suite.domain.desk import Kind, Shown, Stands
from suite.domain.texts import TEXT_ON_DESK
from suite.domain.waiting import Ask, Decided, Waiting
from suite.views import notes, site
from suite.views.notes import Place
from suite.views.site import NOT_BUILT
from suite.views.wording import when

LEAD = (
    "Everything that needs your word, as one short question each. Choose, add a note if you like, and send "
    "them together. Open a question to see its choices; one press takes Claude’s pick for every question "
    "you have not answered."
)
NOT_ANSWERED = "not answered"
ANSWERED_NOT_SENT = "answered · not sent"
NOTE_ONLY = "a note only · not sent"
KEPT_NOT_SENT = "Kept on this computer. Nothing reaches Claude until you send it:"
SENT_ALREADY = "To change it, press another choice and send again."
DISAGREE = "✎ Disagree, or add a note"
SENDING = (
    "“Send to Claude” hands these over. Claude is told as its next turn begins, and writes each decision "
    "into the decision log. Sending posts nothing, starts no agent and asks no model."
)
NO_DESK = "These pages were started without your desk, so nothing can be kept or sent from here."
# A yes to one of the three, said where the owner would give it, and again in short where it is kept.
GUARDED = (
    "A yes to {what} counts only once you have written to Claude in the conversation after sending it, so "
    "it can never arrive while Claude works alone."
)
GUARDED_KEPT = "A yes to {what}: it counts from your next message to Claude after sending."


@dataclass(frozen=True)
class Choice:
    value: str
    label: str
    effect: str
    cost: str = ""  # what taking it costs, in a few words
    pick: bool = False  # Claude would take this one
    why: str = ""  # and why
    on: bool = False  # the owner's choice as it stands
    guarded: str = ""  # said when taking it is a yes to one of the three
    off: str = ""  # why it cannot be pressed as things stand; empty when it can


@dataclass(frozen=True)
class Card:
    """One question, with how the owner's answer to it stands."""

    id: str
    topic: str
    now: bool
    question: str
    about: str
    choices: tuple[Choice, ...]
    would_pick: str  # the label of Claude's pick, for the folded card
    chose: str  # the label of the owner's choice as it stands; empty when there is none
    state: str  # a few words at the card's corner
    answered: bool  # a choice of the owner's stands, sent or not
    unsent: bool  # something of the owner's on it is kept and not sent
    note: str  # what the note field holds: the note as it stands, of what is kept or else of what was sent
    foot: str
    reply: str  # what Claude answered to what was sent
    more: tuple[str, ...]
    items: tuple[str, ...] = ()  # what the owner put into the choice that stands, one line each


@dataclass(frozen=True)
class DecidedRow:
    id: str
    what: str
    why: str
    place: Place


@dataclass(frozen=True)
class LaterRow:
    what: str
    when: str
    so_far: str


@dataclass(frozen=True)
class ApprovedRow:
    """Something the owner said yes to that has not happened yet."""

    what: str
    href: str
    chip: str
    sub: str


@dataclass(frozen=True)
class Mine:
    """One thing the owner keeps and has not sent."""

    id: str
    head: str
    choice: str = ""
    note: str = ""
    is_note: bool = False
    guarded: str = ""


@dataclass(frozen=True)
class Sent:
    """One thing the owner sent or stopped, with how it stands."""

    id: str
    head: str
    what: str
    note: str
    mark: str  # how its state is drawn: sent, picked, answered, back, stop, waits
    state: str
    sub: str
    reply: str = ""
    can_take_back: bool = False
    href: str = ""  # where a stop is changed


@dataclass(frozen=True)
class ForYou:
    now: tuple[Card, ...]
    later: tuple[Card, ...]
    decided: tuple[DecidedRow, ...]
    parked: tuple[LaterRow, ...]
    approved: tuple[ApprovedRow, ...]
    mine: tuple[Mine, ...]
    sent: tuple[Sent, ...]
    unsent: int  # how many things are kept and not sent
    rest: int  # how many questions one press would answer with Claude's pick
    left_out: int  # how many that press leaves out, because Claude's pick there is a yes to one of the three
    desk: bool  # the pages were started with the owner's desk
    now_count: str  # how many of the questions asked for now still wait, as the bar counts them
    later_count: str  # the same for those for when they like
    trouble: str = ""  # what is wrong with the record of the questions, when it cannot be read
    lead: str = LEAD
    sending: str = SENDING
    no_desk: str = NO_DESK
    not_built: str = NOT_BUILT
    note_most: int = notes.NOTE_MOST
    kept_not_sent: str = KEPT_NOT_SENT


# ---------- what of the owner's lies on the desk about one question ----------


@dataclass(frozen=True)
class Held:
    unsent: Shown | None = None  # a choice kept and not sent
    note: Shown | None = None  # a note alone, kept and not sent
    standing: Shown | None = None  # the latest choice that was sent and not taken back


def held(ask: Ask, sheet: Sequence[Shown]) -> Held:
    about = waiting.on_the_desk(ask).id
    mine = [one for one in sheet if one.entry.about.id == about and one.entry.taken_back is None]
    answers = [one for one in mine if one.entry.kind is Kind.ANSWER]
    return Held(
        unsent=next((one for one in reversed(answers) if one.entry.sent is None), None),
        note=next(
            (one for one in reversed(mine) if one.entry.kind is Kind.NOTE and one.entry.sent is None), None
        ),
        standing=next((one for one in reversed(answers) if one.entry.sent is not None), None),
    )


def pressed(
    ask: Ask, has: Held, choice: str, note: str, items: Sequence[str] | None = None
) -> tuple[tuple[str, ...], desk.Press | None]:
    """What a press on a question's card does to the desk: the entries that give way, and what is kept.
    `choice` is the id of the choice pressed, or empty when the press keeps the note as it is: the note
    then goes with the choice that stands. A question holds one thing of the owner's that is not sent: a
    choice with its note, or a note alone. `items` is what the owner put into a choice of their own; when
    the press names none, the choice keeps those it has for as long as it stays the choice."""
    gone = [has.note.entry.id] if has.note else []
    words = note.strip()
    current = has.unsent or has.standing
    taken = choice or (current.entry.what.id if current and current.entry.what else "")
    option = ask.option(taken) if taken else None
    if option is None:
        # A note alone. A choice the question no longer has carries nothing.
        return tuple(gone), notes.press(waiting.on_the_desk(ask), words) if words else None
    if items is None:
        had = current.entry if current else None
        items = had.items if had is not None and had.what is not None and had.what.id == option.id else ()
    put = tuple(items)
    sent = has.standing.entry if has.standing else None
    same = (option.id, words, put)
    if sent is not None and sent.what is not None and (sent.what.id, sent.note, sent.items) == same:
        # Exactly this was sent already: nothing new is kept, and a change that was not sent goes.
        return (*gone, *([has.unsent.entry.id] if has.unsent else [])), None
    return tuple(gone), waiting.answer(ask, option, words, put)


# ---------- the cards ----------


def _guarded(guards: desk.Guarded | None) -> str:
    return GUARDED.format(what=guards.value) if guards else ""


def _state(has: Held) -> str:
    if has.unsent is not None:
        return ANSWERED_NOT_SENT
    if has.note is not None:
        return NOTE_ONLY
    return notes.stands(has.standing) if has.standing is not None else NOT_ANSWERED


def _foot(has: Held) -> str:
    if has.unsent is not None or has.note is not None:
        return KEPT_NOT_SENT
    if has.standing is None:
        return ""
    sent = has.standing.entry.sent or has.standing.entry.kept
    return f"Sent {when(sent)}. {SENT_ALREADY}"


def card(ask: Ask, sheet: Sequence[Shown]) -> Card:
    has = held(ask, sheet)
    stands = has.unsent or has.standing
    taken = stands.entry.what.id if stands and stands.entry.what else ""
    kept = has.unsent or has.note
    noted = kept or has.standing
    reply = has.standing.entry.reply if has.standing and has.unsent is None else None
    return Card(
        id=ask.id,
        topic=ask.topic,
        now=ask.now,
        question=ask.question,
        about=ask.about,
        choices=tuple(
            Choice(
                value=option.id,
                label=option.label,
                effect=option.effect,
                cost=option.cost,
                pick=option.id == ask.pick,
                why=ask.why if option.id == ask.pick else "",
                on=option.id == taken,
                guarded=_guarded(option.guards),
            )
            for option in ask.options
        ),
        would_pick=ask.picked.label,
        chose=stands.entry.what.words if stands and stands.entry.what else "",
        state=_state(has),
        answered=stands is not None,
        unsent=kept is not None,
        note=noted.entry.note if noted else "",
        foot=_foot(has),
        reply=reply.says if reply else "",
        more=ask.more,
        items=stands.entry.items if stands else (),
    )


def decided_place(decided: Decided) -> desk.Named:
    """Something Claude decided, as a place a note can be left at."""
    return desk.Named(id=f"{waiting.DECIDED}{decided.id}", words=f"Claude decided: {decided.what}")


# ---------- what is kept, and what was sent ----------


def _chosen(entry: desk.Entry) -> str:
    """The choice an entry holds, with what the owner put into it."""
    words = entry.what.words if entry.what else ""
    return f"{words}: {'; '.join(entry.items)}" if entry.items else words


def _mine(one: Shown) -> Mine:
    entry = one.entry
    if entry.kind is Kind.NOTE:
        return Mine(id=entry.id, head=f"Note on {entry.about.words}", note=entry.note, is_note=True)
    return Mine(
        id=entry.id,
        head=entry.about.words,
        choice=_chosen(entry),
        note=entry.note,
        guarded=GUARDED_KEPT.format(what=entry.guards.value) if entry.guards else "",
    )


def _where_changed(entry: desk.Entry) -> str:
    """The page a stop is changed on."""
    if entry.about.id.startswith(notes.RUN):
        name = entry.about.id.removeprefix(notes.RUN).rsplit("/", 1)[0]
        return site.opening_path(name, site.EXPLORATION.key) + "#going"
    if not entry.about.id.startswith(TEXT_ON_DESK):
        return ""
    claim_set_id = entry.about.id.removeprefix(TEXT_ON_DESK).rsplit("/", 1)[0]
    return site.opening_path(site.name_of(claim_set_id), site.TEXT.key) + "#your-word"


def _stop(one: Shown) -> Sent:
    entry = one.entry
    if entry.taken_back is None:
        mark, state = "stop", f"in force since {when(entry.kept)}"
    elif one.holds:
        mark, state = "waits", f"lifted {when(entry.taken_back)} · {notes.WAITS_FOR_YOUR_MESSAGE}"
    else:
        mark, state = "back", f"lifted {when(entry.taken_back)}"
    return Sent(
        id=entry.id,
        head=entry.what.words if entry.what else "",
        what=f"on {entry.about.words}",
        note=entry.note,
        mark=mark,
        state=state,
        sub=f"pressed {when(entry.kept)}",
        reply=entry.reply.says if entry.reply else "",
        href=_where_changed(entry),
    )


def sent_row(one: Shown) -> Sent:
    entry = one.entry
    if entry.kind is Kind.STOP:
        return _stop(one)
    head, what = {
        Kind.NOTE: (f"Note on {entry.about.words}", ""),
        Kind.REQUEST: (entry.what.words if entry.what else "", entry.about.words),
    }.get(entry.kind, (entry.about.words, f"→ {_chosen(entry)}" if entry.what else ""))
    mark = {
        Stands.SENT: "sent",
        Stands.PICKED_UP: "picked",
        Stands.ANSWERED: "answered",
        Stands.TAKEN_BACK: "back",
    }[one.stands]
    return Sent(
        id=entry.id,
        head=head,
        what=what,
        note=entry.note,
        mark=mark,
        state=notes.stands(one),
        sub=f"sent {when(entry.sent or entry.kept)}",
        reply=entry.reply.says if entry.reply else "",
        can_take_back=entry.taken_back is None and entry.reply is None,
    )


def open_counts(record: Waiting, sheet: Sequence[Shown]) -> tuple[int, int]:
    """How many questions still wait for the owner's word: those asked for now, and those for when they
    like. A question waits until a choice of theirs is sent and stands."""
    waits = [ask for ask in record.asks if held(ask, sheet).standing is None]
    now = sum(1 for ask in waits if ask.now)
    return now, len(waits) - now


def rest(record: Waiting, sheet: Sequence[Shown]) -> tuple[tuple[Ask, ...], int]:
    """The questions one press answers with Claude's pick: those with no choice of the owner's, sent or
    kept. And how many it leaves out because the pick there is a yes to one of the three: such a yes is
    given one at a time."""
    has = ((ask, held(ask, sheet)) for ask in record.asks)
    without = [ask for ask, mine in has if mine.unsent is None and mine.standing is None]
    taken = tuple(ask for ask in without if ask.picked.guards is None)
    return taken, len(without) - len(taken)


def for_you(
    record: Waiting,
    sheet: Sequence[Shown],
    approved: Sequence[ApprovedRow],
    with_desk: bool = True,
    trouble: str = "",
) -> ForYou:
    cards = tuple(card(ask, sheet) for ask in record.asks)
    asked_now = sum(1 for one in cards if one.now)
    wait_now, wait_later = open_counts(record, sheet)
    taken, left_out = rest(record, sheet)
    kept = tuple(_mine(one) for one in sheet if one.entry.sent is None)
    sent = (one for one in sheet if one.entry.sent is not None)
    gone = sorted(sent, key=lambda one: desk.number_of(one.entry), reverse=True)
    return ForYou(
        now=tuple(one for one in cards if one.now),
        later=tuple(one for one in cards if not one.now),
        decided=tuple(
            DecidedRow(
                id=one.id,
                what=one.what,
                why=one.why,
                place=notes.place(decided_place(one), DISAGREE, sheet),
            )
            for one in record.decided
        ),
        parked=tuple(LaterRow(what=one.what, when=one.when, so_far=one.so_far) for one in record.later),
        approved=tuple(approved),
        mine=kept,
        sent=tuple(sent_row(one) for one in gone),
        unsent=len(kept),
        rest=len(taken),
        left_out=left_out,
        desk=with_desk,
        now_count=_count(asked_now, wait_now),
        later_count=_count(len(cards) - asked_now, wait_later),
        trouble=trouble,
    )


def _count(shown: int, wait: int) -> str:
    """How many questions of a band still wait, counted as the bar counts them, and how many more the band
    goes on showing because their answer was sent. The bar and the page give one count this way."""
    return str(wait) if wait == shown else f"{wait} · {shown - wait} answered"
