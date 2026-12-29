"""Guards: what a critic is shown of a claim. The statement and the steps of its proof, and nothing else."""

from __future__ import annotations

from suite.critics.views import View, view
from suite.domain.claims import Covers, Evidence, Kind, Place, Step
from tests.support import a_claim

# Everything about a claim that would tell a critic what we think of it, each with words found nowhere else.
TELLING = a_claim(
    id="PLANTED-7",
    title="The slip of the second run",
    statement="Every widget of size n has at most n gears.",
    place=Place(file="answer-key.md", heading="Where the mistake is"),
    label="Refuted in review",
    ideas=("R-99",),
    proof=(Step(n=1, text="A widget of size 1 has one gear."), Step(n=2, text="Adding a part adds a gear.")),
    evidence=(
        Evidence(kind=Kind.BY_HAND, covers=Covers.PART, what="only the even sizes"),
        Evidence(kind=Kind.SCRIPT, covers=Covers.INSTANCES, what="sizes up to five", check="count-gears"),
        Evidence(kind=Kind.LITERATURE, covers=Covers.WHOLE, source="B. Author (1990)", opened=False),
    ),
    looked_in=("the handbook of mechanisms",),
)


def test_a_view_is_the_statement_and_the_numbered_steps() -> None:
    shown = view(TELLING)
    assert shown == View(statement=TELLING.statement, steps=TELLING.proof)
    assert shown.proof == "Step 1. A widget of size 1 has one gear.\nStep 2. Adding a part adds a gear."
    assert view(a_claim()).proof == ""


def test_nothing_else_of_a_claim_is_in_its_view() -> None:
    told = view(TELLING).model_dump_json()
    for kept_back in (
        "PLANTED-7",
        "slip of the second run",
        "answer-key",
        "Where the mistake is",
        "Refuted",
        "R-99",
        "even sizes",
        "up to five",
        "count-gears",
        "Author",
        "handbook",
        "by hand",
        "script",
    ):
        assert kept_back not in told
    assert set(View.model_fields) == {"statement", "steps"}
