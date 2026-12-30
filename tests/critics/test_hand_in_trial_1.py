"""Guards: the real experiment of the first hand-in trial. Both models, the plan's order; its records fit."""

from __future__ import annotations

from pathlib import Path

from suite.services.critique import Critique
from tests.critics.real import EXPERIMENTS, ITEMS, OPENING, STORE, the_lab
from tests.support import MODEL, a_door

MODELS = ("fable", "opus-5-5")  # the two the owner named; every question goes to both
TEXT = "hand-in/trial-1/text.txt"
# The looks the text needs. Its other two claims are among the lab's items word for word, and are held
# against their evidence there.
THE_TEXT_NEEDS = (
    ("attack", "S1"),
    ("attack", "S3"),
    ("attack", "S4"),
    ("scope", "S1"),
    ("scope", "S4"),
    ("reader", TEXT),
)


def test_it_puts_every_question_to_both_models_in_the_order_of_the_plan_and_its_records_fit(
    tmp_path: Path,
) -> None:
    board = the_lab(tmp_path, MODELS).board("hand-in-trial-1")
    asked = [(one.recipe, one.claim_set, one.about, one.model) for one in board.experiment.questions]
    with_evidence = [claim.id for claim in STORE.load(ITEMS).claims if claim.evidence]
    is_scope_any_good = [("scope", ITEMS, item, model) for item in with_evidence for model in MODELS]
    the_looks = [(recipe, OPENING, about, model) for recipe, about in THE_TEXT_NEEDS for model in MODELS]
    assert len(with_evidence) == 9
    assert asked == is_scope_any_good + the_looks
    assert board.problems == ()


def test_every_question_of_it_can_be_laid_before_its_recipe_as_the_records_stand(tmp_path: Path) -> None:
    service = Critique(STORE, a_door(tmp_path))
    for one in EXPERIMENTS.load("hand-in-trial-1").questions:
        # A dry run sends nothing; it is refused when the recipe lacks something of what it is asked about.
        record = service.ask(one.recipe, one.claim_set, one.about, MODEL.key, dry_run=True)
        assert record.question.prompt, one.name


def test_the_two_claims_of_the_text_that_are_not_scoped_by_themselves_are_items_word_for_word() -> None:
    items, opening = STORE.load(ITEMS), STORE.load(OPENING)
    for item, claim in (("L-13", "S3"), ("L-8", "S11")):
        ours, theirs = opening.claim(claim), items.claim(item)
        assert (theirs.statement, theirs.proof) == (ours.statement, ours.proof)
        named_here = [one.model_copy(update={"declared_in": ""}) for one in theirs.evidence]
        assert named_here == list(ours.evidence), item
