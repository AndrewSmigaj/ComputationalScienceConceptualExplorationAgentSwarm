"""Guards: the log of questions as the pages read it. When, which model, which role; nothing a model said."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from suite.domain.asking import Role
from suite.domain.runs import Run, who
from suite.domain.shapes import Broken
from suite.store.ledger import FileLedger
from suite.store.runs import FileRuns, RememberedRuns
from tests.support import NOON, a_question, a_record

TITLES = {"maker-small-1": "Small 1"}


def kept(folder: Path, **changes: object) -> str:
    record = a_record(**changes)
    FileLedger(folder).write(record)
    return record.id


def test_of_each_question_the_pages_read_when_whom_and_in_which_role(tmp_path: Path) -> None:
    first = kept(tmp_path, id="20260102-120000-critic-small")
    second = kept(tmp_path, id="20260102-120500-colleague-small", question=a_question(role=Role.COLLEAGUE))
    runs = FileRuns(tmp_path, "runs").runs()
    assert runs == {
        first: Run(id=first, at=NOON, model="maker-small-1", role=Role.CRITIC),
        second: Run(id=second, at=NOON, model="maker-small-1", role=Role.COLLEAGUE),
    }
    assert who(runs[first], TITLES, Role.CRITIC) == "Small 1, as a critic"
    assert who(runs[second], {}, Role.COLLEAGUE) == "maker-small-1, as a colleague"
    assert who(None, TITLES, Role.CRITIC) == "another model, as a critic"


def test_what_a_model_printed_and_the_folders_beside_the_records_are_never_opened(tmp_path: Path) -> None:
    kept(tmp_path, id="20260102-120000-critic-small")
    for beside in ("raw", "previews"):
        (tmp_path / beside).mkdir(exist_ok=True)
        (tmp_path / beside / "20260102-120000-critic-small.json").write_text("not a record", encoding="utf-8")
    assert list(FileRuns(tmp_path, "runs").runs()) == ["20260102-120000-critic-small"]
    assert FileRuns(tmp_path / "nowhere", "runs").runs() == {}


@pytest.mark.parametrize("held", ["{", "[]", '{"id": "a"}', '{"id": "a", "at": "noon", "model_name": "m"}'])
def test_a_record_that_cannot_be_read_says_which(tmp_path: Path, held: str) -> None:
    (tmp_path / "a.json").write_text(held, encoding="utf-8")
    with pytest.raises(Broken, match=r"^runs/a\.json: "):
        FileRuns(tmp_path, "runs").runs()


def test_the_log_is_read_again_only_when_a_record_was_added_or_written_anew(tmp_path: Path) -> None:
    kept(tmp_path, id="20260102-120000-critic-small")
    reads = []

    class Counting:
        def runs(self) -> dict[str, Run]:
            reads.append(1)
            return FileRuns(tmp_path, "runs").runs()

    remembered = RememberedRuns(Counting(), tmp_path)
    assert len(remembered.runs()) == 1 and len(remembered.runs()) == 1 and len(reads) == 1
    kept(tmp_path, id="20260102-120500-critic-small")
    assert len(remembered.runs()) == 2 and len(reads) == 2
    path = tmp_path / "20260102-120000-critic-small.json"
    record = json.loads(path.read_text(encoding="utf-8"))
    path.write_text(json.dumps(record | {"model_name": "maker-small-2"}), encoding="utf-8")
    assert remembered.runs()["20260102-120000-critic-small"].model == "maker-small-2" and len(reads) == 3
