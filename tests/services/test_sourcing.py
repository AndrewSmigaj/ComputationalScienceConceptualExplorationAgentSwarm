"""Guards: every passage kept from an opened source is held against the kept copy, as both stand now."""

from __future__ import annotations

from pathlib import Path

from suite.domain.references import Held, Passage
from suite.services.sourcing import Sourcing
from suite.store.claimsets import FileClaimSets
from suite.store.kept import FileKept
from tests.support import A_COPY, A_PASSAGE, a_folder, a_reference

SET = "tasks/made-up"


def test_each_passage_is_held_against_the_copy_its_reference_names(tmp_path: Path) -> None:
    a_folder(tmp_path)
    store = FileClaimSets(tmp_path, ("tasks",))
    wrong = Passage(n=2, where="Theorem 1", words="at most n - 1 gears")
    store.write_references(
        SET, (a_reference(passages=(A_PASSAGE, wrong)), a_reference(id="other-2000", kept=None))
    )
    service = Sourcing(store, FileKept(tmp_path / "kept"))
    assert [one.held for one in service.holdings(SET)] == [Held.NO_COPY, Held.NO_COPY, Held.NEVER_KEPT]
    (tmp_path / "kept/author-1990").mkdir(parents=True)
    (tmp_path / "kept/author-1990/paper.txt").write_bytes(A_COPY)
    assert [(one.reference, one.passage, one.held) for one in service.holdings(SET)] == [
        ("author-1990", 1, Held.FOUND),
        ("author-1990", 2, Held.NOT_FOUND),
        ("other-2000", 1, Held.NEVER_KEPT),
    ]
    (tmp_path / "kept/author-1990/paper.txt").write_bytes(A_COPY + b"a line added later\n")
    assert {one.held for one in service.holdings(SET)} == {Held.CHANGED, Held.NEVER_KEPT}


def test_a_claim_set_without_references_has_nothing_to_hold(tmp_path: Path) -> None:
    a_folder(tmp_path)
    assert Sourcing(FileClaimSets(tmp_path, ("tasks",)), FileKept(tmp_path / "kept")).holdings(SET) == []
