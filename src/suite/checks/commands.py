"""Starting an outside program for a check: under a time limit, and as heavy work on a shared computer."""

from __future__ import annotations

import subprocess
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

# How `timeout` ends when the limit was reached: 124, or 137 when the program had to be killed.
STOPPED, KILLED = 124, 137
GRACE = 10  # seconds a program gets to end by itself once it is told to stop


@dataclass(frozen=True)
class Done:
    """A program that has ended."""

    code: int
    out: str
    err: str
    seconds: float  # by the clock, the wait for this computer's turn included
    timed_out: bool


@dataclass(frozen=True)
class Commands:
    timeout: str  # the program that stops another at a time limit
    mlock: str | None = None  # the program that shares this computer between sessions, where there is one

    def run(
        self,
        command: Sequence[str],
        *,
        cwd: Path,
        seconds: int,
        why: str,
        env: Mapping[str, str] | None = None,
    ) -> Done:
        """Run a command to its end. The time limit starts when the command does, so waiting for this
        computer's turn never counts against it."""
        limited = [self.timeout, f"--kill-after={GRACE}", str(seconds), *command]
        whole = limited if self.mlock is None else [self.mlock, "heavy", "--why", why, "--", *limited]
        started = time.monotonic()
        ended = subprocess.run(whole, cwd=cwd, env=env, capture_output=True, text=True, errors="replace")
        took = round(time.monotonic() - started, 1)
        timed_out = ended.returncode == STOPPED or (ended.returncode == KILLED and took >= seconds)
        return Done(ended.returncode, ended.stdout, ended.stderr, took, timed_out)
