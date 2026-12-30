"""Guards: the one door to models. It refuses, writes every question down, and never sends on a dry run."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from suite.domain.asking import NO_RESULT, Answer, Status, Usage
from suite.domain.private import MARK, hits
from suite.models.standin import StandIn
from suite.services.door import Refused, remove_private_strings
from tests.support import MODEL, PRIVATE, a_door, a_question, a_start, an_answer, asked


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
    assert "private string number 1" in str(stop.value) and hits(str(stop.value), PRIVATE) == []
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
    assert door.findings(record) == (
        "its answer held a private string the carrier does not tell it (removed before it was written down)",
    )
    assert record.answer is not None and record.answer.text == f"You are {MARK}."
    for written in (tmp_path / "runs").rglob("*.*"):
        assert hits(written.read_text(encoding="utf-8"), PRIVATE) == []


def test_records_are_cleaned_again_when_the_private_list_has_grown(tmp_path: Path) -> None:
    door = a_door(tmp_path, an_answer(text="Ask Robin Sample.", raw="Robin Sample"), an_answer())
    door.ask(a_question(), "made-up-yes")
    door.ask(a_question(), "made-up-yes")
    grown = (*PRIVATE, "Robin Sample")
    assert remove_private_strings(door.ledger, grown) == ["20260102-120000-critic-small"]
    for written in (tmp_path / "runs").rglob("*.*"):
        assert hits(written.read_text(encoding="utf-8"), grown) == []
    assert remove_private_strings(door.ledger, grown) == []


def test_two_questions_in_one_second_get_two_names(tmp_path: Path) -> None:
    door = a_door(tmp_path, an_answer(), an_answer())
    first, second = door.ask(a_question(), "made-up-yes"), door.ask(a_question(), "made-up-yes")
    assert (first.id, second.id) == ("20260102-120000-critic-small", "20260102-120000-critic-small-2")


def test_a_dry_run_needs_no_yes_and_the_door_says_that_none_covers_it(tmp_path: Path) -> None:
    door = a_door(tmp_path, an_answer())
    record = door.ask(a_question(), dry_run=True)
    assert (record.status, record.yes, asked(door)) == (Status.DRY_RUN, "", [])
    assert (tmp_path / "runs" / "previews" / f"{record.id}.json").exists()
    assert "no yes of the owner's is named" in (door.uncovered(record.question, record.yes) or "")
    assert door.uncovered(record.question, "made-up-yes") is None
    # Having read it changes nothing about sending it: without a yes it still does not go.
    with pytest.raises(Refused, match="no yes of the owner's is named"):
        door.ask(a_question())
    assert asked(door) == [] and door.ledger.records() == []


def test_a_dry_run_for_a_model_that_is_not_listed_is_refused(tmp_path: Path) -> None:
    door = a_door(tmp_path)
    with pytest.raises(Refused, match="'huge' is not a model in config/models.toml"):
        door.ask(a_question(model="huge"), dry_run=True)
    assert not (tmp_path / "runs").exists()


def test_a_stored_run_is_read_again_from_what_the_program_printed_and_then_counts(tmp_path: Path) -> None:
    why = "no answer after 900 seconds; stopped"
    door = a_door(tmp_path, Answer(raw="what the program printed", error=why), questions_per_model=1)
    first = door.ask(a_question(), "made-up-yes")
    # As it was first read, the run took nothing, so the door would let the same question through again.
    assert first.spent == 0 and door.uncovered(a_question(), "made-up-yes") is None
    assert isinstance(door.runner, StandIn)
    door.runner.readings["what the program printed"] = Answer(
        raw="what the program printed",
        text="Jordan Example was thinking.",
        usage=Usage(input=5, output=7, estimated=True),
        error=NO_RESULT,
    )
    again = door.read_again(first.id)
    assert again.answer is not None and (again.spent, again.answer.error) == (12, why)
    assert again.answer.text == f"{MARK} was thinking."
    assert door.ledger.records() == [again]
    assert "1 were asked" in (door.uncovered(a_question(), "made-up-yes") or "")


def test_a_run_that_is_not_there_or_whose_output_was_not_kept_cannot_be_read_again(tmp_path: Path) -> None:
    door = a_door(tmp_path, an_answer(raw=""))
    with pytest.raises(Refused, match="there is no run 'no-such-run'"):
        door.read_again("no-such-run")
    kept_nothing = door.ask(a_question(), "made-up-yes")
    with pytest.raises(Refused, match="what the program printed for it is not on this computer"):
        door.read_again(kept_nothing.id)
