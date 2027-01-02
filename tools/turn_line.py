"""Run by Claude Code as a turn begins: notes that the owner wrote, and hands Claude the desk's one line.

    python3 tools/turn_line.py        (what the turn began with is read from the input, as JSON)

It is wired to the owner's typing in .claude/settings.json, so it may never hold that up: whatever goes
wrong it ends with 0 and says nothing. It carries and does not judge. The suite writes the line (empty when
nothing on the desk is new and no stop holds); this program prints it. And it writes down the time, which
the suite reads as the time of the owner's last message to Claude.

A turn that Claude Code began itself (a helper reporting back) is not the owner writing and leaves no time.
Claude Code does not say who began a turn, so only the beginnings known here are told apart; the suite's
rule for a yes to a post, an agent or a question to another model does not rest on this program alone.
"""

from __future__ import annotations

import contextlib
import json
import os
import sys
from datetime import datetime
from pathlib import Path

import devenv

DESK = devenv.HOME / "desk"
LINE = "for-claude.txt"
WROTE = "owner-wrote.txt"
# How a turn begins when Claude Code starts it itself, as far as is known here: a piece of work in the
# background ending, and a helper handing its report back (seen on 2027-01-01, when one was noted as the
# owner writing).
NOT_THE_OWNER = (
    "<task-notification",
    "[SYSTEM NOTIFICATION",
    "Another Claude session sent a message:",
    "<agent-message",
)


def owners(began: object) -> bool:
    """Whether what a turn began with is taken as written by the owner."""
    if not isinstance(began, dict):
        return False
    prompt = began.get("prompt")
    return isinstance(prompt, str) and bool(prompt.strip()) and not prompt.lstrip().startswith(NOT_THE_OWNER)


def note_wrote(desk: Path, at: datetime) -> None:
    desk.mkdir(mode=0o700, parents=True, exist_ok=True)
    beside = desk / f".{WROTE}.writing"
    beside.write_text(at.isoformat() + "\n", encoding="utf-8")
    os.replace(beside, desk / WROTE)


def line(desk: Path) -> str:
    try:
        return (desk / LINE).read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def main(text: str) -> None:
    try:
        began = json.loads(text)
    except ValueError:
        began = None
    if owners(began):
        with contextlib.suppress(OSError):
            note_wrote(DESK, datetime.now().astimezone())
    said = line(DESK)
    if said:
        print(said)


if __name__ == "__main__":
    # Nothing here may hold up what the owner types: any fault ends as quietly as no fault.
    with contextlib.suppress(Exception):
        main(sys.stdin.read())
    sys.exit(0)
