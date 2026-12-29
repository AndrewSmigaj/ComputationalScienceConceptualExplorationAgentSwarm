"""Guards: each kind of check goes to the runner of its kind."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

from suite.checks.commands import Commands
from suite.checks.lean import LeanRunner
from suite.checks.runner import Runners
from suite.checks.script import ScriptRunner
from suite.checks.standin import StandIn
from suite.domain.checks import Outcome
from tests.support import A_PROOF, A_SCRIPT, a_folder, a_verdict


def test_a_script_goes_to_python_and_a_lean_file_to_og(tmp_path: Path) -> None:
    timeout = shutil.which("timeout")
    assert timeout is not None
    a_folder(tmp_path)
    commands = Commands(timeout=timeout)
    runners = Runners(
        lean=LeanRunner(tmp_path, commands, og="an-og-that-is-not-there", seconds=900),
        script=ScriptRunner(tmp_path, commands, python=sys.executable),
    )
    assert runners.run("tasks/made-up", A_SCRIPT, ("count.py",)).outcome is Outcome.PASSED
    by_og = runners.run("tasks/made-up", A_PROOF, ("lean/Gears.lean",))
    assert by_og.reasons == ("the program 'an-og-that-is-not-there' is not on the PATH",)


def test_the_stand_in_runs_nothing_and_remembers_what_it_was_asked() -> None:
    stand_in = StandIn({"count": a_verdict()})
    assert stand_in.run("tasks/made-up", A_SCRIPT, ["count.py"]) == a_verdict()
    assert stand_in.ran == [("tasks/made-up", "count", ("count.py",))]
