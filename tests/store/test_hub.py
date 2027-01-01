"""Guards: the looks at the hub on disk. Only added to, in order; the real record reads."""

from __future__ import annotations

from pathlib import Path

import pytest

from suite.domain import hub
from suite.domain.shapes import Broken
from suite.store.hub import FileHubLooks
from tests.support import a_look

PROJECT = Path(__file__).resolve().parents[2]
NAME = "hub/looks.json"


def test_before_any_look_there_is_no_file_and_no_look(tmp_path: Path) -> None:
    assert FileHubLooks(tmp_path / NAME, NAME).looks() == ()


def test_a_look_is_added_after_those_there(tmp_path: Path) -> None:
    store = FileHubLooks(tmp_path / NAME, NAME)
    store.add(a_look(7))
    store.add(a_look(9))
    assert FileHubLooks(tmp_path / NAME, NAME).looks() == (a_look(7), a_look(9))


def test_a_look_that_is_not_later_than_the_last_is_refused_and_nothing_is_written(tmp_path: Path) -> None:
    store = FileHubLooks(tmp_path / NAME, NAME)
    store.add(a_look(7))
    before = (tmp_path / NAME).read_text(encoding="utf-8")
    for not_later in (a_look(7), a_look(6)):
        with pytest.raises(Broken, match="hub/looks.json: a look of .* is not later than the last one kept"):
            store.add(not_later)
    assert (tmp_path / NAME).read_text(encoding="utf-8") == before


def test_a_record_that_cannot_be_read_names_its_file(tmp_path: Path) -> None:
    (tmp_path / "hub").mkdir()
    (tmp_path / NAME).write_text('{"version": 1, "looks": [{"at": "yesterday", "found": "on"}]}', "utf-8")
    with pytest.raises(Broken, match=r"^hub/looks\.json: looks\.0\.at"):
        FileHubLooks(tmp_path / NAME, NAME).looks()


def test_the_real_record_reads() -> None:
    looks = FileHubLooks(PROJECT / NAME, NAME).looks()
    assert looks
    assert hub.standing(looks) is not None
