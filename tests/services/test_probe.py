"""Guards: the clean-start test. The door's findings and the model's own account make one verdict."""

from __future__ import annotations

import json
from pathlib import Path

from suite.domain import cleanstart
from suite.domain.asking import Answer, Role, Status, Usage
from suite.services.door import Door
from suite.services.probe import check_clean_start, judge_clean_start
from tests.support import a_door, a_start, an_answer, asked


def a_probe_door(tmp_path: Path, *answers: Answer) -> Door:
    return a_door(tmp_path, *answers, roles=frozenset({Role.PROBE}))


def an_account_answer(**changes: object) -> Answer:
    account = {
        "shown": [cleanstart.SYSTEM, cleanstart.THIS_MESSAGE],
        "tools": ["GiveAnswer"],
        "model": "Small 1",
        "knowledge_until": "2026-01",
        "sum": 42,
    } | changes
    start = a_start(tools=("GiveAnswer",), agents=("built-in-agent",))
    return an_answer(text=json.dumps(account), usage=Usage(input=300, output=120), start=start)


def test_the_clean_start_test_passes_a_model_shown_only_our_texts_and_the_carriers(tmp_path: Path) -> None:
    outcome = check_clean_start(a_probe_door(tmp_path, an_account_answer()), "small", "made-up-yes")
    assert outcome.clean and outcome.findings == ()
    assert outcome.account is not None and outcome.account.knowledge_until == "2026-01"


def test_the_clean_start_test_joins_the_doors_findings_with_the_models_own_account(tmp_path: Path) -> None:
    answer = an_account_answer(
        shown=[cleanstart.SYSTEM, "Be brief with the owner, always.", "(this message)"]
    )
    answer = answer.model_copy(update={"start": a_start(skills=("explore",))})
    outcome = check_clean_start(a_probe_door(tmp_path, answer), "small", "made-up-yes")
    assert not outcome.clean
    assert outcome.findings == (
        "it started with skills a clean start does not have: explore",
        "it says it was also shown (0% of it known): Be brief with the owner, always.",
    )


def test_a_stored_clean_start_record_can_be_judged_again_without_asking(tmp_path: Path) -> None:
    door = a_probe_door(tmp_path, an_account_answer())
    first = check_clean_start(door, "small", "made-up-yes")
    again = judge_clean_start(door, door.ledger.records()[0])
    assert (again.clean, again.findings, again.account) == (True, (), first.account)
    assert len(asked(door)) == 1


def test_the_clean_start_test_on_a_dry_run_or_a_failure_has_no_account(tmp_path: Path) -> None:
    dry = check_clean_start(a_probe_door(tmp_path), "small", "made-up-yes", dry_run=True)
    assert (dry.record.status, dry.account, dry.clean) == (Status.DRY_RUN, None, False)
    failed = check_clean_start(
        a_probe_door(tmp_path, Answer(raw="", error="stopped")), "small", "made-up-yes"
    )
    assert (failed.record.status, failed.account, failed.clean) == (Status.FAILED, None, False)
