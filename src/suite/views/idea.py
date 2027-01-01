"""The page of one idea: Claude's line on it, the attempt on it stage by stage, the statements it was
worked into, what other models said of them, the idea as the record holds it, and what the owner can do:
leave a note, or stop it."""

from __future__ import annotations

from dataclasses import dataclass

from suite.domain import desk
from suite.domain import ideas as rules
from suite.domain.ideas import Stage, Where
from suite.domain.readings import Plain
from suite.views import feedback as feedback_view
from suite.views import ideas as ideas_view
from suite.views import marks, notes, site
from suite.views import search as said
from suite.views import summary as summary_view
from suite.views.for_you import Sent, sent_row
from suite.views.ideas import COST_WORDS, DONE_FOR_NOW, STOPPED
from suite.views.notes import NOTE_MOST, Place
from suite.views.opening import EARLIER_WORDING, OK, Ref, Work, check_mark
from suite.views.search import Came
from suite.views.summary import DONE, NOT_YET
from suite.views.wording import when

ON_THIS_IDEA = "✎ Note on this"
NO_LINE = "No plain-words line is written for it yet."
A_NOTE_IS = (
    "A question or a steer about this idea. It goes to Claude with your answers and is answered on this page."
)
STOP_IT = (
    "It moves to “Set aside” with your reason. Its statements stay, and a text that rests on it is flagged "
    "for you: the text is not withdrawn by this. Nothing is deleted. In force from the press, and you can "
    "undo it here."
)
LIMITS_ARE_NOTES = (
    "These are notes. How far each statement is trusted is the word beside it under “Its statements”, "
    "which is worked out from the checks."
)
NO_DESK = "These pages were started without your desk, so nothing can be kept from here."


@dataclass(frozen=True)
class StatementRow:
    ref: Ref
    trust: marks.Trust
    looks: int
    checks: tuple[str, ...]


@dataclass(frozen=True)
class Stop:
    """The owner's stop on the idea, while it holds."""

    entry: str
    since: str
    reason: str
    read: str  # whether Claude has been shown it


@dataclass(frozen=True)
class IdeaPage:
    ref: Ref
    line: Plain | None
    title: str
    came: Came
    pictures: tuple[str, ...]
    stage: marks.Stage
    where: str
    yours: ideas_view.Yours | None
    stages: tuple[summary_view.Stage, ...]
    statements: tuple[StatementRow, ...]
    raised: tuple[feedback_view.Raised, ...]
    looks: str
    quiet: str
    statement: str
    result: str
    limits: tuple[str, ...]
    why_head: str
    why: str
    reason: str
    next_check: str
    cost: str
    cost_words: str
    known: str
    place: Place | None
    stop: Stop | None
    can_stop: bool
    flagged: str  # the text that still rests on it though it was stopped or set aside
    requests: tuple[Sent, ...]
    kept: int
    about: str
    ideas_href: str
    feedback_href: str
    text_href: str
    trouble: tuple[str, ...] = ()
    no_line: str = NO_LINE
    a_note_is: str = A_NOTE_IS
    stop_it: str = STOP_IT
    limits_are_notes: str = LIMITS_ARE_NOTES
    earlier_wording: str = EARLIER_WORDING
    no_desk: str = NO_DESK
    note_most: int = NOTE_MOST
    yours_href: str = site.YOURS


def _s(number: int, one: str) -> str:
    return f"{number} {one}" if number == 1 else f"{number} {one}s"


def _stages(
    work: Work, idea: rules.Idea, stage: Stage, looks: int, points: int
) -> tuple[summary_view.Stage, ...]:
    """The attempt on an idea, stage by stage."""
    claims = work.claims_of(idea.id)
    names = {name for claim in claims for name in claim.checks}
    passing = sum(
        1
        for one in work.claim_set.checks
        if one.id in names and check_mark(work.standings.get(one.id)).kind == OK
    )
    made = idea.made_by
    text, hub = summary_view.text_stages(work)
    if stage not in DONE_FOR_NOW:
        text = summary_view.Stage(NOT_YET, "In a text", "no text rests on it")
        hub = summary_view.Stage(NOT_YET, "On the hub", "nothing is posted")
    else:
        text = summary_view.Stage(text.state, "In a text", text.small)
    raised = f", {_s(points, 'point')} raised" if looks else ""
    return (
        summary_view.Stage(DONE, "Idea", f"run {made.run}, step {made.step}"),
        summary_view.Stage(
            DONE if claims else NOT_YET, "Written as a statement", _s(len(claims), "statement")
        ),
        summary_view.Stage(
            DONE if passing else NOT_YET,
            "A check passes",
            f"{passing} check{' passes' if passing == 1 else 's pass'}" if names else "no check named",
        ),
        summary_view.Stage(DONE if looks else NOT_YET, "Looked at", f"{_s(looks, 'look')}{raised}"),
        text,
        hub,
    )


def _where(work: Work, shown: ideas_view.Arranged, idea: rules.Idea, stage: Stage) -> str:
    stands = idea.stands
    if stands.where is Where.ASIDE:
        return f"set aside: {stands.reason[:1].lower()}{stands.reason[1:]}"
    if stands.where is Where.BELOW:
        return "kept below the line"
    if stage in DONE_FOR_NOW:
        return "a candidate in a text, not ranked"
    to_work = [one for one in rules.candidates(shown.ideas) if work.stage(one) not in DONE_FOR_NOW]
    at = next((n for n, one in enumerate(to_work, start=1) if one.id == idea.id), 0)
    return f"a candidate, {at} of {len(to_work)} to work on"


def idea(work: Work, idea_id: str) -> IdeaPage | None:
    """The page of one idea; None when the opening's record of ideas holds none of that number."""
    shown = ideas_view.arranged(work)
    one = next((held for held in shown.ideas.ideas if held.id == idea_id), None) if shown else None
    if shown is None or one is None:
        return None
    stage = work.stage(one)
    line = work.idea_line(one)
    claims = work.claims_of(one.id)
    ids = {claim.id for claim in claims}
    reviews = [review for review in work.claim_set.reviews if review.claim in ids]
    raised = feedback_view.raised_on(work, ids)
    nothing = sum(1 for review in reviews if not review.objections)
    stop_entry = ideas_view.stopped(work, one.id)
    mine = [
        entry for entry in work.sheet or () if entry.entry.about.id == ideas_view.place(work.name, one.id)
    ]
    sent = sorted(
        (entry for entry in mine if entry.entry.sent is not None),
        key=lambda entry: desk.number_of(entry.entry),
        reverse=True,
    )
    aside = one.stands.where is Where.ASIDE
    current = work.current
    rests = current is not None and any(claim.id in work.in_text for claim in claims)
    named = ideas_view.named(work, one.id)
    by_name = {domain.name: domain for domain in shown.ideas.domains}
    return IdeaPage(
        ref=work.idea_ref(one.id),
        line=line,
        title=one.title,
        came=said.came(work, one),
        pictures=tuple(
            f"{frame.picture} ({frame.domain})" if frame.domain in by_name else frame.picture
            for frame in one.frames
        ),
        stage=marks.stage(stage.value),
        where=_where(work, shown, one, stage),
        yours=ideas_view.owners_word(shown.yours.get(one.id)),
        stages=_stages(work, one, stage, len(reviews), sum(len(review.objections) for review in reviews)),
        statements=tuple(
            StatementRow(
                ref=chip.ref,
                trust=chip.trust,
                looks=sum(1 for review in reviews if review.claim == chip.ref.number),
                checks=tuple(
                    work.check_name(check).name
                    for check in work.claim_set.checks
                    if check.id in next(claim.checks for claim in claims if claim.id == chip.ref.number)
                ),
            )
            for chip in ideas_view.chips(work, one.id)
        ),
        raised=raised,
        looks=_s(len(reviews), "look") + " at its statements" if reviews else "no other model has looked yet",
        quiet=f"{_s(nothing, 'look')} found nothing." if nothing else "",
        statement=one.statement,
        result=one.result,
        limits=one.trust,
        why_head=(
            "Why it was set aside"
            if aside
            else ("Why it is in the text" if stage in DONE_FOR_NOW else "Why it stands here")
        ),
        why=one.stands.why,
        reason="" if one.stands.reason == STOPPED else one.stands.reason,
        next_check=one.next_check,
        cost=one.next_cost.value,
        cost_words=COST_WORDS[one.next_cost],
        known=one.known,
        place=None if work.sheet is None else notes.place(named, ON_THIS_IDEA, work.sheet),
        stop=None
        if stop_entry is None
        else Stop(
            entry=stop_entry.entry.id,
            since=when(stop_entry.entry.kept),
            reason=stop_entry.entry.note,
            read="read by Claude"
            if stop_entry.entry.picked_up
            else "Claude reads it as its next turn begins",
        ),
        can_stop=work.sheet is not None and stop_entry is None and not aside,
        flagged=current.text.title if aside and rests and current else "",
        requests=tuple(sent_row(entry) for entry in sent),
        kept=sum(1 for entry in mine if entry.entry.sent is None),
        about=named.id,
        ideas_href=site.opening_path(work.name, site.IDEAS.key),
        feedback_href=site.opening_path(work.name, site.FEEDBACK.key),
        text_href=site.opening_path(work.name, site.TEXT.key),
        trouble=work.trouble,
    )
