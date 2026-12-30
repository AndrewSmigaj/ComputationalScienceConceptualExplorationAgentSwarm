"""Guards: the real first colleague round. Its records fit; its question shows the log, ideas and index."""

from __future__ import annotations

from pathlib import Path

from suite import app
from suite.colleagues import first
from suite.services.rounds import Rounds
from suite.store.claimsets import FileClaimSets
from suite.store.ledger import FileLedger
from suite.store.library import FileLibrary
from tests.support import MODEL, a_door

PROJECT = Path(__file__).resolve().parents[2]
OPENING, ROUND = "tasks/475edf736ec8", "round-1"
COLLEAGUES = ("fable", "opus-5-5")  # both, by the owner's answer (D17)


def the_rounds(tmp_path: Path) -> Rounds:
    """The real opening, round and runs, with a door that can send nothing."""
    door = a_door(tmp_path)
    real = type(door)(
        runner=door.runner,
        ledger=FileLedger(PROJECT / "runs"),
        models=dict.fromkeys(COLLEAGUES, door.models["small"]),
        yeses={},
        private=door.private,
        now=door.now,
    )
    store = FileClaimSets(PROJECT, app.CLAIM_SET_PARENTS, app.LAB_CLAIM_SETS)
    return Rounds(store, FileLibrary(PROJECT / app.LIBRARY), real)


def test_the_round_asks_the_two_colleagues_the_owner_named_and_its_records_fit(tmp_path: Path) -> None:
    sheet = the_rounds(tmp_path).sheet(OPENING, ROUND)
    assert tuple(one.question.model for one in sheet.heard) == COLLEAGUES
    assert sheet.problems == ()


def test_a_colleague_is_shown_the_openings_log_its_ideas_and_the_index_and_no_record_of_ours(
    tmp_path: Path,
) -> None:
    view = the_rounds(tmp_path).shown(OPENING)
    assert first.lacks(view) is None
    assert view.log.startswith("# Exploration log: how slowly can a monotone formula shrink?")
    assert view.ideas.startswith("14 ideas of run 1 ") and "\n\nR-14. A dial: " in view.ideas
    assert view.techniques.startswith("| Entry | Origin | Trust | Reach for it when |")
    sent = first.question(view, MODEL, "why").sent
    # Not the claims' records, what critics made of them, the lab's items, or what the files say of
    # themselves and of how our own agents are to use them.
    for kept_back in (
        "claims.json",
        "reviews.json",
        "attacked",
        "critic",
        "planted",
        "draft (waiting",
        "How an agent uses it",
    ):
        assert kept_back not in sent, kept_back
