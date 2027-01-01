"""Guards: what is wired to the owner's typing can never hold it up. The command's form; its file is there."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_the_program_run_as_a_turn_begins_cannot_block() -> None:
    settings = json.loads((ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))
    (group,) = settings["hooks"]["UserPromptSubmit"]
    (hook,) = group["hooks"]

    # A program that is not there ends with the code Claude Code reads as "refuse what was typed". So the
    # command does nothing when the file is missing, and ends with 0 whatever the program did.
    assert hook["command"] == (
        'f="${CLAUDE_PROJECT_DIR:-.}/tools/turn_line.py"; [ -f "$f" ] || exit 0; python3 "$f"; exit 0'
    )
    assert hook["timeout"] <= 10
    assert (ROOT / "tools" / "turn_line.py").is_file()
