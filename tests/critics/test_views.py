"""Guards: what a critic is shown. Each of the four views holds what its recipe is for and nothing else."""

from __future__ import annotations

from suite.critics.subjects import Claimed, Rests, Written
from suite.critics.views import Blind, Read, Scoped, Support, View, blind, read, scoped, view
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
# The same claim as it is laid before a recipe: each piece of evidence with what its check says of itself.
BY_HAND, SCRIPT, PAPER = TELLING.evidence
LAID = Claimed(
    claim=TELLING,
    rests=(
        Rests(evidence=BY_HAND),
        Rests(evidence=SCRIPT, declared="Counts the gears of every widget of up to five parts."),
        Rests(evidence=PAPER),
    ),
)
# What a critic of any kind is never shown of a claim: who we are to it and what we think of it.
NEVER = ("PLANTED-7", "slip of the second run", "answer-key", "Where the mistake is", "Refuted", "R-99")


def test_a_view_is_the_statement_and_the_numbered_steps() -> None:
    shown = view(LAID)
    assert shown == View(statement=TELLING.statement, steps=TELLING.proof)
    assert shown.proof == "Step 1. A widget of size 1 has one gear.\nStep 2. Adding a part adds a gear."
    assert view(Claimed(claim=a_claim())).proof == ""


def test_nothing_else_of_a_claim_is_in_its_view() -> None:
    told = view(LAID).model_dump_json()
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
    shown = blind(LAID)
    assert shown == Blind(
        question="How many gears can a widget of size n have at most?",
        wanted=("the bound at n = 7", "its growth rate"),
    )
    assert shown.numbered == "1. the bound at n = 7\n2. its growth rate"
    assert blind(Claimed(claim=a_claim())) == Blind()


def test_nothing_of_our_answer_is_in_a_blind_view() -> None:
    told = blind(LAID).model_dump_json()
    for kept_back in ("at most n gears", "3 + 4", "ln(5)", "0.0005", "one gear", "PLANTED-7", "Refuted"):
        assert kept_back not in told
    assert set(Blind.model_fields) == {"question", "wanted"}
    # The forecaster's view and the proof reader's share nothing: neither holds what the other is for.
    assert "How many gears can" not in view(LAID).model_dump_json()


def test_a_scoped_view_is_the_statement_its_steps_and_each_piece_of_evidence_as_it_describes_itself() -> None:
    assert scoped(LAID) == Scoped(
        statement=TELLING.statement,
        steps=TELLING.proof,
        supports=(
            Support(kind=Kind.BY_HAND, covers=Covers.PART, what="only the even sizes"),
            Support(
                kind=Kind.SCRIPT,
                covers=Covers.INSTANCES,
                what="sizes up to five",
                declared="Counts the gears of every widget of up to five parts.",
            ),
            Support(kind=Kind.LITERATURE, covers=Covers.WHOLE, source="B. Author (1990)", opened=False),
        ),
    )


def test_a_proof_in_lean_is_shown_as_the_file_is_written_with_the_theorems_it_is_checked_for() -> None:
    lean = Evidence(kind=Kind.LEAN, covers=Covers.PART, what="the bound for one part", check="gears")
    written = "theorem Gears.bound (n : Nat) : gears n <= n := by omega"
    rests = Rests(evidence=lean, declared="The gear bound.", theorems=("Gears.bound",), lean=written)
    (shown,) = scoped(Claimed(claim=a_claim(evidence=(lean,)), rests=(rests,))).supports
    assert (shown.declared, shown.theorems, shown.lean) == ("The gear bound.", ("Gears.bound",), written)


def test_nothing_else_of_a_claim_is_in_its_scoped_view() -> None:
    told = scoped(LAID).model_dump_json()
    # The name of a check is ours and says nothing of what the check does; a forecast is another recipe's.
    for kept_back in (*NEVER, "count-gears", "handbook", "How many gears can", "3 + 4", "ln(5)"):
        assert kept_back not in told
    assert set(Scoped.model_fields) == {"statement", "steps", "supports"}
    assert set(Support.model_fields) == {
        "kind", "covers", "what", "declared", "theorems", "lean", "source", "opened", "passages"
    }  # fmt: skip


def test_a_readers_view_is_the_text_and_nothing_of_any_claim() -> None:
    assert read(Written(text="A widget has gears.\n")) == Read(text="A widget has gears.\n")
    # A reader is not shown the question the text answers, also where one is laid out with the text.
    assert read(Written(text="A widget has gears.\n", question="How many gears?")) == Read(
        text="A widget has gears.\n"
    )
    assert set(Read.model_fields) == {"text"} and set(Written.model_fields) == {"text", "question"}
