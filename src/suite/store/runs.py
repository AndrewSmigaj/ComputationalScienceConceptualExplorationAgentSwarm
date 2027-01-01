"""The log of questions to models, read for the pages: of each question only when it was asked, of which
model and in which role. Nothing is written here, and what a model printed word for word is never opened."""

from __future__ import annotations

import json
from collections.abc import Mapping
from datetime import datetime
from pathlib import Path

from suite.domain.asking import Role
from suite.domain.runs import Run
from suite.domain.shapes import Broken
from suite.ports import RunsRead
from suite.store.remembered import Kept, Stamp


def _stamp(folder: Path) -> Stamp:
    """What stands for the state of the log: each record's name, size and time of writing. The folders
    beside the records (dry runs, what was printed) are not looked into."""
    if not folder.is_dir():
        return ()
    found = []
    for path in folder.glob("*.json"):
        stat = path.stat()
        found.append((path.name, stat.st_size, stat.st_mtime_ns))
    return tuple(sorted(found))


class FileRuns:
    def __init__(self, folder: Path, name: str) -> None:
        """`name` is what the folder is called in a message: its path from the project's folder."""
        self.folder, self.name = folder, name

    def runs(self) -> dict[str, Run]:
        """Every question that was really tried, by its id. A record that cannot be read is `Broken`."""
        found = {}
        for path in sorted(self.folder.glob("*.json")) if self.folder.is_dir() else ():
            try:
                held = json.loads(path.read_text(encoding="utf-8"))
                run = Run(
                    id=held["id"],
                    at=datetime.fromisoformat(held["at"]),
                    model=held["model_name"],
                    role=Role(held["question"]["role"]),
                )
            except (ValueError, KeyError, TypeError) as wrong:
                raise Broken(f"{self.name}/{path.name}: {type(wrong).__name__}: {wrong}") from None
            found[run.id] = run
        return found


class RememberedRuns:
    """The same, read again only when a record of the log was added or written anew."""

    def __init__(self, inner: RunsRead, folder: Path) -> None:
        self._kept: Kept[Mapping[str, Run]] = Kept(lambda: _stamp(folder), inner.runs)

    def runs(self) -> Mapping[str, Run]:
        return self._kept.get()
