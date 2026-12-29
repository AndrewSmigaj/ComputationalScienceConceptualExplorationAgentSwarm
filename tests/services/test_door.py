"""Guards: the one door to models. It refuses, writes every question down, and never sends on a dry run."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from suite.domain import cleanstart
from suite.domain.asking import PRIVATE as MARK
from suite.domain.asking import Answer, Role, Status, Usage, private_hits
from suite.models.standin import StandIn
from suite.services import Door, Refused, check_clean_start, judge_clean_start, remove_private_strings
from suite.store.ledger import FileLedger
from tests.support import CARRIER, MODEL, MODELS, NOON, PRIVATE, a_question, a_start, a_yes, an_answer


def a_door(
    tmp_path: Path, *answers: Answer, private: tuple[str, ...] = PRIVATE, **yes_changes: object
) -> Door:
    yes = a_yes(**yes_changes)
    return Door(
        runner=StandIn(answers, CARRIER),
        ledger=FileLedger(tmp_path / "runs"),
        models=MODELS,
        yeses={yes.id: yes},
        private=private,
        now=lambda: NOON,
    )


def asked(door: Door) -> list[str]:
    assert isinstance(door.runner, StandIn)
    return [model_name for _, model_name in door.runner.asked]


def test_an_answered_question_is_written_down_with_everything_about_it(tmp_path: Path) -> None:
    door = a_door(tmp_path, an_answer())
    record = door.ask(a_question(), "made-up-yes")
    assert asked(door) == [MODEL.name]
    assert (record.status, door.findings(record)) == (Status.ANSWERED, ())
    assert (record.id, record.model_name, record.yes) == (
        "20260102-120000-critic-small",
        "maker-small-1",
        "made-up-yes",
    )
    assert record.at == "2026-01-02T12:00:00-08:00"
    assert record.estimate > record.spent == 100
    assert door.ledger.records() == [record]


def test_a_dry_run_sends_nothing_and_leaves_the_question_to_be_read(tmp_path: Path) -> None:
    door = a_door(tmp_path, an_answer())
    record = door.ask(a_question(), "made-up-yes", dry_run=True)
    assert asked(door) == []
    assert (record.status, record.answer) == (Status.DRY_RUN, None)
    preview = json.loads((tmp_path / "runs" / "previews" / f"{record.id}.json").read_text(encoding="utf-8"))
    assert preview["question"]["system"] == "You check one claim."
    assert preview["question"]["prompt"] == "Is step 2 justified?"
    assert door.ledger.records() == []


def test_a_question_holding_a_private_string_is_not_sent_and_not_written_down(tmp_path: Path) -> None:
    door = a_door(tmp_path, an_answer())
    with pytest.raises(Refused) as stop:
        door.ask(a_question(prompt="Jordan Example thinks step 2 fails."), "made-up-yes")
    assert "private string number 1" in str(stop.value) and private_hits(str(stop.value), PRIVATE) == []
    assert asked(door) == []
    assert not (tmp_path / "runs").exists()


def test_a_dry_run_of_a_question_holding_a_private_string_is_refused_too(tmp_path: Path) -> None:
    door = a_door(tmp_path)
    with pytest.raises(Refused):
        door.ask(a_question(system="See /home/jexample/notes."), "made-up-yes", dry_run=True)
    assert not (tmp_path / "runs").exists()


def test_a_question_without_a_yes_is_not_sent(tmp_path: Path) -> None:
    door = a_door(tmp_path, an_answer())
    with pytest.raises(Refused, match="no yes of the owner's is named"):
        door.ask(a_question(), "a-yes-nobody-gave")
    assert asked(door) == []
    assert not (tmp_path / "runs").exists()


def test_nothing_is_sent_while_the_private_list_is_missing(tmp_path: Path) -> None:
    door = a_door(tmp_path, an_answer(), private=())
    with pytest.raises(Refused, match="the list of private strings is missing or empty"):
        door.ask(a_question(), "made-up-yes")
    assert asked(door) == []


def test_the_door_stops_at_the_limits_of_a_yes(tmp_path: Path) -> None:
    door = a_door(tmp_path, an_answer(), an_answer(), an_answer(), questions_per_model=2)
    door.ask(a_question(), "made-up-yes")
    door.ask(a_question(), "made-up-yes")
    with pytest.raises(Refused, match="covers 2 question"):
        door.ask(a_question(), "made-up-yes")
    assert len(asked(door)) == 2


def test_tokens_spent_add_up_until_the_yes_is_used(tmp_path: Path) -> None:
    costly = an_answer(usage=Usage(input=3_000, output=5_600))
    door = a_door(tmp_path, costly, an_answer(), questions_per_model=5, tokens=9_000)
    door.ask(a_question(), "made-up-yes")
    with pytest.raises(Refused, match="8600 are spent"):
        door.ask(a_question(), "made-up-yes")
    assert len(asked(door)) == 1


def test_a_failed_question_is_written_down_as_failed(tmp_path: Path) -> None:
    door = a_door(tmp_path, Answer(raw="half a line", error="the run ended without a result"))
    record = door.ask(a_question(), "made-up-yes")
    assert record.status is Status.FAILED
    assert record.answer is not None and record.answer.raw == "half a line"
    assert door.ledger.records() == [record]


def test_a_start_that_was_not_clean_is_found_in_the_record(tmp_path: Path) -> None:
    door = a_door(tmp_path, an_answer(start=a_start(tools=("Bash",)), usage=Usage(input=4_000, output=10)))
    record = door.ask(a_question(), "made-up-yes")
    found = door.findings(door.ledger.records()[0])
    assert record.status is Status.ANSWERED and len(found) == 2
    assert found[0] == "it started with tools a clean start does not have: Bash"
    assert found[1].startswith("it read 4000 tokens, and a clean start reads at most ")


def test_private_strings_in_an_answer_are_found_and_never_written_down(tmp_path: Path) -> None:
    door = a_door(tmp_path, an_answer(text="You are Jordan Example.", raw='{"cwd": "/home/jexample/room"}'))
    record = door.ask(a_question(), "made-up-yes")
    assert door.findings(record) == ("its answer held a private string (removed before it was written down)",)
    assert record.answer is not None and record.answer.text == f"You are {MARK}."
    for written in (tmp_path / "runs").rglob("*.*"):
        assert private_hits(written.read_text(encoding="utf-8"), PRIVATE) == []


def test_records_are_cleaned_again_when_the_private_list_has_grown(tmp_path: Path) -> None:
    door = a_door(tmp_path, an_answer(text="Ask Robin Sample.", raw="Robin Sample"), an_answer())
    door.ask(a_question(), "made-up-yes")
    door.ask(a_question(), "made-up-yes")
    grown = (*PRIVATE, "Robin Sample")
    assert remove_private_strings(door.ledger, grown) == ["20260102-120000-critic-small"]
    for written in (tmp_path / "runs").rglob("*.*"):
        assert private_hits(written.read_text(encoding="utf-8"), grown) == []
    assert remove_private_strings(door.ledger, grown) == []


def test_two_questions_in_one_second_get_two_names(tmp_path: Path) -> None:
    door = a_door(tmp_path, an_answer(), an_answer())
    first, second = door.ask(a_question(), "made-up-yes"), door.ask(a_question(), "made-up-yes")
    assert (first.id, second.id) == ("20260102-120000-critic-small", "20260102-120000-critic-small-2")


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
