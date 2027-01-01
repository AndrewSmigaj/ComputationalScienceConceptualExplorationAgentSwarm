"""The statements of an opening: the list of them, with how far each is trusted and what holds it, and the
page of one statement with its proof, its evidence, its checks and who looked."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from suite.domain.asking import Role
from suite.domain.checks import LeanCheck
from suite.domain.claims import Claim, Covers, Evidence, Kind
from suite.domain.desk import Named
from suite.domain.readings import Plain
from suite.domain.reviews import Review, State
from suite.domain.trust import Freshness
from suite.views import marks, notes, site
from suite.views.notes import NOTE_MOST, Place
from suite.views.opening import (
    BAD,
    EARLIER_WORDING,
    NO_LINE,
    OK,
    Bar,
    Mark,
    Ref,
    Work,
    bar,
    check_mark,
    fresh,
    holds,
    known,
    last_run,
    looked,
)
from suite.views.site import NOT_BUILT
from suite.views.text import Brief
from suite.views.wording import first_and_rest

LEAD = (
    "What the ideas were worked into: each statement with what holds it, how far it is trusted, and whether "
    "another model has looked."
)
WORKED_OUT = (
    "Strongest first. The word is worked out from the checks and the evidence each time; nobody types it."
)
RING = "They carry a ring wherever they appear."
THE_RING = "the ring: the text on its way out rests on it"
ANY = ""  # the value of a filter that lets everything through
ON_THIS_STEP = "✎ Note"
# A look stays in the record when its statement is worded anew, and counts for nothing from then on.
EARLIER_LOOK = "of an earlier wording"
ON_THIS_STATEMENT = "✎ Note on this statement"
NOT_COUNTED = (
    "Written by another account on the hub. We have not checked it, so it adds nothing to how far this "
    "statement is trusted."
)
_KIND = {
    Kind.LEAN: "Lean",
    Kind.SCRIPT: "a script",
    Kind.BY_HAND: "by hand",
    Kind.LITERATURE: "a source",
    Kind.HUB: "the hub",
}
_COVERS = {
    Covers.WHOLE: "covers the whole statement",
    Covers.PART: "covers a part",
    Covers.INSTANCES: "covers instances only",
}


@dataclass(frozen=True)
class IdeaRef:
    """An idea a statement came from. Its page is not built, so it leads nowhere yet."""

    number: str
    title: str


@dataclass(frozen=True)
class Row:
    ref: Ref
    line: Plain | None  # Claude's plain words on it; None when none is written
    trust: marks.Trust
    holds: tuple[tuple[str, str], ...]
    fresh: Mark | None  # how its checks stand, when that is not simply "up to date" or "none to run"
    looked: Mark
    known: str
    ideas: tuple[IdeaRef, ...]


@dataclass(frozen=True)
class Option:
    value: str
    label: str
    on: bool = False


@dataclass(frozen=True)
class StatementsPage:
    bar: Bar
    in_text: tuple[Ref, ...]  # the statements the text on its way out rests on
    trusted: tuple[Option, ...]  # the filter by how far trusted
    ideas: tuple[Option, ...]  # the filter by the idea a statement came from
    search: str  # what the owner searches for, as they wrote it
    filtered: bool
    heading: str  # "17 statements", or "5 of 17 statements"
    checks: str  # how the checks of the statements stand, in a line
    rows: tuple[Row, ...]
    trouble: tuple[str, ...] = ()
    lead: str = LEAD
    worked_out: str = WORKED_OUT
    ring: str = RING
    earlier_wording: str = EARLIER_WORDING
    not_built: str = NOT_BUILT
    key: str = f"{site.KEY.path}#trust"
    here: str = ""  # this page's own address, which a filter is sent to


def _idea_refs(work: Work, claim: Claim) -> tuple[IdeaRef, ...]:
    held = work.claim_set.ideas
    titles = {} if held is None else {idea.id: idea.title for idea in held.ideas}
    return tuple(IdeaRef(number=name, title=titles.get(name, "")) for name in claim.ideas)


def _row(work: Work, claim: Claim) -> Row:
    trust = work.trusts[claim.id]
    state = fresh(trust)
    return Row(
        ref=work.ref(claim.id),
        line=work.line(claim),
        trust=marks.trust(trust.in_a_word),
        holds=holds(claim.evidence, trust.in_a_word),
        fresh=None if trust.freshness in (Freshness.FRESH, Freshness.NOTHING) else state,
        looked=looked(trust),
        known=known(trust),
        ideas=_idea_refs(work, claim),
    )


def _checks_line(work: Work) -> str:
    """How the checks of all the statements stand, and whether a point is open, in one line."""
    trusts = list(work.trusts.values())
    if not trusts:
        return ""
    by = {word: sum(1 for one in trusts if one.freshness is word) for word in Freshness}
    parts = []
    if by[Freshness.FRESH]:
        parts.append(f"the checks of {_n(by[Freshness.FRESH])} are up to date")
    if by[Freshness.NOTHING]:
        parts.append(f"{_n(by[Freshness.NOTHING])} {_have(by[Freshness.NOTHING])} no check to run")
    for word, said in (
        (Freshness.STALE, "a check out of date"),
        (Freshness.NEVER_RUN, "a check that was never run"),
        (Freshness.COULD_NOT_RUN, "a check that could not run"),
        (Freshness.FAILS, "a check that fails"),
    ):
        if by[word]:
            parts.append(f"{_n(by[word])} {_have(by[word])} {said}")
    open_ = sum(1 for one in trusts if one.objections)
    points = "no point is open" if not open_ else f"{_n(open_)} {_have(open_)} a point open"
    return "; ".join([*parts, points]) + "."


def _n(number: int) -> str:
    return "1 statement" if number == 1 else f"{number} statements"


def _have(number: int) -> str:
    return "has" if number == 1 else "have"


def _matches(row: Row, claim: Claim, search: str) -> bool:
    words = " ".join(
        (claim.id, claim.title, claim.statement, row.ref.name, row.line.says if row.line else "")
    ).lower()
    return all(word in words for word in search.lower().split())


def statements(work: Work, trusted: str = ANY, idea: str = ANY, search: str = "") -> StatementsPage:
    """The statements of an opening. `trusted` is one of the trust words, `idea` the number of an idea,
    `search` words that must all occur; each left empty lets everything through, and a value that names
    nothing does too."""
    claims = work.claim_set.claims
    rows = [(claim, _row(work, claim)) for claim in claims]
    words = {mark.word: mark for mark in (marks.trust(word) for word in marks.TRUST_WORDS)}
    drawn = bar([work.trusts[claim.id] for claim in claims])
    held = work.claim_set.ideas
    from_ideas = {
        one.id: one.title for one in (held.ideas if held else ()) if any(one.id in c.ideas for c in claims)
    }
    trusted = trusted if trusted in {one.word for one in drawn.segments} else ANY
    idea = idea if idea in from_ideas else ANY
    search = search.strip()
    shown = [
        row
        for claim, row in rows
        if (not trusted or row.trust.word == trusted)
        and (not idea or idea in claim.ideas)
        and _matches(row, claim, search)
    ]
    filtered = bool(trusted or idea or search)
    return StatementsPage(
        bar=drawn,
        in_text=tuple(work.ref(name) for name in work.in_text),
        trusted=(
            Option(ANY, "any", on=not trusted),
            *(Option(one.word, words[one.word].word, on=one.word == trusted) for one in drawn.segments),
        ),
        ideas=(
            Option(ANY, "any", on=not idea),
            *(Option(one, f"{one} {title}", on=one == idea) for one, title in from_ideas.items()),
        ),
        search=search,
        filtered=filtered,
        heading=f"{len(shown)} of {_n(len(rows))}" if filtered else _n(len(rows)),
        checks=_checks_line(work),
        rows=tuple(shown),
        trouble=work.trouble,
        here=site.opening_path(work.name, site.STATEMENTS.key),
    )


# ---------- one statement ----------


@dataclass(frozen=True)
class ProofStep:
    n: int
    text: str
    place: Place | None  # where a note on the step is left; None when the pages have no desk


@dataclass(frozen=True)
class Held:
    """One thing a statement rests on."""

    kind: str
    covers: str
    what: str
    more: str = ""  # what the check is, in a line, where the record says
    check: str = ""  # the name of the check it names
    check_href: str = ""
    source: str = ""  # the work it was read in
    source_href: str = ""


@dataclass(frozen=True)
class CheckRow:
    name: str
    href: str
    mark: Mark
    when: str


@dataclass(frozen=True)
class PointRow:
    point: Brief
    mark: Mark
    answer: Brief | None


@dataclass(frozen=True)
class LookRow:
    when: str
    who: str
    sub: str
    earlier: bool  # it was of an earlier wording of the statement
    points: tuple[PointRow, ...]


@dataclass(frozen=True)
class StatementPage:
    ref: Ref
    line: Plain | None
    title: str  # its title in the record
    trust: marks.Trust
    fresh: Mark
    looked: Mark
    known: str
    ideas: tuple[IdeaRef, ...]
    statement: str
    proof: tuple[ProofStep, ...]
    holds: tuple[tuple[str, str], ...]
    evidence: tuple[Held, ...]
    outside: tuple[str, ...]  # what says the same and does not count: another account's words
    checks: tuple[CheckRow, ...]
    looks: tuple[LookRow, ...]
    looks_aside: str
    label: str  # how far to trust it, as it was typed by hand where it was written down
    differs: tuple[str, ...]  # where what is typed by hand and what is worked out do not agree
    evidence_href: str
    trouble: tuple[str, ...] = ()
    the_ring: str = THE_RING
    earlier_wording: str = EARLIER_WORDING
    earlier_look: str = EARLIER_LOOK
    no_line: str = NO_LINE
    not_counted: str = NOT_COUNTED
    not_built: str = NOT_BUILT
    note_most: int = NOTE_MOST


def of_statement(opening: str, brief: str, claim_id: str, name: str) -> Named:
    """One statement, as a place a note can be left at."""
    return Named(id=f"{notes.STATEMENT}{opening}/{claim_id}", words=f"{claim_id} “{name}” of “{brief}”")


def of_step(opening: str, claim_id: str, name: str, n: int) -> Named:
    """One step of a statement's proof, as a place a note can be left at."""
    return Named(id=f"{notes.STEP}{opening}/{claim_id}/{n}", words=f"{claim_id} “{name}”, step {n}")


def _held(work: Work, one: Evidence) -> Held:
    evidence_at = site.opening_path(work.name, site.EVIDENCE.key)
    check = next((held for held in work.claim_set.checks if held.id == one.check), None)
    more = ""
    if isinstance(check, LeanCheck):
        number = len(check.theorems)
        theorems = "1 theorem" if number == 1 else f"{number} theorems"
        more = f"{theorems} of the Lean file compile, together with a check of the axioms they rest on."
    reference = next((held for held in work.claim_set.references if held.id == one.reference), None)
    passages = ", ".join(str(n) for n in one.passages)
    return Held(
        kind=_KIND[one.kind],
        covers=_COVERS[one.covers],
        what=one.what,
        more=more,
        check=work.check_name(check).name if check else one.check,
        check_href=f"{evidence_at}#check-{check.id}" if check else "",
        source=(
            f"{reference.work} (passage{'' if len(one.passages) == 1 else 's'} {passages})"
            if reference
            else one.source
        ),
        source_href=f"{evidence_at}#source-{reference.id}" if reference else "",
    )


def _point(text: str, state: State, answer: str) -> PointRow:
    mark = {
        State.OPEN: Mark(BAD, "open"),
        State.ANSWERED: Mark(OK, "answered"),
        State.UPHELD: Mark(BAD, "stands against it"),
    }[state]
    return PointRow(point=Brief(*first_and_rest(text)), mark=mark, answer=_brief(answer))


def _brief(entry: str) -> Brief | None:
    return Brief(*first_and_rest(entry)) if entry else None


def look_sub(review: Review) -> str:
    """What a look was of, and what it came to, in a line."""
    of = review.part or "the whole statement"
    number = len(review.objections)
    found = "found nothing" if not number else f"raised {number} point{'' if number == 1 else 's'}"
    if review.by is Role.COLLEAGUE and not number:
        found = "agreed; a colleague’s agreement never raises trust"
    return f"{of} · {found}"


def _look(work: Work, claim: Claim, review: Review) -> LookRow:
    return LookRow(
        when=work.asked_words(review.run),
        who=work.who(review.run, review.by),
        sub=look_sub(review),
        earlier=review.wording != claim.wording,
        points=tuple(
            _point(
                f"step {one.step}: {one.text}" if one.step else one.text,
                one.state,
                one.answer,
            )
            for one in review.objections
        ),
    )


def _looks_aside(looks: Sequence[LookRow]) -> str:
    points = sum(1 for look in looks for point in look.points if point.mark.kind == BAD)
    number = len(looks)
    return f"{number} look{'' if number == 1 else 's'}, {points} point{'' if points == 1 else 's'} open"


def statement(work: Work, claim_id: str) -> StatementPage | None:
    """The page of one statement; None when the opening holds none of that number."""
    claim = next((one for one in work.claim_set.claims if one.id == claim_id), None)
    if claim is None:
        return None
    trust = work.trusts[claim.id]
    name = work.name_of(claim)
    reviews = sorted(
        (review for review in work.claim_set.reviews if review.claim == claim.id),
        key=lambda review: (work.asked(review.run) is None, str(work.asked(review.run)), review.run),
    )
    looks = tuple(_look(work, claim, review) for review in reviews)
    evidence_at = site.opening_path(work.name, site.EVIDENCE.key)
    own = [one for one in claim.evidence if one.kind is not Kind.HUB]
    checks = [one for one in work.claim_set.checks if one.id in claim.checks]
    return StatementPage(
        ref=work.ref(claim.id),
        line=work.line(claim),
        title=claim.title,
        trust=marks.trust(trust.in_a_word),
        fresh=fresh(trust),
        looked=looked(trust),
        known=known(trust),
        ideas=_idea_refs(work, claim),
        statement=claim.statement,
        proof=tuple(
            ProofStep(
                n=step.n,
                text=step.text,
                place=None
                if work.sheet is None
                else notes.place(of_step(work.name, claim.id, name, step.n), ON_THIS_STEP, work.sheet),
            )
            for step in claim.proof
        ),
        holds=holds(claim.evidence, trust.in_a_word),
        evidence=tuple(_held(work, one) for one in own),
        outside=tuple(one.source for one in claim.evidence if one.kind is Kind.HUB),
        checks=tuple(
            CheckRow(
                name=work.check_name(check).name,
                href=f"{evidence_at}#check-{check.id}",
                mark=check_mark(work.standings.get(check.id)),
                when=last_run(work.standings.get(check.id)),
            )
            for check in checks
        ),
        looks=looks,
        looks_aside=_looks_aside(looks),
        label=claim.label,
        differs=trust.differs,
        evidence_href=evidence_at,
        trouble=work.trouble,
    )
