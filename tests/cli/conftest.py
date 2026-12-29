"""What the command-line tests share: a made-up project, and the command line run on it within the test."""

from __future__ import annotations

import json
import tempfile
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest

from suite import cli
from suite.app import Suite
from tests.project import Project, a_project


@dataclass(frozen=True)
class Ran:
    """A command that has ended."""

    code: int
    out: str
    err: str

    @property
    def json(self) -> Any:
        return json.loads(self.out)


@pytest.fixture
def project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Project:
    """The made-up project, with this computer's own folders out of reach: the home folder the carrying
    program is handed and the room it is started in are both under the test's folder."""
    rooms = tmp_path / "rooms"
    rooms.mkdir()
    monkeypatch.setenv("HOME", str(tmp_path / "someone"))
    monkeypatch.setattr(tempfile, "tempdir", str(rooms))
    return a_project(tmp_path)


@pytest.fixture
def run(project: Project, capsys: pytest.CaptureFixture[str]) -> Callable[..., Ran]:
    """Run one command on the project, wired as the real suite is, as a new start each time."""

    def run(*argv: str) -> Ran:
        code = cli.main(argv, Suite(project.root, project.home))
        printed = capsys.readouterr()
        return Ran(code, printed.out, printed.err)

    return run
