"""Guards: references.json and the kept copies on disk. The file is read and written back unchanged; a copy
is read where it is kept and is None where it is not."""

from __future__ import annotations

from pathlib import Path

import pytest

from suite.domain.shapes import Broken
from suite.store.claimsets import FileClaimSets
from suite.store.kept import FileKept
from tests.support import A_COPY, a_folder, a_reference

SET = "tasks/made-up"


def test_references_are_written_and_read_back_unchanged(tmp_path: Path) -> None:
    file = a_folder(tmp_path) / "references.json"
    store = FileClaimSets(tmp_path, ("tasks",))
    assert store.load(SET).references == ()
    store.write_references(SET, (a_reference(),))
    held = store.load(SET)
    assert held.references == (a_reference(),) and "references.json" in held.files
    first = file.read_text(encoding="utf-8")
    assert '"read_on": "2026-01-02"' in first and '"version": 1' in first
    store.write_references(SET, held.references)
    assert file.read_text(encoding="utf-8") == first


def test_a_references_file_that_is_not_its_shape_is_refused(tmp_path: Path) -> None:
    file = a_folder(tmp_path) / "references.json"
    file.write_text('{"version": 1, "references": [{"id": "author-1990"}]}', encoding="utf-8")
    with pytest.raises(Broken, match="tasks/made-up/references.json"):
        FileClaimSets(tmp_path, ("tasks",)).load(SET)


def test_a_kept_copy_is_read_where_it_is_kept_and_is_none_where_it_is_not(tmp_path: Path) -> None:
    kept = FileKept(tmp_path / "data/sources")
    assert kept.read("author-1990/paper.txt") is None
    (tmp_path / "data/sources/author-1990").mkdir(parents=True)
    (tmp_path / "data/sources/author-1990/paper.txt").write_bytes(A_COPY)
    assert kept.read("author-1990/paper.txt") == A_COPY
    assert kept.read("author-1990") is None  # a folder is not a copy
