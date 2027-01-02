"""Guards: the desk's files. Never inside the project; one writer at a time; the turn-start program."""

from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import pytest

import turn_line
from suite import app
from suite.domain import desk
from suite.domain.desk import EMPTY, Desk, Kind, Misplaced, NotDone
from suite.domain.shapes import Broken
from suite.store import desk as files
from suite.store.desk import FileDesk
from tests.support import NOON, a_press

TOOL = Path(turn_line.__file__)


def said(on_desk: Desk) -> str:
    return f"{len(on_desk.entries)} on the desk\n" if on_desk.entries else ""


def a_desk(base: Path) -> FileDesk:
    (base / "project").mkdir(exist_ok=True)
    return FileDesk(base / "suite-home" / "desk", base / "project", said)


def keep_one(store: FileDesk, kind: Kind = Kind.ANSWER) -> None:
    store.change(lambda on_desk: desk.keep(on_desk, a_press(kind), NOON))


# ---------- where it may be ----------


def test_a_place_inside_the_project_is_refused(tmp_path: Path) -> None:
    project = tmp_path / "project"
    project.mkdir()
    (tmp_path / "way-in").symlink_to(project, target_is_directory=True)

    for inside in (project, project / "desk", project / "deep" / "er", tmp_path / "way-in" / "desk"):
        with pytest.raises(Misplaced, match="may not be kept inside the project"):
            FileDesk(inside, project, said)
    assert not (project / "desk").exists()

    FileDesk(tmp_path / "project-notes", project, said)  # beside it, though the name begins alike


# ---------- the record ----------


def test_nothing_there_is_an_empty_desk(tmp_path: Path) -> None:
    store = a_desk(tmp_path)

    assert store.read() == EMPTY
    assert store.wrote() is None
    assert not store.folder.exists()  # reading makes nothing


def test_a_change_is_written_with_the_line_for_claude(tmp_path: Path) -> None:
    store = a_desk(tmp_path)

    keep_one(store)
    keep_one(store, Kind.NOTE)

    again = a_desk(tmp_path)
    assert [entry.id for entry in again.read().entries] == ["d-1", "d-2"]
    assert (store.folder / files.LINE).read_text(encoding="utf-8") == "2 on the desk\n"
    assert store.folder.stat().st_mode & 0o077 == 0  # the owner's words are the owner's to read


def test_a_change_that_refuses_leaves_the_desk_as_it_was(tmp_path: Path) -> None:
    store = a_desk(tmp_path)
    keep_one(store)
    before = (store.folder / files.RECORD).read_bytes()

    with pytest.raises(NotDone):
        store.change(lambda on_desk: (desk.take_back(on_desk, "d-9", NOON), None))

    assert (store.folder / files.RECORD).read_bytes() == before
    keep_one(store, Kind.NOTE)  # and the next writer is not kept waiting


def test_a_record_that_cannot_be_read_is_said_not_guessed(tmp_path: Path) -> None:
    store = a_desk(tmp_path)
    store.folder.mkdir(parents=True)
    (store.folder / files.RECORD).write_text('{"version": 1, "entries": [{"id": "d-1"}]}', encoding="utf-8")

    with pytest.raises(Broken, match="the desk's record"):
        store.read()


@pytest.mark.parametrize(
    ("text", "read"),
    [
        ("2026-01-02T12:00:00-08:00\n", NOON),
        ("2026-01-02T12:00:00\n", None),  # a time that does not say where its clock stands
        ("yesterday\n", None),
        ("", None),
    ],
)
def test_the_time_the_owner_wrote_is_read_or_not_known(
    tmp_path: Path, text: str, read: datetime | None
) -> None:
    store = a_desk(tmp_path)
    store.folder.mkdir(parents=True)
    (store.folder / files.WROTE).write_text(text, encoding="utf-8")

    assert store.wrote() == read


# ---------- the program run as a turn begins ----------


def begin(home: Path, text: str) -> subprocess.CompletedProcess[str]:
    """Run the program as Claude Code does: what the turn began with on its input."""
    env = {"SUITE_HOME": str(home), "PATH": "/usr/bin:/bin", "HOME": str(home / "nobody")}
    return subprocess.run(
        [sys.executable, str(TOOL)],
        input=text,
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )


def typed(prompt: str) -> str:
    return json.dumps({"hook_event_name": "UserPromptSubmit", "prompt": prompt})


def test_it_uses_the_store_s_own_names() -> None:
    assert (turn_line.LINE, turn_line.WROTE) == (files.LINE, files.WROTE)
    assert turn_line.DESK.name == app.DESK


def test_the_owner_writing_is_noted_and_the_line_is_handed_over(tmp_path: Path) -> None:
    store = a_desk(tmp_path)
    keep_one(store)
    before = datetime.now().astimezone()

    ended = begin(tmp_path / "suite-home", typed("How far is it?"))

    assert (ended.returncode, ended.stdout, ended.stderr) == (0, "1 on the desk\n", "")
    wrote = store.wrote()
    assert wrote is not None and before <= wrote <= datetime.now().astimezone()


@pytest.mark.parametrize(
    "text",
    [
        typed("<task-notification>\n<task-id>a1</task-id> done</task-notification>"),  # a helper reporting
        # A helper handing its report back, as it began a turn on 2027-01-01 and was noted as the owner.
        typed('Another Claude session sent a message:\n<agent-message from="a1">\n  Done.\n</agent-message>'),
        typed('<agent-message from="a1">Done.</agent-message>'),
        typed("[SYSTEM NOTIFICATION - NOT USER INPUT]\n<task-notification>done</task-notification>"),
        typed("   "),
        json.dumps({"prompt": 7}),
        json.dumps(["not", "a", "table"]),
        "not json at all",
        "",
    ],
)
def test_a_turn_the_owner_did_not_begin_leaves_no_time(tmp_path: Path, text: str) -> None:
    store = a_desk(tmp_path)
    keep_one(store)

    ended = begin(tmp_path / "suite-home", text)

    # It ends well and still hands the line over; only the time is left unwritten.
    assert (ended.returncode, ended.stdout, ended.stderr) == (0, "1 on the desk\n", "")
    assert store.wrote() is None


def test_with_nothing_to_say_it_says_nothing(tmp_path: Path) -> None:
    ended = begin(tmp_path / "suite-home", typed("Hello."))

    assert (ended.returncode, ended.stdout, ended.stderr) == (0, "", "")


def test_a_desk_it_cannot_write_to_does_not_hold_the_owner_up(tmp_path: Path) -> None:
    home = tmp_path / "suite-home"
    home.mkdir()
    (home / "desk").write_text("a file where the folder should be", encoding="utf-8")

    ended = begin(home, typed("Hello."))

    assert (ended.returncode, ended.stdout, ended.stderr) == (0, "", "")
