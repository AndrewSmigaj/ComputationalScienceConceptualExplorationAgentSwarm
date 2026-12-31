"""Guards: the record of looks. A kept run is recorded once; a look that is in no review is named."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from suite import app
from suite.domain.asking import Answer, Role, RunRecord, Status
from suite.domain.claims import Step
from suite.domain.claimsets import NotThere
from suite.domain.experiments import Asked, Experiment
from suite.domain.forecasts import Forecast, Quantity
from suite.domain.keys import Entry
from suite.domain.reviews import Objection, Review
from suite.domain.shapes import written
from suite.services.looks import Looks, NotALook
from suite.store.claimsets import FileClaimSets
from suite.store.experiments import FileExperiments
from suite.store.ledger import FileLedger
from tests.critics.real import EXPERIMENTS, PROJECT, STORE
from tests.support import a_claim, a_claim_set, a_folder, a_key, a_question, a_record, an_answer

SET, ITEMS, LOOK = "tasks/made-up", "tasks/items", "a-look"
STEPS = (Step(n=1, text="A widget of size 1 has one gear."), Step(n=2, text="Adding a part adds a gear."))
HOW_MANY = Forecast(question="How many gears?", quantities=(Quantity(name="gears", ours="9", within=0.0),))
BOUND = a_claim(id="C1", proof=STEPS)
COUNT = a_claim(id="C2", statement="The widget of size 3 has 3 gears.", forecast=HOW_MANY)
SOUND = {
    "working": "w",
    "verdict": "sound",
    "weakest_step": 1,
    "objection": "",
    "test": "",
    "counterexample": "",
}
A_GAP = SOUND | {"verdict": "gap", "weakest_step": 2, "objection": "A lid is a part and has no gear."}
COVERED = {"working": "w", "verdict": "covered", "excess": []}
NINE = {"working": "w", "values": [9.0], "forms": ["9"]}
SCOPE_PART = (
    "whether the statement says more than its evidence covers (the look 'scope'); the proof was not shown"
)


def a_run(
    run_id: str, recipe: str, structured: dict[str, Any] | None, claim: str = "C1", **changes: Any
) -> RunRecord:
    """A kept run of one of the critics' recipes about a claim of the made-up opening, shown the claim's
    statement as it is worded now unless `prompt` says otherwise."""
    shown = BOUND if claim == "C1" else COUNT
    question = a_question(
        purpose=f"The recipe '{recipe}' (made up). About {claim} of {SET}. Question 1 of the experiment.",
        prompt=changes.pop("prompt", f"THE CLAIM\n{shown.statement}\n\nITS PROOF\nStep 1. ..."),
    )
    answer: Answer = changes.pop("answer", an_answer(structured=structured))
    return a_record(id=run_id, question=question, answer=answer, **changes)


def asked(run: str, recipe: str = "attack", claim: str = "C1", claim_set: str = SET) -> Asked:
    return Asked(recipe=recipe, claim_set=claim_set, claim=claim, model="small", run=run)


def looks(root: Path, questions: tuple[Asked, ...], *runs: RunRecord) -> Looks:
    """The made-up opening with two claims, one experiment that asked `questions`, and the kept `runs`."""
    a_folder(root)
    store = FileClaimSets(root, ("tasks",))
    store.write(a_claim_set(claims=(BOUND, COUNT)))
    experiments = FileExperiments(root / "lab" / "experiments")
    experiments.write(Experiment(version=1, id=LOOK, what="A look.", questions=questions))
    ledger = FileLedger(root / "runs")
    for run in runs:
        ledger.write(run)
    return Looks(store, experiments, ledger)


def test_a_look_that_found_nothing_is_written_into_the_reviews_of_its_claim(tmp_path: Path) -> None:
    service = looks(tmp_path, (asked("r1"), asked("r2", "scope")), a_run("r1", "attack", SOUND))
    recorded = service.record(SET, "C1", "r1")
    assert recorded == Review(claim="C1", by=Role.CRITIC, run="r1", wording=BOUND.wording)
    assert service.claim_sets.load(SET).reviews == (recorded,)


def test_a_look_by_a_recipe_that_reads_a_part_says_which_part(tmp_path: Path) -> None:
    service = looks(tmp_path, (), a_run("r1", "attack", SOUND), a_run("r2", "scope", COVERED))
    first, second = service.record(SET, "C1", "r1"), service.record(SET, "C1", "r2")
    assert (first.part, second.part) == ("", SCOPE_PART)
    assert service.claim_sets.load(SET).reviews == (first, second)


def test_what_a_critic_objected_to_is_recorded_as_open(tmp_path: Path) -> None:
    service = looks(tmp_path, (), a_run("r1", "attack", A_GAP))
    recorded = service.record(SET, "C1", "r1")
    assert recorded.objections == (Objection(text="A lid is a part and has no gear.", step=2),)


@pytest.mark.parametrize(
    ("run", "said"),
    [
        # It was shown another wording of the statement: it is no look at this one.
        (a_run("r1", "attack", SOUND, prompt="THE CLAIM\nEvery widget has at most n gears."),
         "was not shown C1 as it is worded now"),
        # A forecast is shown the question only; what its numbers cover of the claim is a judgement.
        (a_run("r1", "forecast", NINE), "the recipe 'forecast' does not read a claim's statement"),
        (a_run("r1", "attack", None, answer=an_answer(structured=None, text="Not JSON.")),
         "is not in the shape its recipe asked for"),
        (a_run("r1", "attack", SOUND, status=Status.FAILED), "gives no answer"),
        (a_run("r1", "attack", SOUND, answer=an_answer(structured=SOUND, declined="flagged")),
         "gives no answer: flagged"),
        (a_record(id="r1"), "was not asked by one of the critics' recipes"),
    ],
)  # fmt: skip
def test_a_run_that_is_no_look_at_the_claim_as_it_stands_is_refused(
    tmp_path: Path, run: RunRecord, said: str
) -> None:
    service = looks(tmp_path, (), run)
    with pytest.raises(NotALook, match=said):
        service.record(SET, "C1", "r1")
    assert service.claim_sets.load(SET).reviews == ()


def test_a_look_is_recorded_once_and_only_of_a_run_and_a_claim_that_are_there(tmp_path: Path) -> None:
    service = looks(tmp_path, (), a_run("r1", "attack", SOUND))
    service.record(SET, "C1", "r1")
    with pytest.raises(NotALook, match="the run 'r1' is already a review of C1"):
        service.record(SET, "C1", "r1")
    with pytest.raises(NotALook, match="there is no run 'r9' in runs/"):
        service.record(SET, "C1", "r9")
    with pytest.raises(NotThere, match="holds no claim 'C9'"):
        service.record(SET, "C9", "r1")
    assert len(service.claim_sets.load(SET).reviews) == 1


def test_a_look_that_was_asked_and_is_in_no_review_is_named_until_it_is_recorded(tmp_path: Path) -> None:
    questions = (asked("r1"), asked("r2", "scope"))
    service = looks(tmp_path, questions, a_run("r1", "attack", SOUND), a_run("r2", "scope", COVERED))
    assert service.unrecorded() == {
        SET: (
            f"the look 'attack' on C1 of {SET} by 'small' (run r1) is in no review; "
            f"record it with: suite look {SET} C1 r1",
            f"the look 'scope' on C1 of {SET} by 'small' (run r2) is in no review; "
            f"record it with: suite look {SET} C1 r2",
        )
    }
    service.record(SET, "C1", "r1")
    assert list(service.unrecorded()[SET]) == [
        f"the look 'scope' on C1 of {SET} by 'small' (run r2) is in no review; "
        f"record it with: suite look {SET} C1 r2"
    ]
    service.record(SET, "C1", "r2")
    assert service.unrecorded() == {}


def test_what_is_no_look_at_a_statement_asks_for_no_review(tmp_path: Path) -> None:
    """A forecast, a run that failed, a question not asked yet and a question whose run is not kept: none
    of them is a look that a review could be missing for."""
    questions = (
        asked("r1", "forecast", "C2"),
        asked("r2"),
        asked("", "scope"),
        asked("r4", "scope", "C2"),
    )
    runs = (a_run("r1", "forecast", NINE, "C2"), a_run("r2", "attack", SOUND, status=Status.FAILED))
    assert looks(tmp_path, questions, *runs).unrecorded() == {}


def test_a_look_at_one_of_the_labs_own_items_is_scored_by_the_key_and_is_no_review(tmp_path: Path) -> None:
    service = looks(tmp_path, (asked("r1", claim_set=ITEMS),), a_run("r1", "attack", SOUND))
    store = service.claim_sets
    assert isinstance(store, FileClaimSets)
    a_folder(tmp_path, ITEMS)
    store.write(a_claim_set(id=ITEMS, claims=(BOUND,)))
    assert list(service.unrecorded()) == [ITEMS]
    key = a_key(Entry(item="C1", drawn_from="a made-up claim", rests_on="a proof"), to=ITEMS)
    (a_folder(tmp_path, "tasks/keys") / "key.json").write_text(written(key), encoding="utf-8")
    assert service.unrecorded() == {}


def test_every_look_the_real_experiments_asked_is_in_the_real_reviews() -> None:
    """The fault this was built for: five looks of the second hand-in trial were asked, answered and never
    recorded (found on 2026-12-31). The real records are held to it in the fast suite."""
    assert Looks(STORE, EXPERIMENTS, FileLedger(PROJECT / app.RUNS)).unrecorded() == {}
