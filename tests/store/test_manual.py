"""Guards: the manual of exploration techniques as its one file. Read at run time; none where it is not."""

from __future__ import annotations

import os
from pathlib import Path

from suite.store.manual import FileManual, RememberedManual
from tests.search import COLLIDE, DRIFT, MANUAL, PUSH, SWAP, TURN


def test_the_techniques_are_read_from_the_file_in_the_order_of_their_codes(tmp_path: Path) -> None:
    path = tmp_path / "manual.md"
    path.write_text(MANUAL, encoding="utf-8")
    assert [one.code for one in FileManual(path).techniques()] == [TURN, PUSH, SWAP, COLLIDE, DRIFT]


def test_a_manual_that_is_not_there_or_is_no_text_names_no_technique(tmp_path: Path) -> None:
    assert FileManual(tmp_path / "no-manual.md").techniques() == ()
    assert FileManual(tmp_path).techniques() == ()  # a folder is no manual
    (tmp_path / "manual.md").write_bytes(b"\xff\xfe\x00 not text")
    assert FileManual(tmp_path / "manual.md").techniques() == ()


def test_a_remembered_manual_is_read_again_only_when_its_file_has_changed(tmp_path: Path) -> None:
    path = tmp_path / "manual.md"
    path.write_text(MANUAL, encoding="utf-8")
    reads = []

    class Counting(FileManual):
        def techniques(self):  # type: ignore[no-untyped-def]
            reads.append(1)
            return super().techniques()

    manual = RememberedManual(Counting(path), path)
    first = manual.techniques()
    assert manual.techniques() == first and len(first) == 5 and len(reads) == 1
    path.write_text(MANUAL + "\n### 3.1.3 One More (CEO-L3-03)\n", encoding="utf-8")
    later = path.stat().st_mtime_ns + 5_000_000_000
    os.utime(path, ns=(later, later))
    assert len(manual.techniques()) == 6 and len(reads) == 2
