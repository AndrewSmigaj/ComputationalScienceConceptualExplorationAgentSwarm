"""Guards: records kept in mind for the pages. Read again when a file changes, and only then."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest

from suite.domain.checks import Standing
from suite.domain.claimsets import ClaimSet
from suite.domain.shapes import Broken
from suite.store.claimsets import FileClaimSets
from suite.store.hub import FileHubLooks
from suite.store.remembered import Kept, RememberedClaimSets, RememberedHubLooks, stamp_of
from tests.support import a_claim_set, a_folder, a_look

SET = "tasks/made-up"


class Counting:
    """The claim sets of a folder, counting how often one is really read."""

    def __init__(self, root: Path) -> None:
        self.inner = FileClaimSets(root, ("tasks",))
        self.loads = self.texts = self.stood = 0

    def ids(self) -> list[str]:
        return self.inner.ids()

    def load(self, claim_set_id: str) -> ClaimSet:
        self.loads += 1
        return self.inner.load(claim_set_id)

    def text(self, claim_set_id: str, name: str) -> str | None:
        self.texts += 1
        return self.inner.text(claim_set_id, name)

    def standings(self, claim_set_id: str) -> list[Standing]:
        """In the place of what works out where the checks stand."""
        self.stood += 1
        return [Standing(check="count")]


@pytest.fixture
def read(tmp_path: Path) -> Counting:
    a_folder(tmp_path)
    FileClaimSets(tmp_path, ("tasks",)).write(a_claim_set())
    return Counting(tmp_path)


def test_a_claim_set_is_read_once_while_its_files_stay_as_they_are(tmp_path: Path, read: Counting) -> None:
    kept = RememberedClaimSets(read, tmp_path)
    assert kept.load(SET) == kept.load(SET) == a_claim_set()
    assert read.loads == 1
    assert kept.ids() == [SET]


def _written_anew(folder: Path) -> None:
    (folder / "log.md").write_text("# Another log\n", encoding="utf-8")


def _added(folder: Path) -> None:
    (folder / "note.txt").write_text("new\n", encoding="utf-8")


def _taken_away(folder: Path) -> None:
    (folder / "count.py").unlink()


def _added_deep_inside(folder: Path) -> None:
    (folder / "deep" / "er").mkdir(parents=True)
    (folder / "deep" / "er" / "x.txt").write_text("x", encoding="utf-8")


@pytest.mark.parametrize("change", [_written_anew, _added, _taken_away, _added_deep_inside])
def test_a_claim_set_is_read_again_when_a_file_of_its_folder_changes(
    tmp_path: Path, read: Counting, change: Callable[[Path], None]
) -> None:
    kept = RememberedClaimSets(read, tmp_path)
    before = kept.load(SET)
    change(tmp_path / SET)
    after = kept.load(SET)
    assert read.loads == 2
    assert after.files != before.files or after.headings != before.headings
    kept.load(SET)
    assert read.loads == 2


def test_what_a_file_holds_and_where_the_checks_stand_are_kept_with_the_folder(
    tmp_path: Path, read: Counting
) -> None:
    kept = RememberedClaimSets(read, tmp_path, standings=read.standings)
    for _ in range(2):
        assert kept.text(SET, "log.md") == "# A made-up log\n\nSome words.\n\n## The statements\n"
        assert kept.text(SET, "nothing.txt") is None
        assert kept.standings(SET) == (Standing(check="count"),)
    assert (read.texts, read.stood) == (2, 1)
    _written_anew(tmp_path / SET)
    assert kept.text(SET, "log.md") == "# Another log\n"
    assert kept.standings(SET) == (Standing(check="count"),)
    assert (read.texts, read.stood, read.loads) == (3, 2, 0)
    with pytest.raises(LookupError):
        RememberedClaimSets(read, tmp_path).standings(SET)


def test_one_look_at_a_folder_answers_for_a_moment_and_no_longer(tmp_path: Path, read: Counting) -> None:
    clock = [100.0]
    kept = RememberedClaimSets(read, tmp_path, settled=1.0, clock=lambda: clock[0])
    before = kept.load(SET)
    _added(tmp_path / SET)
    clock[0] += 0.9
    assert kept.load(SET) is before  # within the moment the folder is not looked at again
    clock[0] += 0.2
    assert "note.txt" in kept.load(SET).files
    assert read.loads == 2


def test_a_claim_set_that_cannot_be_read_is_not_kept(tmp_path: Path, read: Counting) -> None:
    claims = tmp_path / SET / "claims.json"
    good = claims.read_text(encoding="utf-8")
    kept = RememberedClaimSets(read, tmp_path)
    claims.write_text("{", encoding="utf-8")
    for _ in range(2):
        with pytest.raises(Broken):
            kept.load(SET)
    claims.write_text(good, encoding="utf-8")
    assert kept.load(SET) == a_claim_set()


def test_the_looks_at_the_hub_are_read_again_when_one_is_added(tmp_path: Path) -> None:
    path = tmp_path / "hub" / "looks.json"
    store = FileHubLooks(path, "hub/looks.json")
    kept = RememberedHubLooks(store, path)
    assert kept.looks() == ()
    store.add(a_look(7))
    assert kept.looks() == (a_look(7),)
    store.add(a_look(8))
    assert kept.looks() == (a_look(7), a_look(8))


def test_what_is_kept_is_read_only_when_its_stamp_changes() -> None:
    stamps = [(("a", 1, 1),)]
    reads: list[int] = []

    def read() -> int:
        reads.append(1)
        return len(reads)

    kept = Kept(lambda: stamps[-1], read)
    assert (kept.get(), kept.get()) == (1, 1)
    stamps.append((("a", 2, 1),))
    assert (kept.get(), kept.get()) == (2, 2)


def test_a_stamp_tells_a_file_from_a_folder_and_from_nothing(tmp_path: Path) -> None:
    assert stamp_of(tmp_path / "nothing") == ()
    a_folder(tmp_path)
    folder, file = stamp_of(tmp_path / SET), stamp_of(tmp_path / SET / "log.md")
    assert len(folder) == 2 and len(file) == 1
    assert file[0][1] == (tmp_path / SET / "log.md").stat().st_size
