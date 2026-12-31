"""Guards: the real experiments of the second hand-in trial. One model, the plan's order: the look `asker` on
the lab's text, the claims from the opened sources, then the text twice. Their records fit."""

from __future__ import annotations

from pathlib import Path

from suite.services.critique import Critique
from tests.critics.real import EXPERIMENTS, ITEMS, OPENING, STORE, the_lab
from tests.support import MODEL, a_door

CHECKING = "opus-5-5"  # the owner's choice for each look (D24)
CLAIMS, THE_TEXT, LAST = "hand-in-trial-2", "hand-in-trial-2-text", "hand-in-trial-2-last"
TEXT, QUESTION = "hand-in/trial-2/text.txt", "hand-in/question.txt"
LAB_TEXT, LAB_QUESTION = "texts/T-1.txt", "texts/T-1.question.txt"


def test_the_first_batch_asks_one_model_in_the_order_of_the_plan_and_its_records_fit(tmp_path: Path) -> None:
    board = the_lab(tmp_path, (CHECKING,)).board(CLAIMS)
    asked = [(one.recipe, one.claim_set, one.about, one.answers) for one in board.experiment.questions]
    assert asked == [
        ("asker", ITEMS, LAB_TEXT, LAB_QUESTION),  # the one text whose answer was written down beforehand
        ("scope", OPENING, "S13", ""),
        ("scope", OPENING, "S14", ""),
        ("scope", OPENING, "S15", ""),
        ("attack", OPENING, "S16", ""),
        ("scope", OPENING, "S16", ""),
    ]
    assert {one.model for one in board.experiment.questions} == {CHECKING}
    assert board.problems == ()


def test_the_text_is_read_alone_and_held_against_its_question_twice_and_the_records_fit(
    tmp_path: Path,
) -> None:
    lab = the_lab(tmp_path, (CHECKING,))
    for experiment in (THE_TEXT, LAST):  # the first cut, then the text as repaired after it
        board = lab.board(experiment)
        asked = [(one.recipe, one.claim_set, one.about, one.answers) for one in board.experiment.questions]
        assert asked == [("reader", OPENING, TEXT, ""), ("asker", OPENING, TEXT, QUESTION)]
        assert {one.model for one in board.experiment.questions} == {CHECKING}
        assert board.problems == ()


def test_every_question_of_them_can_be_laid_before_its_recipe_as_the_records_stand(tmp_path: Path) -> None:
    service = Critique(STORE, a_door(tmp_path))
    for experiment in (CLAIMS, THE_TEXT, LAST):
        for one in EXPERIMENTS.load(experiment).questions:
            # A dry run sends nothing; it is refused when the recipe lacks something of what it asks about.
            record = service.ask(
                one.recipe, one.claim_set, one.about, MODEL.key, answers=one.answers, dry_run=True
            )
            assert record.question.prompt, one.name


def test_the_hubs_question_is_in_what_the_asker_is_shown_and_not_in_what_the_reader_is(
    tmp_path: Path,
) -> None:
    service = Critique(STORE, a_door(tmp_path))
    question = (STORE.root / OPENING / QUESTION).read_text(encoding="utf-8").strip()
    asker = service.ask("asker", OPENING, TEXT, MODEL.key, answers=QUESTION, dry_run=True)
    reader = service.ask("reader", OPENING, TEXT, MODEL.key, dry_run=True)
    assert question and question in asker.question.prompt
    assert question not in reader.question.prompt
