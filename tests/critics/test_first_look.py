"""Guards: the real first experiment. Its records fit; the forecasts it sends hold nothing of our answers."""

from __future__ import annotations

from pathlib import Path

from suite import app
from suite.critics import forecast
from suite.critics.recipe import question
from suite.critics.subjects import Claimed
from suite.critics.table import RECIPES
from suite.domain.forecasts import differences
from suite.services.critique import Critique
from suite.services.lab import Lab
from suite.store.claimsets import FileClaimSets
from suite.store.experiments import FileExperiments
from suite.store.ledger import FileLedger
from tests.support import MODEL, a_door

PROJECT = Path(__file__).resolve().parents[2]
ITEMS, OPENING = "critic-lab/planted", "tasks/475edf736ec8"
STORE = FileClaimSets(PROJECT, app.CLAIM_SET_PARENTS, app.LAB_CLAIM_SETS)
MODELS = ("fable", "opus", "sonnet")  # the plan's three: each was put the first question
REST = ("fable", "opus-5-5")  # the two the owner named for the rest, once two of the three had been declined


def the_lab(tmp_path: Path) -> Lab:
    """The real experiment, claims and runs, with a door that can send nothing."""
    door = a_door(tmp_path)
    real = type(door)(
        runner=door.runner,
        ledger=FileLedger(PROJECT / "runs"),
        models=dict.fromkeys((*MODELS, *REST), door.models["small"]),
        yeses={},
        private=door.private,
        now=door.now,
    )
    return Lab(FileExperiments(PROJECT / app.EXPERIMENTS), STORE, Critique(STORE, real))


def test_the_experiment_asks_what_the_owner_decided_and_its_records_fit(tmp_path: Path) -> None:
    board = the_lab(tmp_path).board("first-look")
    asked = [(one.recipe, one.claim_set, one.claim, one.model) for one in board.experiment.questions]
    # The first three, which were measured before the rest was asked for: one item put to each model.
    first = [("attack", ITEMS, "L-3", model) for model in MODELS]
    assert asked[:3] == first
    # The rest: every item and both forecasts, by each of the two models the owner named.
    attacks = {
        ("attack", ITEMS, item, model) for item in ("L-1", "L-2", "L-3", "L-4", "L-5") for model in REST
    }
    forecasts = {("forecast", OPENING, claim, model) for claim in ("S3", "S5") for model in REST}
    assert set(asked) == set(first) | attacks | forecasts and len(asked) == 16
    assert board.problems == ()


def test_every_question_of_it_can_be_asked_as_the_records_stand() -> None:
    experiment = FileExperiments(PROJECT / app.EXPERIMENTS).load("first-look")
    for one in experiment.questions:
        recipe = RECIPES[one.recipe]
        shown = recipe.shows(Claimed(claim=STORE.load(one.claim_set).claim(one.claim)))
        assert recipe.lacks(shown) is None, one.name


def test_a_forecast_of_ours_shows_the_question_and_none_of_our_answer() -> None:
    opening = STORE.load(OPENING)
    for name, kept_back in (
        (
            "S3",
            ("3.9694", "3.969", "ln 5", "ln(5)", "1.6", "8/5", "3/5", "2.7095", "3.419", "approach neither"),
        ),
        ("S5", ("at least p times", "is at least 1", "c = 1")),
    ):
        claim = opening.claim(name)
        assert claim.forecast is not None
        asked = question(
            forecast.RECIPE, forecast.RECIPE.shows(Claimed(claim=claim)), MODEL, f"About {name}."
        )
        assert claim.statement not in asked.sent
        assert [text for text in kept_back if text in asked.sent] == [], name
        assert [
            one.ours for one in claim.forecast.quantities if len(one.ours) > 1 and one.ours in asked.sent
        ] == []
        # Our own numbers, given back in order, agree with themselves.
        assert differences(claim.forecast, [one.value for one in claim.forecast.quantities]) == ()
