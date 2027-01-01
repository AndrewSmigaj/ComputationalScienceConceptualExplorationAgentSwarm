"""The Feedback page of an opening: everything anyone said about its work. The looks at its statements and
the points they raised, the points on its text, what colleagues suggested, the hub, and the owner."""

from __future__ import annotations

from collections import Counter
from collections.abc import Collection, Sequence
from dataclasses import dataclass

from suite.domain.asking import Role
from suite.domain.reviews import State
from suite.domain.rounds import Kind, Novelty, Round, Taken
from suite.views import notes, site
from suite.views import text as text_view
from suite.views.evidence import Tile
from suite.views.notes import NOTE_MOST, Place
from suite.views.opening import BAD, OK, Mark, Ref, Work
from suite.views.statements import PointRow
from suite.views.text import Brief
from suite.views.wording import day, first_and_rest, when

LEAD = (
    "Everything anyone said about this opening’s work: looks at statements, looks at the text, what "
    "colleagues suggested, the hub, and you."
)
A_POINT_IS = "A point is Claude’s record of what the model said."
ADD_A_NOTE = "✎ Add a note about this opening"
FROM_YOU = (
    "A note you leave here is listed in this card, goes to Claude with your answers, and is answered here. "
    "Notes you left on a single statement, step or line are listed on that thing’s own page."
)
FIRST_ON_TEXT = 4  # how many of the text's points this page shows before it leads to the text's page
_KINDS = {Kind.TRY: "something to try", Kind.WEAK: "weak place", Kind.KNOWN: "known result"}
# The parts of the page, by the names the row of jumps gives them.
JUMPS = (
    ("on-statements", "On statements"),
    ("on-text", "On the text"),
    ("colleagues", "Colleagues"),
    ("hub", "The hub"),
    ("yours", "Yours"),
)


@dataclass(frozen=True)
class Raised:
    """One point a look at a statement raised."""

    ref: Ref
    who: str
    when: str
    point: PointRow


@dataclass(frozen=True)
class Quiet:
    """The looks at one statement that found nothing."""

    ref: Ref
    looks: int
    latest: str


@dataclass(frozen=True)
class Suggestion:
    who: str
    which: str  # "known result 4 of 5"
    taken: str
    not_taken: bool
    new: str
    answer: Brief


@dataclass(frozen=True)
class RoundFold:
    title: str
    aside: str
    rows: tuple[Suggestion, ...]


@dataclass(frozen=True)
class FeedbackPage:
    tiles: tuple[Tile, ...]
    raised: tuple[Raised, ...]
    raised_aside: str
    same: str  # what every row of the points on statements shares, when they all share it
    text_points: tuple[text_view.PointRow, ...]
    text_aside: str
    text_more: str  # how many more stand on the text's page
    text_href: str
    quiet: tuple[Quiet, ...]
    quiet_aside: str
    yours: Place | None  # where a note about the opening is left; None when the pages have no desk
    hub: str
    rounds: tuple[RoundFold, ...]
    trouble: tuple[str, ...] = ()
    lead: str = LEAD
    a_point_is: str = A_POINT_IS
    from_you: str = FROM_YOU
    jumps: tuple[tuple[str, str], ...] = JUMPS
    note_most: int = NOTE_MOST


def _s(number: int, one: str, many: str = "") -> str:
    return f"{number} {one if number == 1 else many or one + 's'}"


def raised_on(work: Work, only: Collection[str] | None = None) -> tuple[Raised, ...]:
    """The points the looks at statements raised: on every statement, or on those named in `only`."""
    claims = {claim.id: claim for claim in work.claim_set.claims}
    found = []
    for review in work.claim_set.reviews:
        if only is not None and review.claim not in only:
            continue
        for one in review.objections:
            mark = {
                State.OPEN: Mark(BAD, "open"),
                State.ANSWERED: Mark(OK, "answered"),
                State.UPHELD: Mark(BAD, "stands against it"),
            }[one.state]
            earlier = review.claim in claims and review.wording != claims[review.claim].wording
            said = f"step {one.step}: {one.text}" if one.step else one.text
            found.append(
                (
                    work.asked(review.run),
                    Raised(
                        ref=work.ref(review.claim),
                        who=work.who(review.run, review.by),
                        when=work.asked_words(review.run) + (" · of an earlier wording" if earlier else ""),
                        point=PointRow(
                            point=Brief(*first_and_rest(said)),
                            mark=mark,
                            answer=Brief(*first_and_rest(one.answer)) if one.answer else None,
                        ),
                    ),
                )
            )
    # Those still open first, then the latest first.
    found.sort(key=lambda pair: str(pair[0] or ""), reverse=True)
    found.sort(key=lambda pair: pair[1].point.mark.kind != BAD)
    return tuple(row for _, row in found)


def _quiet(work: Work) -> tuple[Quiet, ...]:
    rows = []
    for claim in work.claim_set.claims:
        looks = [
            review for review in work.claim_set.reviews if review.claim == claim.id and not review.objections
        ]
        if looks:
            times = [at for at in (work.asked(review.run) for review in looks) if at is not None]
            rows.append(
                Quiet(ref=work.ref(claim.id), looks=len(looks), latest=when(max(times)) if times else "")
            )
    return tuple(rows)


def _raised_aside(raised: int, still: int) -> str:
    if not raised:
        return "none so far"
    return f"{_s(raised, 'point')}; " + ("every one is answered" if not still else f"{still} still open")


def _quiet_aside(work: Work) -> str:
    quiet = [one for one in work.claim_set.reviews if not one.objections]
    if not quiet:
        return "none so far"
    critics = sum(1 for one in quiet if one.by is Role.CRITIC)
    by = "every one by a critic" if critics == len(quiet) else f"{critics} by a critic"
    return f"{_s(len(quiet), 'look')}, {by}. Open to see which statements they were."


def _round(work: Work, held: Round) -> RoundFold:
    models = {
        one.model: work.who(one.run, Role.COLLEAGUE).rsplit(",", 1)[0] if one.run else one.model
        for one in held.questions
    }
    totals = Counter(tuple(one.point.split("/")[:2]) for one in held.responses)
    rows = []
    for one in held.responses:
        model, kind, number = (*one.point.split("/"), "", "")[:3]
        words = _KINDS.get(Kind(kind), kind) if kind in set(Kind) else kind
        rows.append(
            Suggestion(
                who=models.get(model, model),
                which=f"{words} {number} of {totals[(model, kind)]}",
                taken=one.taken.value,
                not_taken=one.taken is Taken.NO,
                new="new" if one.novelty is Novelty.NEW else one.novelty.value,
                answer=Brief(*first_and_rest(one.why)),
            )
        )
    rows.sort(key=lambda row: not row.not_taken)
    not_taken = sum(1 for row in rows if row.not_taken)
    by = " and ".join(dict.fromkeys(models.values()))
    comes = "comes" if not_taken == 1 else "come"
    first = f" The {not_taken} that Claude did not take {comes} first." if not_taken else ""
    return RoundFold(
        title=f"Colleague round “{held.id}”: what they suggested",
        aside=f"{_s(len(rows), 'suggestion')} by {by}, who were shown the log and the ideas.{first}",
        rows=tuple(rows),
    )


def _hub(work: Work) -> str:
    posted = [one.text for one in work.texts if one.text.posted is not None]
    if not posted:
        return "Nothing yet: no text of this opening is posted."
    last = posted[-1]
    return f"“{last.title}” was posted on {day(last.posted.at)}. No reply is recorded." if last.posted else ""


def _tiles(
    work: Work, raised: Sequence[Raised], text_points: int, rounds: Sequence[RoundFold]
) -> tuple[Tile, ...]:
    reviews = work.claim_set.reviews
    critics = sum(1 for one in reviews if one.by is Role.CRITIC)
    still = sum(1 for one in raised if one.point.mark.kind == BAD)
    suggestions = [row for held in rounds for row in held.rows]
    not_taken = sum(1 for row in suggestions if row.not_taken)
    posted = sum(1 for one in work.texts if one.text.posted is not None)
    return (
        Tile(
            str(len(reviews)),
            "looks at statements",
            f"{critics} by a critic, who sees only the statement; {len(reviews) - critics} by a colleague, "
            "who saw the log too",
        ),
        Tile(
            str(len(raised)),
            "points those looks raised",
            ("every one is answered" if raised else "none so far") if not still else f"{still} still open",
        ),
        Tile(
            str(text_points),
            "points on the text",
            "from the looks at the text on its way out" if work.current else "no text is on its way out",
        ),
        Tile(
            str(len(suggestions)),
            "suggestions by colleagues",
            f"{len(suggestions) - not_taken} taken, {not_taken} not; their agreement never raises trust"
            if suggestions
            else "no colleague was asked",
        ),
        Tile("0", "replies from the hub", "none is recorded" if posted else "nothing is posted yet"),
    )


def feedback(work: Work) -> FeedbackPage:
    raised = raised_on(work)
    current = work.current
    points = () if current is None else current.text.points
    where = {} if current is None else text_view.lines_of(current)
    rounds = tuple(_round(work, held) for held in work.claim_set.rounds)
    quiet = _quiet(work)
    still = sum(1 for one in raised if one.point.mark.kind == BAD)
    more = len(points) - FIRST_ON_TEXT
    return FeedbackPage(
        tiles=_tiles(work, raised, len(points), rounds),
        raised=raised,
        raised_aside=_raised_aside(len(raised), still),
        same="the point is answered; what became of it is in the last column."
        if raised and not still
        else "",
        text_points=tuple(text_view.point_row(point, where) for point in points[:FIRST_ON_TEXT]),
        text_aside="" if current is None else text_view.points_aside(current),
        text_more=f"{more} more, each in full, on the text’s page" if more > 0 else "",
        text_href=f"{site.opening_path(work.name, site.TEXT.key)}#points",
        quiet=quiet,
        quiet_aside=_quiet_aside(work),
        yours=None
        if work.sheet is None
        else notes.place(
            notes.of_tab(work.name, work.brief, site.FEEDBACK.key, site.FEEDBACK.label),
            ADD_A_NOTE,
            work.sheet,
        ),
        hub=_hub(work),
        rounds=rounds,
        trouble=work.trouble,
    )
