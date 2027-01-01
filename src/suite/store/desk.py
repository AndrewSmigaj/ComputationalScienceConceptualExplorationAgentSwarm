"""The owner's desk as files outside the project's folder.

The project's folder is a public repository, and the desk holds the owner's own words: so a place inside the
project is refused when the store is made, before anything is read or written.

Three files. The record is this store's. The line is what Claude is handed as a turn begins, written anew
with every change so that the small program run at that moment (tools/turn_line.py) needs to know nothing
of the record. The mark is that program's: the time of the owner's last message to Claude."""

from __future__ import annotations

import fcntl
from collections.abc import Callable
from datetime import datetime
from pathlib import Path

from suite.domain.desk import EMPTY, Desk, Misplaced
from suite.domain.shapes import read_as, written
from suite.store.files import write_whole

RECORD = "desk.json"
LINE = "for-claude.txt"
WROTE = "owner-wrote.txt"
LOCK = ".lock"


class FileDesk:
    def __init__(self, folder: Path, project: Path, line: Callable[[Desk], str]) -> None:
        """`line` says the desk in one line for Claude; empty when there is nothing to say."""
        if folder.resolve().is_relative_to(project.resolve()):
            raise Misplaced(
                "the desk may not be kept inside the project's folder: the owner's own words would lie "
                "where a public repository could take them"
            )
        self.folder, self.line = folder, line

    def read(self) -> Desk:
        path = self.folder / RECORD
        if not path.is_file():
            return EMPTY
        return read_as(Desk, path.read_text(encoding="utf-8"), f"the desk's record ({RECORD})")

    def wrote(self) -> datetime | None:
        try:
            at = datetime.fromisoformat((self.folder / WROTE).read_text(encoding="utf-8").strip())
        except (OSError, ValueError):
            return None
        # A time that does not say where its clock stands cannot be set against the desk's own times.
        return at if at.tzinfo is not None else None

    def change[Out](self, change: Callable[[Desk], tuple[Desk, Out]]) -> Out:
        self.folder.mkdir(mode=0o700, parents=True, exist_ok=True)
        with (self.folder / LOCK).open("w", encoding="utf-8") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            desk, made = change(self.read())
            write_whole(self.folder / RECORD, written(desk))
            write_whole(self.folder / LINE, self.line(desk))
        return made
