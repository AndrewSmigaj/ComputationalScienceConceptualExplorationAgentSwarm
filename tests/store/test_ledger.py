"""Guards: the log of questions. A record is read back as written; dry runs are kept apart, not counted."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from suite.domain.asking import Status
from suite.store.ledger import FileLedger
from tests.support import a_record, an_answer


def test_a_record_is_read_back_exactly_as_written(tmp_path: Path) -> None:
    ledger = FileLedger(tmp_path / "runs")
    record = a_record(answer=an_answer(structured={"verdict": "holds", "steps": [1, 2]}))
    ledger.write(record)
    assert ledger.records() == [record]
    assert (tmp_path / "runs" / f"{record.id}.json").read_text(encoding="utf-8").endswith("}\n")


def test_what_the_program_printed_is_kept_in_its_own_file_and_not_in_the_record(tmp_path: Path) -> None:
    ledger = FileLedger(tmp_path / "runs")
    printed = '{"session_id": "an id that stays on this computer"}\n'
    record = a_record(answer=an_answer(raw=printed))
    ledger.write(record)
    written = json.loads((tmp_path / "runs" / f"{record.id}.json").read_text(encoding="utf-8"))
    assert "raw" not in written["answer"] and "session_id" not in json.dumps(written)
    raw_file = tmp_path / "runs" / "raw" / f"{record.id}.txt"
    assert raw_file.read_text(encoding="utf-8") == printed
    assert ledger.records() == [record]
    raw_file.unlink()
    assert ledger.records() == [a_record(answer=an_answer(raw=""))]


def test_records_come_back_oldest_first(tmp_path: Path) -> None:
    ledger = FileLedger(tmp_path / "runs")
    for at in ("20260102-130000", "20260102-120000", "20260103-090000"):
        ledger.write(a_record(id=f"{at}-critic-small"))
    assert [record.id[:15] for record in ledger.records()] == [
        "20260102-120000",
        "20260102-130000",
        "20260103-090000",
    ]


def test_a_dry_run_is_kept_apart_and_is_not_among_the_records(tmp_path: Path) -> None:
    ledger = FileLedger(tmp_path / "runs")
    preview = a_record(id="20260102-120000-critic-small", status=Status.DRY_RUN, answer=None)
    ledger.write(preview)
    assert (tmp_path / "runs" / "previews" / f"{preview.id}.json").exists()
    assert ledger.records() == []
    assert ledger.taken(preview.id) and not ledger.taken("20260102-120001-critic-small")


def test_an_empty_log_has_no_records(tmp_path: Path) -> None:
    assert FileLedger(tmp_path / "never-made").records() == []


def test_a_record_with_a_field_the_suite_does_not_know_is_refused(tmp_path: Path) -> None:
    ledger = FileLedger(tmp_path / "runs")
    ledger.write(a_record())
    path = next((tmp_path / "runs").glob("*.json"))
    text = path.read_text(encoding="utf-8")
    path.write_text(text.replace('"version": 1,', '"version": 1, "mood": "fine",'), encoding="utf-8")
    with pytest.raises(ValidationError):
        ledger.records()


def test_writing_again_replaces_the_record_and_leaves_nothing_half_written(tmp_path: Path) -> None:
    ledger = FileLedger(tmp_path / "runs")
    ledger.write(a_record())
    ledger.write(a_record(estimate=7))
    assert sorted(path.name for path in (tmp_path / "runs").rglob("*.*")) == [
        "20260102-120000-critic-small.json",
        "20260102-120000-critic-small.txt",
    ]
    assert ledger.records()[0].estimate == 7
