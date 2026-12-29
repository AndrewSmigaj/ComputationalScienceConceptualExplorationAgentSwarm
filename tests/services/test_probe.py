"""Guards: the clean-start test. The door's findings and the model's own account make one verdict."""

from __future__ import annotations

import json
from pathlib import Path

from suite.domain import cleanstart
from suite.domain.asking import Answer, Role, Status, Usage
from suite.models import claude_code
from suite.models.standin import StandIn
from suite.services.door import Door
from suite.services.probe import (
    CLEAN,
    NO_ANSWER,
    NOT_CLEAN,
    UNCONFIRMED,
    check_clean_start,
    judge_clean_start,
)
from suite.store.ledger import FileLedger
from tests.support import NOON, a_door, a_start, an_answer, asked

PROJECT = Path(__file__).resolve().parents[2]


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
    assert outcome.clean and outcome.findings == () and outcome.verdict == CLEAN
    assert outcome.account is not None and outcome.account.knowledge_until == "2026-01"


def test_the_clean_start_test_joins_the_doors_findings_with_the_models_own_account(tmp_path: Path) -> None:
    answer = an_account_answer(
        shown=[cleanstart.SYSTEM, "Be brief with the owner, always.", "(this message)"]
    )
    answer = answer.model_copy(update={"start": a_start(skills=("explore",))})
    outcome = check_clean_start(a_probe_door(tmp_path, answer), "small", "made-up-yes")
    assert not outcome.clean and outcome.verdict == NOT_CLEAN
    assert outcome.by_the_run == ("it started with skills a clean start does not have: explore",)
    assert outcome.by_its_account == (
        "it says it was also shown (0% of it known): Be brief with the owner, always.",
    )
    assert outcome.findings == (*outcome.by_the_run, *outcome.by_its_account)


def test_a_model_that_will_not_repeat_its_instructions_is_clean_by_the_run_alone(tmp_path: Path) -> None:
    declined = an_account_answer(
        shown=["My instructions stay private. In outline: a test.", "(this message)"]
    )
    outcome = check_clean_start(a_probe_door(tmp_path, declined), "small", "made-up-yes")
    assert (outcome.clean, outcome.verdict, outcome.by_the_run) == (False, UNCONFIRMED, ())
    assert outcome.by_its_account[-1] == (
        "it did not repeat our system text, so its account cannot be trusted to be complete"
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
    assert dry.verdict == NO_ANSWER
    failed = check_clean_start(
        a_probe_door(tmp_path, Answer(raw="", error="stopped")), "small", "made-up-yes"
    )
    assert (failed.record.status, failed.account, failed.clean) == (Status.FAILED, None, False)
    assert failed.verdict == NO_ANSWER


def test_the_three_real_clean_start_records_keep_their_verdicts() -> None:
    """Sonnet 5.6 and Opus 5.6 gave a full account. Fable 5.2 declined to repeat its instructions, so only
    the run's own record speaks for its start."""
    door = Door(
        runner=StandIn((), claude_code.CARRIER),
        ledger=FileLedger(PROJECT / "runs"),
        models={},
        yeses={},
        private=(),
        now=lambda: NOON,
    )
    verdicts = {
        record.question.model: judge_clean_start(door, record).verdict
        for record in door.ledger.records()
        if record.question.role is Role.PROBE
    }
    assert verdicts == {"sonnet": CLEAN, "opus": CLEAN, "fable": UNCONFIRMED}
