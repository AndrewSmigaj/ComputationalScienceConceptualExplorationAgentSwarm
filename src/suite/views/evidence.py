"""The Evidence page of an opening: the checks a machine runs, how each stands, and the sources that were
opened. The two presses on it ask Claude to run checks again; the page runs nothing."""

from __future__ import annotations

from dataclasses import dataclass

from suite.domain.checks import LeanCheck, Outcome, Standing
from suite.domain.desk import Named
from suite.views import notes, requests
from suite.views.opening import OK, Mark, Ref, Work, check_mark, last_run
from suite.views.requests import Asked, Offer
from suite.views.site import NOT_BUILT
from suite.views.wording import day, took

LEAD = (
    "The checks a machine runs and the sources that were opened. A statement is trusted as far as these "
    "carry it."
)
OUT_OF_DATE = "a check goes out of date when a file it read changes"
NOT_FROM_MEMORY = "nothing in a text is cited from memory"
RUN_STALE, RUN_ALL = "run-stale", "run-all"
NOTHING_STALE = (
    "Nothing is out of date, so there is nothing to run. When a file a check read changes, this press wakes."
)
NO_CHECKS = "This opening declares no check."
THEN = "It waits with your other answers until you send them; until then nothing changes."
BY_CLAUDE = "Claude starts it at its next turn; no model is asked."
SAME = "the result is “pass”, and the check is up to date."
ITS_FILE = "A check's file and its last output, opened from its row"


@dataclass(frozen=True)
class Tile:
    big: str
    label: str
    small: str = ""
    href: str = ""


@dataclass(frozen=True)
class CheckRow:
    id: str
    name: str
    earlier: bool  # Claude's name for it was written for an earlier form of the check
    kind: str
    settles: str
    supports: tuple[Ref, ...]
    mark: Mark
    last: str
    took: str


@dataclass(frozen=True)
class SourceRow:
    id: str
    work: str
    read_on: str
    kept: bool  # a copy of it is kept on this computer
    passages: int  # how many passages of it are kept
    rests: tuple[Ref, ...]


@dataclass(frozen=True)
class EvidencePage:
    tiles: tuple[Tile, ...]
    offers: tuple[Asked, ...]
    checks: tuple[CheckRow, ...]
    same: str  # what every row of the checks shares, when they all share it
    sources: tuple[SourceRow, ...]
    trouble: tuple[str, ...] = ()
    lead: str = LEAD
    its_file: str = ITS_FILE
    not_built: str = NOT_BUILT
    earlier_wording: str = "named for an earlier form of this check"


def about_checks(opening: str, brief: str) -> Named:
    """The checks of an opening, as what a request is about."""
    return Named(id=f"{notes.CHECKS}{opening}", words=f"The checks of “{brief}”")


def _seconds(standing: Standing | None) -> float:
    return standing.last.verdict.seconds if standing is not None and standing.last is not None else 0.0


def offers(work: Work) -> tuple[Offer, ...]:
    """What the owner can ask for on this page: the checks that are out of date run again, or all of
    them. Neither asks a model."""
    checks = work.claim_set.checks
    about = about_checks(work.name, work.brief)
    # What `suite check --stale` runs: a check with no result, or one whose files have changed. A check that
    # fails is up to date, and running it again unchanged would fail again.
    stale = [
        one
        for one in checks
        if (held := work.standings.get(one.id)) is None or held.last is None or held.changed
    ]
    stale_for = took(sum(_seconds(work.standings.get(one.id)) for one in stale))
    all_for = took(sum(_seconds(work.standings.get(one.id)) for one in checks))
    number = len(stale)
    return (
        Offer(
            about=about,
            what=Named(id=RUN_STALE, words="Run what is out of date"),
            says=f"{number} check{' is' if number == 1 else 's are'} not up to date. About {stale_for} "
            f"by their last runs. {BY_CLAUDE}",
            then=THEN,
            off="" if stale else (NOTHING_STALE if checks else NO_CHECKS),
        ),
        Offer(
            about=about,
            what=Named(id=RUN_ALL, words="Run all again"),
            says=f"About {all_for} on this computer. {BY_CLAUDE}",
            then=THEN,
            off="" if checks else NO_CHECKS,
        ),
    )


def _tiles(work: Work) -> tuple[Tile, ...]:
    checks = work.claim_set.checks
    marks = [check_mark(work.standings.get(one.id)) for one in checks]
    passing = sum(
        1
        for one in checks
        if (held := work.standings.get(one.id)) is not None
        and held.last is not None
        and held.last.verdict.outcome is Outcome.PASSED
    )
    fresh = sum(1 for one in checks if (held := work.standings.get(one.id)) is not None and held.fresh)
    never = sum(1 for one in marks if one.words == "never run")
    total = sum(_seconds(work.standings.get(one.id)) for one in checks)
    if not checks:
        return (
            Tile("0", "checks", "this opening declares none"),
            Tile(str(len(work.claim_set.references)), "sources opened", NOT_FROM_MEMORY),
        )
    return (
        Tile(f"{passing} of {len(checks)}", "checks pass"),
        Tile("all" if fresh == len(checks) else f"{fresh} of {len(checks)}", "up to date", OUT_OF_DATE),
        Tile(
            took(total),
            "to run them all again",
            f"by their last runs; {never} never ran and {'is' if never == 1 else 'are'} not counted"
            if never
            else "by their last runs",
        ),
        Tile(str(len(work.claim_set.references)), "sources opened", NOT_FROM_MEMORY),
    )


def evidence(work: Work) -> EvidencePage:
    claims = work.claim_set.claims
    rows = []
    for check in work.claim_set.checks:
        standing = work.standings.get(check.id)
        name = work.check_name(check)
        rows.append(
            CheckRow(
                id=check.id,
                name=name.name,
                earlier=name.earlier,
                kind="Lean" if isinstance(check, LeanCheck) else "script",
                settles=check.what,
                supports=tuple(work.ref(claim.id) for claim in claims if check.id in claim.checks),
                mark=check_mark(standing),
                last=last_run(standing),
                took=took(_seconds(standing)) if standing is not None and standing.last is not None else "",
            )
        )
    sources = tuple(
        SourceRow(
            id=one.id,
            work=one.work,
            read_on=day(one.read_on),
            kept=one.kept is not None,
            passages=len(one.passages),
            rests=tuple(
                work.ref(claim.id)
                for claim in claims
                if any(held.reference == one.id for held in claim.evidence)
            ),
        )
        for one in work.claim_set.references
    )
    return EvidencePage(
        tiles=_tiles(work),
        offers=tuple(requests.asked(offer, work.sheet) for offer in offers(work)),
        checks=tuple(rows),
        same=SAME if rows and all(row.mark.kind == OK for row in rows) else "",
        sources=sources,
        trouble=work.trouble,
    )
