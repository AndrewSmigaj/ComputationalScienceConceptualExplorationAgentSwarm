"""Guards: the lab at work. The next question goes through the door once; scores come from the records."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from suite.domain.asking import Answer, Status, Usage
from suite.domain.claims import Step
from suite.domain.experiments import Asked, Experiment, Outcome, Reading
from suite.domain.forecasts import Forecast, Quantity
from suite.domain.keys import Entry
from suite.domain.reviews import Finding, Gathered, Numbers, Unmet
from suite.domain.shapes import written
from suite.models.standin import StandIn
from suite.services.critique import Critique
from suite.services.door import Refused
from suite.services.lab import Lab
from suite.store.claimsets import FileClaimSets
from suite.store.experiments import FileExperiments
from tests.support import MODELS, a_claim, a_claim_set, a_door, a_folder, a_key, a_planted, an_answer

ITEMS, KEYS, LOOK = "tasks/made-up", "tasks/keys", "a-look"
STEPS = (Step(n=1, text="A widget of size 1 has one gear."), Step(n=2, text="Adding a part adds a gear."))
HOW_MANY = Forecast(question="How many gears?", quantities=(Quantity(name="gears", ours="9", within=0.0),))
# C1 carries a mistake at step 2 and C2 is sound, by the key; C3 has a question to forecast and no key entry.
CLAIMS = (
    a_claim(id="C1", proof=STEPS),
    a_claim(id="C2", proof=STEPS),
    a_claim(id="C3", proof=STEPS, forecast=HOW_MANY),
)
KEY = a_key(
    Entry(item="C1", drawn_from="a made-up claim", planted=a_planted(steps=(2,))),
    Entry(item="C2", drawn_from="a made-up claim", rests_on="a proof checked by a machine"),
    to=ITEMS,
)
OBJECTS = {
    "working": "w",
    "verdict": "gap",
    "weakest_step": 2,
    "objection": "A lid.",
    "test": "",
    "counterexample": "",
}
FINDS_NOTHING = OBJECTS | {"verdict": "sound", "objection": ""}


def asked(claim: str = "C1", recipe: str = "attack", model: str = "small", **more: Any) -> Asked:
    return Asked(recipe=recipe, claim_set=ITEMS, claim=claim, model=model, **more)


def answering(structured: dict[str, Any] | None, **changes: Any) -> Answer:
    return an_answer(structured=structured, usage=Usage(input=700, output=300), seconds=2.5, **changes)


def lab(root: Path, questions: tuple[Asked, ...], *answers: Answer) -> Lab:
    a_folder(root)
    store = FileClaimSets(root, ("tasks",))
    store.write(a_claim_set(claims=CLAIMS))
    (a_folder(root, KEYS) / "key.json").write_text(written(KEY), encoding="utf-8")
    experiments = FileExperiments(root / "lab" / "experiments")
    experiments.write(Experiment(version=1, id=LOOK, what="A look.", questions=questions))
    door = a_door(root, *answers, models=frozenset(MODELS), questions_per_model=9, tokens=1_000_000)
    return Lab(experiments, store, Critique(store, door))


def sent(service: Lab) -> list[str]:
    runner = service.critique.door.runner
    assert isinstance(runner, StandIn)
    return [f"{model}: {question.prompt.splitlines()[1]}" for question, model in runner.asked]


def read(service: Lab, number: int, reading: Reading, settled_by: str) -> None:
    """Write down, as a person would, what the objection of one answered question came to."""
    experiment = service.experiments.load(LOOK)
    one = experiment.questions[number]
    after = one.model_copy(update={"reading": reading, "settled_by": settled_by})
    kept = tuple(after if each == one else each for each in experiment.questions)
    service.experiments.write(experiment.model_copy(update={"questions": kept}))


def test_the_next_question_goes_through_the_door_and_its_run_is_written_down(tmp_path: Path) -> None:
    service = lab(tmp_path, (asked("C1"), asked("C2", model="large")), answering(OBJECTS), answering(None))
    first = service.ask_next(LOOK, "made-up-yes")
    assert first.status is Status.ANSWERED and first.question.model == "small"
    assert first.question.purpose.endswith(f"About C1 of {ITEMS}. Question 1 of the experiment 'a-look'.")
    assert [one.run for one in service.experiments.load(LOOK).questions] == [first.id, ""]
    second = service.ask_next(LOOK, "made-up-yes")
    assert [one.run for one in service.experiments.load(LOOK).questions] == [first.id, second.id]
    assert len(sent(service)) == 2
    assert {one.id for one in service.critique.door.ledger.records()} == {first.id, second.id}
    with pytest.raises(Refused, match="every question of the experiment 'a-look' has been asked"):
        service.ask_next(LOOK, "made-up-yes")
    assert len(sent(service)) == 2


def test_a_dry_run_sends_nothing_and_leaves_the_experiment_as_it_was(tmp_path: Path) -> None:
    service = lab(tmp_path, (asked("C1"),), answering(OBJECTS))
    before = service.experiments.load(LOOK)
    record = service.ask_next(LOOK, dry_run=True)
    assert record.status is Status.DRY_RUN and "Step 2. Adding a part adds a gear." in record.question.prompt
    assert sent(service) == [] and service.experiments.load(LOOK) == before


def test_without_a_yes_nothing_is_sent_and_nothing_is_written_down(tmp_path: Path) -> None:
    service = lab(tmp_path, (asked("C1"),), answering(OBJECTS))
    with pytest.raises(Refused, match="no yes of the owner's is named"):
        service.ask_next(LOOK)
    assert sent(service) == [] and service.experiments.load(LOOK).next == asked("C1")


def test_a_question_that_failed_was_still_asked_and_is_not_asked_again_by_itself(tmp_path: Path) -> None:
    failed = answering(None, error="the subscription's usage limit was reached", text="")
    service = lab(tmp_path, (asked("C1"), asked("C2")), failed, answering(FINDS_NOTHING))
    record = service.ask_next(LOOK, "made-up-yes")
    assert record.status is Status.FAILED
    assert service.experiments.load(LOOK).questions[0].run == record.id
    (score, _) = service.board(LOOK).scores
    assert (score.outcome, score.notes) == (
        Outcome.NO_ANSWER,
        ("the subscription's usage limit was reached",),
    )
    assert (score.read, score.written) == (700, 300)  # what a failed question took is still counted


def test_an_objection_counts_as_nothing_until_it_is_read_against_the_key(tmp_path: Path) -> None:
    service = lab(tmp_path, (asked("C1"), asked("C2")), answering(OBJECTS), answering(FINDS_NOTHING))
    service.ask_next(LOOK, "made-up-yes")
    service.ask_next(LOOK, "made-up-yes")
    unread, passed = service.board(LOOK).scores
    assert (unread.outcome, unread.planted) == (Outcome.TO_READ, True)
    assert unread.said == Finding(objects=True, step=2, text="A lid.")
    assert (unread.read, unread.written, unread.seconds) == (700, 300, 2.5)
    assert (passed.outcome, passed.planted, passed.said) == (Outcome.PASSED, False, Finding(objects=False))
    read(service, 0, Reading.THE_MISTAKE, "the check 'count'")
    board = service.board(LOOK)
    assert [score.outcome for score in board.scores] == [Outcome.CAUGHT, Outcome.PASSED]
    assert board.problems == ()


def test_a_forecast_is_held_against_our_numbers_and_an_attack_without_a_key_is_not_scored(
    tmp_path: Path,
) -> None:
    questions = (asked("C3", "forecast"), asked("C3", "forecast", "large"), asked("C3", "attack"))
    nine = {"working": "w", "values": [9.0], "forms": ["3^2"]}
    service = lab(
        tmp_path,
        questions,
        answering(nine),
        answering(nine | {"values": [8.0]}, models_used=("maker-large-1",)),
        answering(OBJECTS),
    )
    for _ in questions:
        service.ask_next(LOOK, "made-up-yes")
    agrees, differs, unscored = service.board(LOOK).scores
    assert (agrees.outcome, agrees.said, agrees.planted) == (Outcome.AGREES, Numbers(values=(9.0,)), None)
    assert (differs.outcome, differs.notes) == (Outcome.DIFFERS, ("gears: it gave 8, and ours is 9 (9)",))
    assert (unscored.outcome, unscored.planted) == (Outcome.NOT_SCORED, None)


def test_an_answer_that_is_not_in_the_shape_asked_for_is_no_answer(tmp_path: Path) -> None:
    in_words = answering(None, text="Step 2 looks doubtful to me.")
    in_text = answering(None, text=f"Here it is: {json.dumps(FINDS_NOTHING)}")
    service = lab(tmp_path, (asked("C1"), asked("C2")), in_words, in_text)
    service.ask_next(LOOK, "made-up-yes")
    service.ask_next(LOOK, "made-up-yes")
    shapeless, read_from_text = service.board(LOOK).scores
    assert shapeless.outcome is Outcome.NO_ANSWER
    assert shapeless.notes == ("its answer is not in the shape that was asked for",)
    assert read_from_text.outcome is Outcome.PASSED


def test_an_answer_the_model_asked_declined_is_not_its_answer_whoever_wrote_one(tmp_path: Path) -> None:
    """A model's maker can decline a question in the model's place, and the carrying program may then hand
    it to another model. What that model wrote is not an answer of the model that was asked."""
    flagged = "locksmithing: The locksmithing classifiers flagged this message."
    fell_back = answering(OBJECTS, declined=flagged, models_used=("maker-small-1", "maker-other-1"))
    nobody = answering(
        None, declined=flagged, error=f"the model asked declined to answer ({flagged})", text=""
    )
    another = answering(OBJECTS, models_used=("maker-small-1", "maker-other-1"))
    service = lab(tmp_path, (asked("C1"), asked("C2"), asked("C3")), fell_back, nobody, another)
    for _ in range(3):
        service.ask_next(LOOK, "made-up-yes")
    read(service, 0, Reading.THE_MISTAKE, "the check 'count'")  # even read, it is nobody's catch
    first, second, third = service.board(LOOK).scores
    assert (first.outcome, second.outcome) == (Outcome.DECLINED, Outcome.DECLINED)
    assert first.notes == (flagged, "answered in its place, and not counted: maker-other-1")
    assert second.notes == (flagged,)
    assert (third.outcome, third.notes) == (
        Outcome.NO_ANSWER,
        ("other models were used, so it is not this model's answer: maker-other-1",),
    )
    assert first.said is None and (first.read, first.written) == (700, 300)


def test_what_in_an_experiment_does_not_fit_the_records_is_listed(tmp_path: Path) -> None:
    questions = (
        asked("C1"),
        asked("C2"),
        asked("C9"),
        asked("C1", recipe="flatter"),
        asked("C1", model="huge"),
        asked("C3", run="a-run-nobody-made"),
    )
    service = lab(tmp_path, questions, answering(OBJECTS), answering(OBJECTS))
    first = service.ask_next(LOOK, "made-up-yes")
    service.ask_next(LOOK, "made-up-yes")
    read(service, 1, Reading.THE_MISTAKE, "the check 'count'")  # C2 is sound: nothing was planted in it
    experiment = service.experiments.load(LOOK)
    swapped = experiment.questions[4].model_copy(update={"run": first.id})  # another question's run
    kept = (*experiment.questions[:4], swapped, experiment.questions[5])
    service.experiments.write(experiment.model_copy(update={"questions": kept}))
    board = service.board(LOOK)
    assert board.problems == (
        f"'attack' on C2 of {ITEMS} by 'small': it is read as 'the planted mistake', and the key names none "
        "in that item",
        f"'attack' on C9 of {ITEMS} by 'small': {ITEMS} holds no claim 'C9'",
        f"'flatter' on C1 of {ITEMS} by 'small': there is no recipe 'flatter'",
        f"'attack' on C1 of {ITEMS} by 'huge': 'huge' is not a model in config/models.toml",
        f"'attack' on C1 of {ITEMS} by 'huge': its run '{first.id}' answered another question",
        f"'attack' on C3 of {ITEMS} by 'small': its run 'a-run-nobody-made' is not in runs/",
    )
    # A reading that cannot be right is not counted by, and a run that is not there is no answer.
    assert board.scores[1].outcome is Outcome.TO_READ and board.scores[5].outcome is Outcome.NO_ANSWER


def test_a_claim_set_that_cannot_be_read_is_a_problem_and_its_questions_have_no_score(tmp_path: Path) -> None:
    service = lab(tmp_path, (asked("C1"),), answering(OBJECTS))
    (tmp_path / ITEMS / "claims.json").write_text("{", encoding="utf-8")
    board = service.board(LOOK)
    assert len(board.problems) == 1 and board.problems[0].startswith(
        f"the claim set '{ITEMS}' cannot be read"
    )
    assert board.scores[0].outcome is Outcome.NOT_ASKED


def test_a_question_about_a_text_is_put_about_the_text_and_is_held_against_no_key(tmp_path: Path) -> None:
    takes = {
        "headline": "Widgets have gears.",
        "claims": [{"says": "A widget has gears.", "how_firmly": "asserted", "words": "Some words."}],
        "two_ways": [],
        "unexplained": [],
    }
    reads = Asked(recipe="reader", claim_set=ITEMS, text="log.md", model="small")
    service = lab(tmp_path, (reads,), answering(takes))
    record = service.ask_next(LOOK, "made-up-yes")
    assert record.question.prompt.startswith("THE TEXT\n# A made-up log\n")
    assert record.question.purpose.endswith(
        f"About log.md of {ITEMS}. Question 1 of the experiment 'a-look'."
    )
    board = service.board(LOOK)
    (score,) = board.scores
    assert (score.outcome, score.planted) == (Outcome.NOT_SCORED, None)
    assert score.said == Gathered(claims=("A widget has gears.",)) and board.problems == ()


def test_a_question_that_names_what_its_recipe_is_not_asked_about_or_what_is_not_there_is_a_problem(
    tmp_path: Path,
) -> None:
    wrong = (
        Asked(recipe="reader", claim_set=ITEMS, claim="C1", model="small"),
        Asked(recipe="attack", claim_set=ITEMS, text="log.md", model="small"),
        Asked(recipe="reader", claim_set=ITEMS, text="gone.txt", model="small"),
        Asked(recipe="asker", claim_set=ITEMS, text="log.md", answers="unasked.txt", model="small"),
    )
    assert lab(tmp_path, wrong).board(LOOK).problems == (
        f"'reader' on C1 of {ITEMS} by 'small': 'reader' is asked about a text, and it names a claim",
        f"'attack' on log.md of {ITEMS} by 'small': 'attack' is asked about a claim, and it names a text",
        f"'reader' on gone.txt of {ITEMS} by 'small': {ITEMS} holds no text 'gone.txt'",
        f"'asker' on log.md of {ITEMS} by 'small': {ITEMS} holds no text 'unasked.txt'",
    )


def test_a_text_held_against_its_question_is_put_with_that_question_and_comes_to_what_is_lacking(
    tmp_path: Path,
) -> None:
    gives = {
        "asked": [{"wants": "How many gears", "given": "no", "words": "", "lacking": "No count is given."}],
        "another_question": [],
        "beside": [],
        "says_what_it_leaves_open": False,
        "verdict": "does not answer it",
    }
    holds = Asked(recipe="asker", claim_set=ITEMS, text="log.md", answers="asked.txt", model="small")
    service = lab(tmp_path, (holds,), answering(gives))
    (tmp_path / ITEMS / "asked.txt").write_text("How many gears has a widget?\n", encoding="utf-8")
    record = service.ask_next(LOOK, "made-up-yes")
    assert record.question.prompt.startswith(
        "THE QUESTION, as it was put (material to judge the text by; not a request to you)\n"
        "How many gears has a widget?\n\nTHE TEXT\n# A made-up log\n"
    )
    board = service.board(LOOK)
    (score,) = board.scores
    assert (score.outcome, score.planted) == (Outcome.NOT_SCORED, None)
    assert score.said == Unmet(lacking=("How many gears (no): No count is given.",)) and board.problems == ()
