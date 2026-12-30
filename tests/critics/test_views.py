"""Guards: what a critic is shown of a claim. A proof reader: statement, steps. A forecaster: the question."""

from __future__ import annotations

from suite.critics.views import Blind, View, blind, view
from suite.domain.claims import Covers, Evidence, Kind, Place, Step
from suite.domain.forecasts import Forecast, Quantity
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
    forecast=Forecast(
        question="How many gears can a widget of size n have at most?",
        quantities=(
            Quantity(name="the bound at n = 7", ours="3 + 4", within=0.0),
            Quantity(name="its growth rate", ours="ln(5)/ln(1.5)", within=0.0005),
        ),
    ),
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


def test_a_blind_view_is_the_question_and_the_names_of_the_numbers_wanted() -> None:
    shown = blind(TELLING)
    assert shown == Blind(
        question="How many gears can a widget of size n have at most?",
        wanted=("the bound at n = 7", "its growth rate"),
    )
    assert shown.numbered == "1. the bound at n = 7\n2. its growth rate"
    assert blind(a_claim()) == Blind()


def test_nothing_of_our_answer_is_in_a_blind_view() -> None:
    told = blind(TELLING).model_dump_json()
    for kept_back in ("at most n gears", "3 + 4", "ln(5)", "0.0005", "one gear", "PLANTED-7", "Refuted"):
        assert kept_back not in told
    assert set(Blind.model_fields) == {"question", "wanted"}
    # The forecaster's view and the proof reader's share nothing: neither holds what the other is for.
    assert "How many gears can" not in view(TELLING).model_dump_json()
