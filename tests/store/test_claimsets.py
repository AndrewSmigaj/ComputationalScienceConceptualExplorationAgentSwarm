"""Guards: claim sets on disk. Written and read back unchanged; every file optional; the real folders load."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from suite.domain.claimsets import problems
from suite.domain.shapes import Broken
from suite.store.claimsets import FileClaimSets, headings_of
from tests.support import a_claim_set

PROJECT = Path(__file__).resolve().parents[2]
REAL = ("tasks/184b0b566a05", "tasks/475edf736ec8", "tasks/ac06f268fe5f")


def a_folder(root: Path, name: str = "tasks/made-up") -> Path:
    folder = root / name
    folder.mkdir(parents=True)
    (folder / "log.md").write_text("# A made-up log\n\nSome words.\n\n## The statements\n", encoding="utf-8")
    (folder / "count.py").write_text("print(3)\n", encoding="utf-8")
    return folder


def test_a_claim_set_is_read_back_as_it_was_written(tmp_path: Path) -> None:
    a_folder(tmp_path)
    store = FileClaimSets(tmp_path, ("tasks",))
    store.write(a_claim_set())
    assert store.load("tasks/made-up") == a_claim_set()
    assert problems(store.load("tasks/made-up")) == ()


def test_every_file_of_a_claim_set_is_optional(tmp_path: Path) -> None:
    (tmp_path / "tasks" / "empty").mkdir(parents=True)
    a_folder(tmp_path, "tasks/a-log-and-a-script")
    store = FileClaimSets(tmp_path, ("tasks",))
    empty, some = store.load("tasks/empty"), store.load("tasks/a-log-and-a-script")
    assert (empty.claims, empty.checks, empty.ideas, empty.files) == ((), (), None, frozenset())
    assert (some.claims, some.checks, some.ideas) == ((), (), None)
    assert some.files == {"log.md", "count.py"}
    assert some.headings == {"log.md": ("A made-up log", "The statements")}


def test_claim_sets_are_the_folders_under_the_named_folders_and_nothing_else(tmp_path: Path) -> None:
    for name in ("tasks/b", "tasks/a", "lab/planted/one", "elsewhere/c"):
        (tmp_path / name).mkdir(parents=True)
    (tmp_path / "tasks" / "a-file.txt").write_text("not a folder\n", encoding="utf-8")
    store = FileClaimSets(tmp_path, ("tasks", "lab/planted", "a-folder-not-made-yet"))
    assert store.ids() == ["lab/planted/one", "tasks/a", "tasks/b"]
    with pytest.raises(Broken, match="there is no claim set 'elsewhere/c'"):
        store.load("elsewhere/c")


def test_what_a_program_left_behind_is_not_counted_among_the_files(tmp_path: Path) -> None:
    folder = a_folder(tmp_path)
    (folder / "__pycache__").mkdir()
    (folder / "__pycache__" / "count.cpython-312.pyc").write_bytes(b"\x00")
    (folder / ".claims.json.writing").write_text("{", encoding="utf-8")
    (folder / "lean").mkdir()
    (folder / "lean" / "Gears.lean").write_text("theorem bound : True := trivial\n", encoding="utf-8")
    assert FileClaimSets(tmp_path, ("tasks",)).load("tasks/made-up").files == {
        "log.md",
        "count.py",
        "lean/Gears.lean",
    }


@pytest.mark.parametrize(
    ("name", "text", "said"),
    [
        ("claims.json", "{half a file", "tasks/made-up/claims.json: "),
        (
            "claims.json",
            '{"version": 7, "claims": []}',
            "tasks/made-up/claims.json: version: Input should be 1",
        ),
        (
            "checks.json",
            '{"version": 1, "checks": [], "note": "x"}',
            "tasks/made-up/checks.json: note: Extra",
        ),
        ("ideas.json", '{"opening": "made-up"}', "tasks/made-up/ideas.json: hub: Field required"),
    ],
)
def test_a_broken_file_is_refused_by_name(tmp_path: Path, name: str, text: str, said: str) -> None:
    (a_folder(tmp_path) / name).write_text(text, encoding="utf-8")
    with pytest.raises(Broken) as stop:
        FileClaimSets(tmp_path, ("tasks",)).load("tasks/made-up")
    assert said in str(stop.value)


def test_headings_are_read_without_their_marks() -> None:
    assert headings_of("# One\ntext # not one\n\n### Three deep  \n#No space\n") == (
        "One",
        "Three deep",
        "No space",
    )


def test_the_real_task_folders_load_and_hold_together() -> None:
    store = FileClaimSets(PROJECT, ("tasks",))
    assert set(REAL) <= set(store.ids())
    loaded = {name: store.load(name) for name in REAL}
    assert {name: problems(claim_set) for name, claim_set in loaded.items()} == dict.fromkeys(REAL, ())
    assert [claim.id for claim in loaded["tasks/184b0b566a05"].claims] == ["W-1", "W-2", "W-3", "W-4"]
    assert [claim.id for claim in loaded["tasks/475edf736ec8"].claims] == [f"S{n}" for n in range(1, 11)]
    assert (loaded["tasks/ac06f268fe5f"].claims, loaded["tasks/ac06f268fe5f"].checks) == ((), ())


def test_writing_the_real_claim_sets_again_changes_no_byte(tmp_path: Path) -> None:
    real, copy = FileClaimSets(PROJECT, ("tasks",)), FileClaimSets(tmp_path, ("tasks",))
    for name in REAL[:2]:
        copy.write(real.load(name))
        for file in ("claims.json", "checks.json"):
            assert (tmp_path / name / file).read_bytes() == (PROJECT / name / file).read_bytes()


def test_the_real_ideas_file_is_read_as_it_stands_with_nothing_lost() -> None:
    ideas = FileClaimSets(PROJECT, ("tasks",)).load("tasks/475edf736ec8").ideas
    on_disk = json.loads((PROJECT / "tasks/475edf736ec8/ideas.json").read_text(encoding="utf-8"))
    assert ideas is not None and json.loads(ideas.model_dump_json()) == on_disk
