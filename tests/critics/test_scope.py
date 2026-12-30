"""Guards: the recipe "scope". Its question is the claim beside what it rests on; it asks what goes beyond."""

from __future__ import annotations

from typing import Any

from suite.critics import scope
from suite.critics.recipe import question
from suite.critics.subjects import Claimed, Rests
from suite.critics.table import RECIPES
from suite.critics.views import Scoped, Support, scoped
from suite.domain.asking import Effort, Role
from suite.domain.claims import Covers, Evidence, Kind, Step
from suite.domain.reviews import Finding
from tests.support import A_PASSAGE, MODEL, a_claim

STEPS = (Step(n=1, text="A widget of size 1 has one gear."), Step(n=2, text="Adding a part adds a gear."))
BY_HAND = Support(kind=Kind.BY_HAND, covers=Covers.WHOLE)
SCRIPT = Support(
    kind=Kind.SCRIPT,
    covers=Covers.INSTANCES,
    what="sizes up to five",
    declared="Counts the gears of every widget of up to five parts.",
)
LEAN = Support(
    kind=Kind.LEAN,
    covers=Covers.PART,
    what="the bound for one part",
    declared="The gear bound.",
    theorems=("Gears.bound", "Gears.one"),
    lean="theorem Gears.bound (n : Nat) : gears n <= n := by omega\n",
)
PAPER = Support(kind=Kind.LITERATURE, covers=Covers.PART, what="the name", source="B. Author (1990)")
NOTE = Support(kind=Kind.HUB, covers=Covers.WHOLE, source="note 0123456789ab, by another account")
SHOWN = Scoped(
    statement="Every widget of size n has at most n gears.", steps=STEPS, supports=(BY_HAND, SCRIPT)
)


def test_the_question_is_the_claim_each_piece_of_its_evidence_and_the_argument_by_hand() -> None:
    asked = question(scope.RECIPE, SHOWN, MODEL, "About C1 of tasks/made-up.")
    assert (asked.role, asked.model, asked.effort) == (Role.CRITIC, "small", Effort.XHIGH)
    assert asked.system == scope.SYSTEM
    assert asked.prompt == (
        "THE CLAIM\nEvery widget of size n has at most n gears.\n\n"
        "WHAT IT RESTS ON\n"
        "Evidence 1. An argument by hand. Said to cover the whole claim.\n"
        "It is written out below, in numbered steps.\n\n"
        "Evidence 2. A script: a program that was run, and whose results were kept. "
        "Said to cover instances only: sizes up to five.\n"
        "What the script is declared to do: Counts the gears of every widget of up to five parts.\n\n"
        "THE ARGUMENT BY HAND, IN NUMBERED STEPS\n"
        "Step 1. A widget of size 1 has one gear.\nStep 2. Adding a part adds a gear.\n\n" + scope.TASK
    )
    assert asked.answer_schema is not None and "$defs" not in asked.answer_schema
    assert "made-up" not in asked.sent


BARE: dict[str, Any] = {
    "kind": Kind.LITERATURE,
    "covers": Covers.WHOLE,
    "source": "B. Author (1990)",
    "opened": True,
}


def test_a_source_that_was_opened_is_shown_with_the_passages_kept_from_it() -> None:
    read = Evidence(
        kind=Kind.LITERATURE,
        covers=Covers.WHOLE,
        source="B. Author (1990)",
        opened=True,
        reference="author-1990",
        passages=(1,),
    )
    laid = Claimed(claim=a_claim(evidence=(read,)), rests=(Rests(evidence=read, passages=(A_PASSAGE,)),))
    shown = scoped(laid)
    assert shown.supports[0].passages == (A_PASSAGE,)
    asked = scope.prompt(shown)
    assert (
        "Evidence 1. A published source. Said to cover the whole claim.\n"
        "The source: B. Author (1990)\n"
        "The source itself was opened and read.\n"
        'Kept from it, word for word (the abstract): "every widget of size n has at most n gears"\n\n'
    ) in asked
    # The critic is shown the words and where they stand, and not the name of any record of ours.
    assert "author-1990" not in asked
    by_eye = A_PASSAGE.model_copy(update={"shows": "at most n^2 gears"})
    seen = scope.prompt(shown.model_copy(update={"supports": (Support(**BARE, passages=(by_eye,)),)}))
    assert (
        '"every widget of size n has at most n gears"\nWhat the page shows there, read by eye: at most'
        in seen
    )


def test_each_kind_of_evidence_is_described_as_what_it_is() -> None:
    bare = Scoped(statement="A claim.", supports=(BY_HAND, LEAN, PAPER, NOTE))
    asked = scope.prompt(bare)
    assert (
        "Evidence 1. An argument by hand. Said to cover the whole claim.\nIt is not written out in" in asked
    )
    assert "THE ARGUMENT BY HAND" not in asked
    assert (
        "Evidence 2. A proof in Lean, checked by compiling the file. "
        "Said to cover a part of the claim: the bound for one part.\n"
        "What the file is declared to prove: The gear bound.\n"
        "The theorems it is checked for: Gears.bound, Gears.one\n"
        "The Lean file as it is written:\ntheorem Gears.bound (n : Nat) : gears n <= n := by omega\n\n"
    ) in asked
    assert (
        "Evidence 3. A published source. Said to cover a part of the claim: the name.\n"
        "The source: B. Author (1990)\n"
        "The source itself was not opened: it is known from a summary only.\n\n"
    ) in asked
    assert (
        "Evidence 4. A statement on a public research hub, by someone else. Said to cover the whole claim.\n"
        "Where: note 0123456789ab, by another account\n\n"
    ) in asked
    opened = scope.prompt(Scoped(statement="A claim.", supports=(PAPER.model_copy(update={"opened": True}),)))
    assert "The source itself was opened and read." in opened


def test_the_critic_is_not_told_whether_the_claim_says_more_and_takes_the_evidence_at_its_word() -> None:
    assert "not told whether the claim says more than its evidence covers" in scope.SYSTEM
    task = " ".join(scope.TASK.split())
    assert "You are not asked whether the evidence is right. Take each piece at its word" in task
    assert "says no more than its evidence covers: say so" in task and "do not invent one" in task


def test_it_is_shown_the_scoped_view_of_a_claim() -> None:
    assert scope.RECIPE.shows is scoped and scope.RECIPE.of is Claimed
    assert RECIPES["scope"] is scope.RECIPE


def test_a_reply_comes_to_an_objection_at_no_step_or_to_none() -> None:
    place = {"words": "Every widget", "covered": "Sizes up to five.", "would_read": "Every widget up to 5"}
    more = scope.Reply.model_validate({"working": "w", "verdict": "says more", "excess": [place, place]})
    one = "'Every widget': Sizes up to five. Would read: Every widget up to 5"
    assert more.said() == Finding(objects=True, text=f"{one}\n{one}")
    covered = scope.Reply.model_validate({"working": "w", "verdict": "covered", "excess": []})
    assert covered.said() == Finding(objects=False)


def test_the_answer_is_a_verdict_of_two_and_the_places_each_with_how_it_would_have_to_read() -> None:
    shape = question(scope.RECIPE, SHOWN, MODEL, "").answer_schema
    assert shape is not None
    assert shape["properties"]["verdict"]["enum"] == ["says more", "covered"]
    place = shape["properties"]["excess"]["items"]
    assert sorted(place["required"]) == ["covered", "words", "would_read"]
    assert sorted(shape["required"]) == ["excess", "verdict", "working"]
    assert shape["additionalProperties"] is False and place["additionalProperties"] is False


def test_a_claim_with_no_evidence_or_with_a_lean_file_that_is_not_there_cannot_be_asked_about() -> None:
    assert scope.RECIPE.lacks(SHOWN) is None
    assert "no evidence is recorded" in (scope.RECIPE.lacks(Scoped(statement="A bare claim.")) or "")
    gone = Scoped(statement="A claim.", supports=(LEAN.model_copy(update={"lean": " \n"}),))
    assert "the Lean file of one of its checks is not there" in (scope.RECIPE.lacks(gone) or "")
