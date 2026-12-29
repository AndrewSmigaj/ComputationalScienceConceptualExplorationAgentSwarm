"""The suite's check runner: each kind of check goes to the module that knows how to run it."""

from __future__ import annotations

from collections.abc import Sequence
from typing import assert_never

from suite.checks.lean import LeanRunner
from suite.checks.script import ScriptRunner
from suite.domain.checks import Check, LeanCheck, ScriptCheck, Verdict


class Runners:
    def __init__(self, lean: LeanRunner, script: ScriptRunner) -> None:
        self.lean, self.script = lean, script

    def run(self, claim_set_id: str, check: Check, inputs: Sequence[str]) -> Verdict:
        # A new kind of check is one more case here.
        match check:
            case LeanCheck():
                return self.lean.run(claim_set_id, check, inputs)
            case ScriptCheck():
                return self.script.run(claim_set_id, check, inputs)
        assert_never(check)
