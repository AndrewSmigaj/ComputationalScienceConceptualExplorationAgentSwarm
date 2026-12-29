"""The script check: a script of the claim set runs to its end and produces the values expected of it."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from collections.abc import Sequence
from pathlib import Path

from suite.checks.commands import Commands
from suite.checks.scratch import copy_of, last_lines, leave
from suite.domain.checks import Outcome, ScriptCheck, Verdict, could_not_run, unmet


def environment() -> dict[str, str]:
    """The variables a script runs with: the suite's own, less whatever changes how Python behaves, and
    with the order of sets fixed so that a script writes the same file every time."""
    kept = {name: value for name, value in os.environ.items() if not name.startswith("PYTHON")}
    return kept | {"PYTHONHASHSEED": "0", "PYTHONDONTWRITEBYTECODE": "1"}


def version(program: str) -> str:
    said = subprocess.run([program, "--version"], capture_output=True, text=True)
    return (said.stdout or said.stderr).strip()


def shortfalls(check: ScriptCheck, scratch: Path) -> list[str]:
    """What a script that ran to its end still owes: a file it did not write, a value that is not as
    expected."""
    owed = [f"it did not write {name}" for name in check.writes if not (scratch / name).is_file()]
    for name in sorted({expect.file for expect in check.expects}):
        if not (scratch / name).is_file():
            continue
        try:
            document = json.loads((scratch / name).read_text(encoding="utf-8"))
        except ValueError:
            owed.append(f"{name} cannot be read as JSON")
            continue
        found = (unmet(expect, document) for expect in check.expects if expect.file == name)
        owed += [reason for reason in found if reason is not None]
    return owed


class ScriptRunner:
    def __init__(self, root: Path, commands: Commands, python: str) -> None:
        self.root, self.commands, self.python = root, commands, python

    def run(self, claim_set_id: str, check: ScriptCheck, inputs: Sequence[str]) -> Verdict:
        program = shutil.which(self.python)
        if program is None:
            return could_not_run(f"the program '{self.python}' is not on the PATH")
        folder, by = self.root / claim_set_id, version(program)
        with copy_of(folder, inputs) as scratch:
            done = self.commands.run(
                [program, check.script, *check.args],
                cwd=scratch,
                seconds=check.seconds,
                why=f"{claim_set_id}: {check.id}",
                env=environment(),
            )
            if done.timed_out:
                reasons: tuple[str, ...] = (f"it was stopped at its time limit of {check.seconds} s",)
                return Verdict(outcome=Outcome.COULD_NOT_RUN, reasons=reasons, seconds=done.seconds, by=by)
            if done.code != 0:
                reasons = (f"it ended with exit code {done.code}", *last_lines(done.err or done.out, scratch))
            else:
                reasons = tuple(shortfalls(check, scratch))
            if reasons:
                return Verdict(outcome=Outcome.FAILED, reasons=reasons, seconds=done.seconds, by=by)
            wrote = {name: leave(scratch, folder, name) for name in check.writes}
            return Verdict(outcome=Outcome.PASSED, seconds=done.seconds, wrote=wrote, by=by)
