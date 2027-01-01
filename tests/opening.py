"""A made-up opening as its pages read it: three statements, a check, looks with points, a colleague round,
an opened source, Claude's plain-words lines and a text on its way out. Each part can be changed."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import timedelta
from typing import Any

from suite.domain.asking import Role
from suite.domain.checks import Standing, declaration
from suite.domain.claims import Claim, Covers, Evidence, Kind, Place
from suite.domain.claimsets import ClaimSet
from suite.domain.desk import Shown
from suite.domain.openings import Opening
from suite.domain.readings import OfCheck, OfOpening, OfStatement, Readings
from suite.domain.ready import text_now
from suite.domain.reviews import Objection, Review, State
from suite.domain.rounds import Asked, Novelty, Response, Round, Taken
from suite.domain.runs import Run
from suite.domain.shapes import Broken, written
from suite.domain.trust import status
from suite.ports import Manual
from suite.views.opening import Work
from suite.views.pages import Pages
from tests import texts
from tests.project import BOUNDED, COUNT, COUNTED, IDEAS, SET, Project
from tests.support import NOON, MemoryDesk, a_reference
from tests.texts import MARK, PASSES, QUESTION, a_text, an_opening_with, looked_at, some_facts

NAME = "widgets"
TITLES = {"maker-small-1": "Small 1", "maker-large-1": "Large 1"}
# A statement that rests on what an opened source says, and on nothing of our own.
CITED = Claim(
    id="C3",
    title="The bound in the handbook",
    statement="The handbook states that every widget of size n has at most n gears.",
    place=Place(file="log.md", heading="The gear bound"),
    label="Cited; the source opened",
    evidence=(
        Evidence(
            kind=Kind.LITERATURE,
            covers=Covers.WHOLE,
            source="B. Author, 'Gears of Widgets' (1990)",
            opened=True,
            reference="author-1990",
            passages=(1,),
        ),
    ),
)
CLAIMS = (COUNTED, BOUNDED, CITED)
# The runs that looked, by when: a critic twice, a colleague once, and the round's two colleagues.
QUIET, POINTED, COLLEAGUE = "20260102-115900-critic-small", "20260102-120000-critic-small", "20260102-121500"
ROUND_SMALL, ROUND_LARGE = "20260102-130000-colleague-small", "20260102-130500-colleague-large"
RUNS = {
    QUIET: Run(QUIET, NOON - timedelta(minutes=1), "maker-small-1", Role.CRITIC),
    POINTED: Run(POINTED, NOON, "maker-large-1", Role.CRITIC),
    COLLEAGUE: Run(COLLEAGUE, NOON + timedelta(minutes=15), "maker-small-1", Role.COLLEAGUE),
    ROUND_SMALL: Run(ROUND_SMALL, NOON + timedelta(hours=1), "maker-small-1", Role.COLLEAGUE),
    ROUND_LARGE: Run(ROUND_LARGE, NOON + timedelta(hours=1, minutes=5), "maker-large-1", Role.COLLEAGUE),
}
ANSWERED = Objection(
    text="A part can be added without a gear. Then the count is off by one.",
    step=2,
    state=State.ANSWERED,
    answer="It cannot: a part is defined with its gear. The definition is in step 1.",
)
STILL_OPEN = Objection(text="The bound is not tight for size 1.")
REVIEWS = (
    looked_at(COUNTED),  # the run QUIET
    looked_at(BOUNDED).model_copy(update={"run": POINTED, "objections": (ANSWERED,)}),
    Review(
        claim="C2", by=Role.COLLEAGUE, run=COLLEAGUE, wording="an earlier wording", objections=(STILL_OPEN,)
    ),
)
A_ROUND = Round(
    version=1,
    id="round-1",
    what="What would you try?",
    questions=(Asked(model="small", run=ROUND_SMALL), Asked(model="large", run=ROUND_LARGE)),
    responses=(
        Response(point="small/try/1", taken=Taken.YES, why="Tried. It holds.", novelty=Novelty.NEW),
        Response(
            point="small/try/2", taken=Taken.YES, why="Already there.", novelty=Novelty.IN_LOG, where="§2"
        ),
        Response(point="large/weak/1", taken=Taken.NO, why="Not a gap: step 1 says it.", novelty=Novelty.NEW),
    ),
)
THE_OPENING = Opening(
    version=1,
    title="How many gears has a widget of size n?",
    short="Gears",
    chosen="picked with you",
    read="the whole thread",
)
LINES = Readings(
    version=1,
    opening=OfOpening(
        text="answer", of=MARK, plain="The question is answered.", found="No more gears than parts."
    ),
    statements=(
        OfStatement(id="C1", of=COUNTED.wording, name="Three gears at size 3", says="Counted by a script."),
        OfStatement(id="C2", of=BOUNDED.wording, name="Never more gears than parts", says="Argued by hand."),
    ),
    checks=(OfCheck(id="count", of=declaration(COUNT), name="The gears, counted"),),
)


def an_opening(**changes: Any) -> ClaimSet:
    """The made-up opening with everything its pages show."""
    fields: dict[str, Any] = {
        "claims": CLAIMS,
        "reviews": REVIEWS,
        "rounds": (A_ROUND,),
        "ideas": IDEAS,
        "references": (a_reference(),),
        "opening": THE_OPENING,
        "readings": LINES,
    }
    return an_opening_with(a_text(), **(fields | changes))


def some_work(
    sheet: Sequence[Shown] | None = (),
    standings: dict[str, Standing] | None = None,
    facts: dict[str, Any] | None = None,
    **changes: Any,
) -> Work:
    """The made-up opening as its pages are handed it: its check passing and its text ready to go, on an
    empty desk. `changes` change its records; `facts` what its text's conditions are worked out from. With
    `texts=()` no text of it is on its way out."""
    held = an_opening(**changes)
    standings = PASSES if standings is None else standings
    texts = tuple(
        text_now(some_facts(text, **({"claim_set": held, "standings": standings} | (facts or {}))), QUESTION)
        for text in held.texts
    )
    return Work(
        name=NAME,
        claim_set=held,
        trusts={one.claim: one for one in status(held, standings)},
        standings=standings,
        texts=texts,
        runs=RUNS,
        titles=TITLES,
        sheet=sheet,
    )


class SomeRuns:
    """The log of questions held in the test. With `broken` it cannot be read, and says that."""

    def __init__(self, runs: Mapping[str, Run] = RUNS, broken: str = "") -> None:
        self.held, self.broken = runs, broken

    def runs(self) -> Mapping[str, Run]:
        if self.broken:
            raise Broken(self.broken)
        return self.held


def on_disk(project: Project) -> None:
    """Write the made-up opening with everything its pages show into the project's folder."""
    texts.on_disk(project)
    project.store.write(ClaimSet(id=SET, claims=CLAIMS, checks=(COUNT,)))
    project.store.write_reviews(SET, REVIEWS)
    project.store.write_round(SET, A_ROUND)
    project.store.write_references(SET, (a_reference(),))
    for name, record in (("opening.json", THE_OPENING), ("readings.json", LINES)):
        (project.folder / name).write_text(written(record), encoding="utf-8")


def the_pages(
    project: Project,
    desk: MemoryDesk | None = None,
    runs: SomeRuns | None = None,
    manual: Manual | None = None,
) -> Pages:
    """The pages over that project, with the log of questions and the models' titles of this file."""
    return texts.the_pages(project, desk, runs=runs or SomeRuns(), titles=TITLES, manual=manual)
