"""The Summary page of an opening: where it stands, in Claude's plain words and in what the records show.

The stages from picking the question to the hub, what happens next, what happened lately, the counts that
lead to the other pages, the hub's question word for word, and what the owner has asked for on it."""

from __future__ import annotations

from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date, datetime, time

from suite.domain import desk
from suite.domain.asking import Role
from suite.domain.checks import LeanCheck
from suite.domain.readings import Plain, of_opening
from suite.domain.ready import CONDITIONS, How, TextNow
from suite.domain.reviews import Review
from suite.domain.texts import Text, mark_of
from suite.views import exploration as exploration_view
from suite.views import ideas as ideas_view
from suite.views import notes, site
from suite.views import text as text_view
from suite.views.evidence import Tile
from suite.views.for_you import Sent, sent_row
from suite.views.opening import EARLIER_WORDING, OK, Bar, Ref, Work, bar, check_mark
from suite.views.site import NOT_BUILT
from suite.views.wording import day, first_and_rest, n_of, when

HEAD = "Where this opening stands"
NO_LINE = "Claude has written no plain-words line on where this opening stands."
NOT_RECORDED = "not recorded"
DONE, NOW, HOLD, NOT_YET = "done", "now", "hold", ""
A_RUN_GOES = "A run is going: it can be paused or stopped on that page."
LATELY_MOST = 6
TOP_MOST = 3  # how many ideas to work on next the page names
WHEN_THE_HUB_IS_BACK = (
    "When the hub is back, Claude reads its question once more. Unchanged: Claude posts this exact text "
    "and tells you. Changed: nothing is posted, and Claude reports. Claude looks at the hub once at the "
    "start of a working session, never in a loop."
)
REQUESTS = (
    "Every press on these pages that asks Claude for something, and every note, is listed here once you "
    "have sent it, so a press never has to be chased in the conversation. Claude reads what you sent at "
    "the start of its next turn."
)


@dataclass(frozen=True)
class Stage:
    state: str  # done, now (in hand), hold (it waits), or empty (not reached)
    name: str
    small: str


@dataclass(frozen=True)
class Part:
    """A run of words; with an address it is a link."""

    words: str
    href: str = ""


@dataclass(frozen=True)
class Event:
    when: str
    parts: tuple[Part, ...]


@dataclass(frozen=True)
class Next:
    label: str  # Waiting; Yours, now; Claude works
    whose: str  # how the one it waits for is drawn: hub, you or claude
    whose_words: str
    head: str
    link: Part | None
    subs: tuple[str, ...]
    href: str = ""  # where the head itself leads, when it is the thing to do
    after: str = ""  # said in the same line, after the head


@dataclass(frozen=True)
class TopRow:
    """An idea to work on next: its place, its name, and why it stands there, in a line."""

    place: int
    ref: Ref
    why: str


@dataclass(frozen=True)
class Top:
    """The first of the ideas to work on, in order, with the way to all of them."""

    rows: tuple[TopRow, ...]
    of: str
    all: Part


@dataclass(frozen=True)
class Asks:
    """The question on the hub that the text answers."""

    reading: text_view.Said | None
    words: str  # another account's words, shown as text only


@dataclass(frozen=True)
class SummaryPage:
    line: Plain | None
    trust: str  # how far to trust what was found, worked out from the records
    stages: tuple[Stage, ...]
    next: tuple[Next, ...]
    lately: tuple[Event, ...]
    ideas: Tile | None
    top: Top | None
    statements: Tile
    bar: Bar
    checks: Tile
    feedback: Tile
    asks: Asks | None
    requests: tuple[Sent, ...]
    kept: int  # how much about this opening is kept and not sent
    desk: bool  # the pages were started with the owner's desk
    text_href: str
    trouble: tuple[str, ...] = ()
    head: str = HEAD
    no_line: str = NO_LINE
    earlier_wording: str = EARLIER_WORDING
    not_built: str = NOT_BUILT
    about_requests: str = REQUESTS
    yours_href: str = site.YOURS


def _s(number: int, one: str, many: str = "") -> str:
    return f"{number} {one if number == 1 else many or one + 's'}"


def _tab(work: Work, tab: site.Tab, anchor: str = "") -> str:
    return site.opening_path(work.name, tab.key) + anchor


def _last_posted(work: Work) -> TextNow | None:
    return next((one for one in reversed(work.texts) if one.text.posted is not None), None)


def _holding(work: Work) -> int:
    return sum(1 for one in work.claim_set.checks if check_mark(work.standings.get(one.id)).kind == OK)


def text_stages(work: Work) -> tuple[Stage, Stage]:
    """The last two stages: the text, and the hub."""
    current, posted = work.current, _last_posted(work)
    if current is None:
        if posted is None or posted.text.posted is None or posted.text.yes is None:
            return Stage(NOT_YET, "Text", "none yet"), Stage(NOT_YET, "On the hub", "nothing is posted")
        return (
            Stage(DONE, "Text", f"your yes, {day(posted.text.yes.at)}"),
            Stage(DONE, "On the hub", f"posted {day(posted.text.posted.at)}"),
        )
    yes, how = current.text.yes, current.ready.how
    said = f"your yes, {day(yes.at)}" if yes else ""
    if how is How.WAITS_FOR_HUB:
        return Stage(DONE, "Text", said), Stage(HOLD, "On the hub", "waits: the hub is off")
    if how is How.MAY_GO:
        return Stage(DONE, "Text", said), Stage(NOW, "On the hub", "ready to go")
    if how is How.NOT_READY:
        met = f"{current.ready.met} of {CONDITIONS} conditions met"
        return Stage(DONE, "Text", said), Stage(HOLD, "On the hub", f"waits: {met}")
    waits = {
        How.NO_YES: "waits for your yes",
        How.YES_ENDED: "changed since your yes",
        How.TAKEN_BACK: "your yes does not stand",
        How.ON_HOLD: "your yes is on hold",
        How.STANDS_AGAIN: "your yes counts from your next message",
    }.get(how, text_view.in_short(current))
    return Stage(HOLD, "Text", waits), Stage(NOT_YET, "On the hub", "nothing is posted")


def _stages(work: Work) -> tuple[Stage, ...]:
    held, opening = work.claim_set, work.claim_set.opening
    chosen, read = (opening.chosen, opening.read) if opening else ("", "")
    ideas, checks, reviews = held.ideas, held.checks, held.reviews
    holding = _holding(work)
    text, hub = text_stages(work)
    return (
        Stage(DONE if chosen else NOT_YET, "Chosen", chosen or NOT_RECORDED),
        Stage(DONE if read else NOT_YET, "Read", read or NOT_RECORDED),
        _explored(work),
        Stage(DONE, "Ideas ranked", _s(len(ideas.ideas), "idea"))
        if ideas
        else Stage(NOT_YET, "Ideas ranked", "none yet"),
        Stage(
            (DONE if holding == len(checks) else NOW) if checks else NOT_YET,
            "Checked",
            f"{holding} of {len(checks)} {'check passes' if len(checks) == 1 else 'checks pass'}"
            if checks
            else "no check yet",
        ),
        Stage(DONE, "Looked at", f"{_s(len(reviews), 'look')} by other models")
        if reviews
        else Stage(NOT_YET, "Looked at", "not yet"),
        text,
        hub,
    )


def _explored(work: Work) -> Stage:
    """How far the search went: the domains it had and the steps it took, where its runs are recorded."""
    ideas, steps = work.claim_set.ideas, work.search
    if ideas is None:
        return Stage(NOT_YET, "Explored", "no run yet")
    if not steps:
        return Stage(DONE, "Explored", ideas_view.runs(ideas))
    going = any(one.going for one in work.claim_set.explorations)
    words = f"{n_of(len(ideas.domains), 'domain')}, {n_of(len(steps), 'step')}"
    return Stage(NOW if going else DONE, "Explored", words)


def _tried_next(work: Work) -> tuple[Next, ...]:
    """The owner's own question on the search, which nobody is asking: what is tried next."""
    if not work.claim_set.explorations:
        return ()
    going = exploration_view.going(work)
    steps = exploration_view.chosen(work)
    sub = A_RUN_GOES if going else exploration_view.NOTHING_RUNS
    chose = f"You chose {n_of(len(steps), 'step')} of your own." if steps else ""
    href = f"{_tab(work, site.EXPLORATION)}#tried-next"
    head = "What is tried next in the search"
    return (Next("Yours, any time", "you", "you choose", head, None, (sub, chose), href=href),)


def _after(work: Work, short: ideas_view.Short | None, first: bool) -> tuple[Next, ...]:
    """What Claude works on once nothing else is in hand: the ideas, from the top of the order."""
    if short is None or not short.work:
        return ()
    going = next((one for one in work.claim_set.explorations if one.going), None)
    after = f"Run {going.run} of the search is going." if going else "Nothing is running on them now."
    top = short.work[0].ref
    sub = (
        f"When work comes back to this opening, Claude starts with {top.number} “{top.name}”, unless you "
        "change the order."
    )
    head = "The ideas, from the top of the list below."
    label = "Next" if first else "After that"
    return (Next(label, "claude", "Claude works", head, None, (sub,), after=after),)


def _next(work: Work) -> tuple[Next, ...]:
    current = work.current
    if current is None:
        return ()
    link = Part(current.text.title, _tab(work, site.TEXT))
    yes, how = current.text.yes, current.ready.how
    said = f"You said yes to this exact text on {when(yes.at)}." if yes else ""
    holds = text_view.WHAT_HOLDS.get(how, "")
    if how is How.WAITS_FOR_HUB:
        return (
            Next(
                "Waiting",
                "hub",
                "for the hub",
                "Post the answer when the hub is back.",
                link,
                (f"Nothing is needed from you. {said}", WHEN_THE_HUB_IS_BACK),
            ),
        )
    if how in (How.NO_YES, How.YES_ENDED):
        head = "Read the text and say whether it may go."
        sub = "It goes nowhere until you have said yes to it as it stands."
        return (Next("Yours, now", "you", "you decide", head, link, (sub,)),)
    if how in (How.TAKEN_BACK, How.ON_HOLD, How.STANDS_AGAIN):
        head = "Nothing will be posted while your yes does not stand."
        if how is How.STANDS_AGAIN:
            head = "Write to Claude for your yes to count."
        return (Next("Yours, any time", "you", "you decide", head, link, (holds,)),)
    met = f"{current.ready.met} of {CONDITIONS} conditions are met."
    head = "Post the answer." if how is How.MAY_GO else "Get the text ready to go."
    return (Next("Claude, now", "claude", "Claude works", head, link, (f"{said} {holds or met}".strip(),)),)


def _at(one: date | datetime) -> datetime:
    """A day or a moment as a moment without a zone, for putting what happened in order: something known
    only by its day stands at the day's beginning."""
    if isinstance(one, datetime):
        return one.replace(tzinfo=None)
    return datetime.combine(one, time.min)


def _lately(work: Work) -> tuple[Event, ...]:
    held = work.claim_set
    feedback, found = _tab(work, site.FEEDBACK), []
    for shown in work.texts:
        text, here = shown.text, Part("the text", _tab(work, site.TEXT))
        short = text_view.in_short(shown)
        if text.yes is not None and text.in_hand:
            stands = short[:1].upper() + short[1:]
            parts = (Part("You said yes to "), here, Part(f". {stands}."))
            found.append((_at(text.yes.at), Event(when(text.yes.at), parts)))
        if text.posted is not None:
            parts = (Part("“"), Part(text.title, here.href), Part("” was posted on the hub."))
            found.append((_at(text.posted.at), Event(when(text.posted.at), parts)))
    by_day: dict[date, list[bool]] = {}
    for review in held.reviews:
        at = work.asked(review.run)
        if at is not None:
            by_day.setdefault(at.date(), []).append(bool(review.objections))
    still = Counter(
        at.date()
        for review in held.reviews
        if (at := work.asked(review.run)) is not None
        for one in review.objections
        if one.state.value != "answered"
    )
    for on, raised in by_day.items():
        number = sum(raised)
        if not number:
            came = "none raised a point."
        elif still[on]:
            came = f"{number} raised a point; {_s(still[on], 'point')} not answered yet."
        else:
            came = f"{number} raised a point; every point is answered."
        parts = (
            Part(f"{len(raised)} "),
            Part("looks at statements" if len(raised) != 1 else "look at a statement", feedback),
            Part(f" by another model: {came}"),
        )
        found.append((_at(on), Event(day(on), parts)))
    for one in held.rounds:
        times = [at for at in (work.asked(asked.run) for asked in one.questions if asked.run) if at]
        if times and one.responses:
            taken = sum(1 for response in one.responses if response.taken.value == "taken")
            number = len(one.responses)
            parts = (
                Part(f"{_s(len(one.questions), 'colleague')} made "),
                Part(_s(number, "suggestion"), f"{feedback}#colleagues"),
                Part(f": {taken} taken, {number - taken} not."),
            )
            found.append((_at(max(times).date()), Event(day(max(times).date()), parts)))
    for run in held.ideas.runs if held.ideas is not None else ():
        made = sum(1 for one in held.ideas.ideas if one.made_by.run == run.n) if held.ideas else 0
        parts = (
            Part(f"Run {run.n} of the exploration made "),
            Part(_s(made, "idea"), _tab(work, site.IDEAS)),
            Part("."),
        )
        found.append((_at(run.on), Event(day(run.on), parts)))
    found.sort(key=lambda pair: pair[0], reverse=True)
    return tuple(event for _, event in found[:LATELY_MOST])


def _trust(work: Work, drawn: Bar) -> str:
    held, current = work.claim_set, work.current
    if not held.claims:
        return "No statement is written yet, so there is nothing to trust or to doubt."
    said = []
    if current is not None:
        rests = [work.trusts[name] for name in current.text.claims() if name in work.trusts]
        said.append(f"The text rests on {_s(len(rests), 'statement')}: {bar(rests).says}.")
    else:
        said.append(f"Its {_s(len(held.claims), 'statement')}: {drawn.says}.")
    if held.reviews:
        raised, still = _points_on_statements(held.reviews)
        answered = f"{_s(still, 'point')} not answered yet" if still else "every one is answered"
        points = f"{_s(raised, 'point')}; {answered}" if raised else "no point"
        said.append(f"Other models looked at statements {_s(len(held.reviews), 'time')} and raised {points}.")
    else:
        said.append("No other model has looked at a statement yet.")
    if current is not None and current.text.looks:
        said.append(_looks_at_the_text(current.text, "They" if held.reviews else "Other models"))
    return " ".join(said)


def _points_on_statements(reviews: Sequence[Review]) -> tuple[int, int]:
    """How many points the looks at statements raised, and how many of them are not answered yet."""
    raised = [one for review in reviews for one in review.objections]
    return len(raised), sum(1 for one in raised if one.state.value != "answered")


def _looks_at_the_text(text: Text, who: str) -> str:
    """The looks at the text itself, told apart from the looks at statements: each has points of its own."""
    looked = f"{who} looked at the text {_s(len(text.looks), 'time')} and raised "
    if not text.points:
        return looked + "no point."
    still = sum(1 for one in text.points if one.open)
    # "Of those": the sentence before this one counts the points on statements, and one of them may be open.
    tested = "every one of those was tested" if not still else f"{still} of those not tested yet"
    return looked + f"{_s(len(text.points), 'point')}; {tested}."


def _about(one: desk.Shown, work: Work) -> bool:
    return notes.about_opening(one.entry.about.id, work.name, work.claim_set.id)


def _top(short: ideas_view.Short | None) -> Top | None:
    if short is None or not short.work:
        return None
    rows = short.work[:TOP_MOST]
    return Top(
        rows=tuple(TopRow(place=row.place, ref=row.ref, why=first_and_rest(row.why)[0]) for row in rows),
        of=f"the first {len(rows)} of {len(short.work)}",
        all=Part(
            f"all {_s(short.total, 'idea')}, each with its reason in full, its next check and its cost",
            short.href,
        ),
    )


def _tiles(work: Work, drawn: Bar, short: ideas_view.Short | None) -> tuple[Tile | None, Tile, Tile, Tile]:
    held = work.claim_set
    checks, reviews = held.checks, held.reviews
    holding = _holding(work)
    fresh = sum(1 for one in checks if (at := work.standings.get(one.id)) is not None and at.fresh)
    lean = sum(1 for one in checks if isinstance(one, LeanCheck))
    kinds = f"{lean} in Lean, {len(checks) - lean} by script"
    up_to_date = "all up to date" if fresh == len(checks) else f"{fresh} of {len(checks)} up to date"
    raised, still = _points_on_statements(reviews)
    critics = sum(1 for one in reviews if one.by is Role.CRITIC)
    answered = "every one is answered" if raised and not still else ""
    points = f"{_s(raised, 'point')} raised" + (f", {answered}" if answered else "")
    looks = f"{_s(len(reviews), 'look')}: {critics} by a critic, {len(reviews) - critics} by a colleague"
    return (
        Tile(str(short.total), f"ideas from {short.runs}", short.split, short.href) if short else None,
        Tile(str(len(held.claims)), "statements", href=_tab(work, site.STATEMENTS)),
        Tile(
            f"{holding} of {len(checks)}" if checks else "0",
            "checks pass, on Evidence" if checks else "checks, on Evidence",
            f"{up_to_date} · {kinds}" if checks else "this opening declares none",
            href=_tab(work, site.EVIDENCE),
        ),
        Tile(
            str(still),
            "point still open" if still == 1 else "points still open",
            f"{looks} · {points}" if reviews else "no other model has looked yet",
            href=_tab(work, site.FEEDBACK),
        ),
    )


def _asks(current: TextNow | None) -> Asks | None:
    if current is None or current.text.answers is None or not current.question:
        return None
    reading = text_view.said(current.text.answers.asks, mark_of(current.question))
    return Asks(reading=reading, words=current.question)


def requests_of(work: Work) -> tuple[Sequence[Sent], int]:
    """What the owner has sent about this opening, the latest first, and how much about it they keep and
    have not sent."""
    mine = [one for one in work.sheet or () if _about(one, work)]
    sent = sorted(
        (one for one in mine if one.entry.sent is not None),
        key=lambda one: desk.number_of(one.entry),
        reverse=True,
    )
    return tuple(sent_row(one) for one in sent), sum(1 for one in mine if one.entry.sent is None)


def summary(work: Work) -> SummaryPage:
    current = work.current
    drawn = bar(list(work.trusts.values()))
    short = ideas_view.in_short(work)
    ideas, statements, checks, feedback = _tiles(work, drawn, short)
    waits = _next(work)
    sent, kept = requests_of(work)
    text, mark = (current.text.name, current.ready.mark) if current else ("", "")
    return SummaryPage(
        line=of_opening(work.claim_set.readings, text, mark),
        trust=_trust(work, drawn),
        stages=_stages(work),
        next=(*waits, *_tried_next(work), *_after(work, short, first=not waits)),
        lately=_lately(work),
        ideas=ideas,
        top=_top(short),
        statements=statements,
        bar=drawn,
        checks=checks,
        feedback=feedback,
        asks=_asks(current),
        requests=tuple(sent),
        kept=kept,
        desk=work.sheet is not None,
        text_href=f"{_tab(work, site.TEXT)}#sentences" if current else "",
        trouble=work.trouble,
    )
