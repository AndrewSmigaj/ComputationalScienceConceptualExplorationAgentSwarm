"""The lab's real records for the tests that guard them: the claims, the experiments and the runs as they
are in the project, behind a door that can send nothing."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

from suite import app
from suite.services.critique import Critique
from suite.services.lab import Lab
from suite.store.claimsets import FileClaimSets
from suite.store.experiments import FileExperiments
from suite.store.ledger import FileLedger
from tests.support import a_door

PROJECT = Path(__file__).resolve().parents[2]
ITEMS, OPENING = "critic-lab/planted", "tasks/475edf736ec8"
STORE = FileClaimSets(PROJECT, app.CLAIM_SET_PARENTS, app.LAB_CLAIM_SETS)
EXPERIMENTS = FileExperiments(PROJECT / app.EXPERIMENTS)


def the_lab(tmp_path: Path, models: Sequence[str]) -> Lab:
    """The real experiments, claims and runs. `models` are the keys the experiment names; each stands for
    a made-up model, and nothing can be sent."""
    door = a_door(tmp_path)
    real = type(door)(
        runner=door.runner,
        ledger=FileLedger(PROJECT / "runs"),
        models=dict.fromkeys(models, door.models["small"]),
        yeses={},
        private=door.private,
        now=door.now,
    )
    return Lab(EXPERIMENTS, STORE, Critique(STORE, real))
