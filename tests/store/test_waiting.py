"""Guards: the file of what waits for the owner, and that it names every entry of the log's waiting list."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from suite.domain.shapes import Broken, written
from suite.domain.waiting import NOTHING
from suite.store.waiting import FileWaiting, RememberedWaiting
from tests.waiting import an_ask, some_questions

PROJECT = Path(__file__).resolve().parents[2]
NAME = "desk/questions.json"


def test_the_file_is_read_as_the_record_and_a_missing_one_holds_nothing(tmp_path: Path) -> None:
    path = tmp_path / NAME
    store = FileWaiting(path, NAME)
    assert store.read() == NOTHING
    path.parent.mkdir()
    path.write_text(written(some_questions()), encoding="utf-8")
    assert store.read() == some_questions()


def test_a_file_that_is_not_the_record_is_refused_by_name(tmp_path: Path) -> None:
    path = tmp_path / "questions.json"
    path.write_text('{"version": 1, "asks": [{"id": "colour"}]}', encoding="utf-8")
    with pytest.raises(Broken, match=r"^desk/questions.json: asks.0.topic: Field required"):
        FileWaiting(path, NAME).read()


def test_the_record_is_read_again_only_when_its_file_has_changed(tmp_path: Path) -> None:
    path = tmp_path / "questions.json"
    store = FileWaiting(path, NAME)
    kept = RememberedWaiting(store, path)
    assert kept.read() == NOTHING
    path.write_text(written(some_questions()), encoding="utf-8")
    first = kept.read()
    assert first == some_questions() and kept.read() is first
    path.write_text(written(some_questions(an_ask())), encoding="utf-8")
    assert kept.read() == some_questions(an_ask())


def waiting_list() -> list[str]:
    """How each entry of the decision log's list "Waiting for the owner" begins, without its marks."""
    log = (PROJECT / "docs" / "DECISIONS.md").read_text(encoding="utf-8")
    listed = log.split("\n## Waiting for the owner\n", 1)[1].split("\n## ", 1)[0]
    entries = re.split(r"^- ", listed, flags=re.MULTILINE)[1:]
    return [" ".join(entry.replace("**", "").split()) for entry in entries]


def test_the_projects_own_record_holds_together_and_follows_the_decision_log() -> None:
    """What For you asks and what the decision log says waits cannot drift apart unseen: every entry of the
    record begins an entry of the log's list, and every entry of that list is named by the record."""
    record = FileWaiting(PROJECT / NAME, NAME).read()
    listed = waiting_list()
    assert record.asks and listed
    for source in record.sources:
        assert [entry for entry in listed if entry.startswith(source)], f"no waiting entry begins: {source}"
    for entry in listed:
        assert [source for source in record.sources if entry.startswith(source)], (
            f"not on For you: {entry[:70]}"
        )
    # A yes to one of the three is never what Claude would pick for the owner in one press with the rest.
    assert all(ask.picked.guards is None for ask in record.asks)
