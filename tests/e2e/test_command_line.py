"""Guards: the suite as a program. Started as the launcher starts it, it reads, runs, refuses and ends."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from tests.project import SET, Project, a_project

REAL_PROJECT = Path(__file__).resolve().parents[2]
PROGRAM = Path(sys.executable).with_name("suite")


@dataclass(frozen=True)
class Ended:
    code: int
    out: str
    err: str

    @property
    def json(self) -> Any:
        return json.loads(self.out)


def start(command: list[str], **env: str) -> Ended:
    kept = {name: value for name, value in os.environ.items() if not name.startswith("SUITE_")}
    done = subprocess.run(command, env=kept | env, capture_output=True, text=True, timeout=120)
    return Ended(done.returncode, done.stdout, done.stderr)


def suite(project: Project, *argv: str) -> Ended:
    """The suite's own program, started on the made-up project as the launcher starts it on the real one."""
    home = str(project.root.parent / "someone")
    rooms = project.root.parent / "rooms"
    rooms.mkdir(exist_ok=True)
    return start(
        [str(PROGRAM), *argv],
        SUITE_ROOT=str(project.root),
        SUITE_HOME=str(project.home),
        HOME=home,
        TMPDIR=str(rooms),
    )


def test_started_without_its_two_folders_it_refuses_and_says_how_to_start_it() -> None:
    ended = start([str(PROGRAM), "validate"])
    assert (ended.code, ended.out) == (2, "")
    assert (
        ended.err
        == "refused: SUITE_ROOT is not set. Start the suite with: python3 tools/devenv.py run suite ...\n"
    )


def test_a_command_it_does_not_know_ends_with_2_and_the_commands_it_has(tmp_path: Path) -> None:
    ended = suite(a_project(tmp_path), "forget")
    assert ended.code == 2 and ended.out == ""
    for command in ("validate", "status", "show", "checks", "check", "numbers", "ask", "clean-start"):
        assert command in ended.err


def test_a_changed_file_shows_as_stale_until_its_check_is_run_again(tmp_path: Path) -> None:
    project = a_project(tmp_path)

    def stands() -> tuple[str, str]:
        counted = suite(project, "status", "--json").json["claim_sets"][SET][0]
        return counted["in_a_word"], counted["freshness"]

    assert stands() == ("checked", "never run")
    ran = suite(project, "check", SET, "--stale")
    assert ran.code == 0 and ran.out.startswith("count: pass (")
    assert stands() == ("checked", "fresh")
    assert (
        suite(project, "validate").code,
        suite(project, "checks").code,
        suite(project, "numbers").code,
    ) == (
        0,
        0,
        0,
    )
    project.change_the_script()
    assert stands() == ("checked", "stale")
    assert (suite(project, "checks").code, suite(project, "numbers").code) == (1, 1)
    assert suite(project, "check", SET, "--claim", "C1", "--stale").code == 0
    assert stands() == ("checked", "fresh")
    assert suite(project, "check", SET, "--stale").out == f"{SET}: nothing to run\n"


def test_a_dry_run_of_a_question_starts_no_program_and_a_refusal_goes_to_the_error_stream(
    tmp_path: Path,
) -> None:
    project = a_project(tmp_path)
    dry = suite(project, "ask", "attack", SET, "C2", "--model", "small", "--dry-run", "--json")
    assert dry.code == 0 and dry.json["status"] == "dry run"
    assert dry.json["prompt"].startswith("THE CLAIM\nEvery widget of size n has at most n gears.\n")
    held = suite(project, "ask", "scope", SET, "C1", "--model", "small", "--dry-run", "--json")
    assert held.code == 0 and "What the script is declared to do: Counts the gears" in held.json["prompt"]
    read = suite(project, "ask", "reader", SET, "note.txt", "--model", "small", "--dry-run", "--json")
    assert read.code == 0 and read.json["prompt"].startswith("THE TEXT\nA widget of size 3 has 3 gears")
    refused = suite(project, "ask", "attack", SET, "C2", "--model", "small")
    assert (refused.code, refused.out) == (2, "")
    assert refused.err.startswith("refused: no yes of the owner's is named for this question")
    assert project.handed() is None
    assert [path.name for path in (project.root / "runs").iterdir()] == ["previews"]
    shown = suite(project, "show", SET, "C2")
    assert shown.code == 0 and "    2. Adding a part adds a gear.\n" in shown.out


def test_the_launcher_starts_it_on_the_real_records_and_they_hold_together() -> None:
    launcher = [sys.executable, str(REAL_PROJECT / "tools" / "devenv.py"), "run", "suite"]
    ended = start([*launcher, "validate", "--json"])
    assert ended.code == 0, ended.out + ended.err
    by_id = {one["id"]: one for one in ended.json["claim_sets"]}
    assert {"tasks/184b0b566a05", "tasks/475edf736ec8", "tasks/ac06f268fe5f"} <= set(by_id)
    assert all(one["problems"] == [] for one in by_id.values())
    status = start([*launcher, "status", "tasks/184b0b566a05", "--json"])
    assert [one["claim"] for one in status.json["claim_sets"]["tasks/184b0b566a05"]] == [
        "W-1",
        "W-2",
        "W-3",
        "W-4",
    ]
