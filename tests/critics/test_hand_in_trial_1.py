"""Guards: the real experiments of the first hand-in trial. The first: both models, the plan's order. The
second pass and the last look: Opus 5.5 alone, about what the repair changed. Their records fit."""

from __future__ import annotations

from pathlib import Path

from suite.services.critique import Critique
from tests.critics.real import EXPERIMENTS, ITEMS, OPENING, STORE, the_lab
from tests.support import MODEL, a_door

MODELS = ("fable", "opus-5-5")  # the two the owner named; every question of the first pass goes to both
CHECKING = "opus-5-5"  # the owner's choice for checking questions from the second pass on (D23)
FIRST, SECOND, LAST = "hand-in-trial-1", "hand-in-trial-1-second-pass", "hand-in-trial-1-last-look"
TEXT = "hand-in/trial-1/text.txt"
# The looks the text needs. Its other two claims were among the lab's items word for word when these were
# asked, and were held against their evidence there.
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
    board = the_lab(tmp_path, MODELS).board(FIRST)
    asked = [(one.recipe, one.claim_set, one.about, one.model) for one in board.experiment.questions]
    with_evidence = [claim.id for claim in STORE.load(ITEMS).claims if claim.evidence]
    is_scope_any_good = [("scope", ITEMS, item, model) for item in with_evidence for model in MODELS]
    the_looks = [(recipe, OPENING, about, model) for recipe, about in THE_TEXT_NEEDS for model in MODELS]
    assert len(with_evidence) == 9
    assert asked == is_scope_any_good + the_looks
    assert board.problems == ()


def test_the_second_pass_asks_one_model_about_what_the_repair_changed_and_its_records_fit(
    tmp_path: Path,
) -> None:
    lab = the_lab(tmp_path, (CHECKING,))
    board = lab.board(SECOND)
    asked = [(one.recipe, one.claim_set, one.about, one.model) for one in board.experiment.questions]
    changed = (("scope", "S11"), ("attack", "S12"), ("scope", "S12"), ("reader", TEXT))
    assert asked == [(recipe, OPENING, about, CHECKING) for recipe, about in changed]
    assert board.problems == ()
    # The text was made exact in two places after that reader's look, so the same model reads it once more.
    last = lab.board(LAST)
    assert [(one.recipe, one.about, one.model) for one in last.experiment.questions] == [
        ("reader", TEXT, CHECKING)
    ]
    assert last.problems == ()


def test_every_question_of_them_can_be_laid_before_its_recipe_as_the_records_stand(tmp_path: Path) -> None:
    service = Critique(STORE, a_door(tmp_path))
    for experiment in (FIRST, SECOND, LAST):
        for one in EXPERIMENTS.load(experiment).questions:
            # A dry run sends nothing; it is refused when the recipe lacks something of what it asks about.
            record = service.ask(one.recipe, one.claim_set, one.about, MODEL.key, dry_run=True)
            assert record.question.prompt, one.name


def test_the_claim_of_the_text_that_is_never_scoped_by_itself_is_an_item_word_for_word() -> None:
    """S3 is held against its evidence as item L-13. S11 was, as item L-8, until the repair restated it; it
    is scoped by itself in the second pass, and L-8 keeps the wording the first pass was asked about."""
    items, opening = STORE.load(ITEMS), STORE.load(OPENING)
    ours, theirs = opening.claim("S3"), items.claim("L-13")
    assert (theirs.statement, theirs.proof) == (ours.statement, ours.proof)
    assert [one.model_copy(update={"declared_in": ""}) for one in theirs.evidence] == list(ours.evidence)
    restated, as_it_stood = opening.claim("S11"), items.claim("L-8")
    assert "from depth 6 it is near" in as_it_stood.statement
    assert "at every depth from 6 to 40 it is near" in restated.statement
