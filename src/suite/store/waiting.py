"""What waits for the owner's word, as one file of the project (desk/questions.json): Claude's wording of
the questions, never the owner's answers, which are kept on their desk outside the project."""

from __future__ import annotations

from pathlib import Path

from suite.domain.shapes import read_as
from suite.domain.waiting import NOTHING, Waiting
from suite.ports import WaitingRead
from suite.store.remembered import Kept, stamp_of


class FileWaiting:
    def __init__(self, path: Path, name: str) -> None:
        """`name` is what the file is called in a message: its path from the project's folder."""
        self.path, self.name = path, name

    def read(self) -> Waiting:
        """What the file holds; nothing when it is not there. A file that cannot be read is `Broken`."""
        if not self.path.is_file():
            return NOTHING
        return read_as(Waiting, self.path.read_text(encoding="utf-8"), self.name)


class RememberedWaiting:
    """The same, read again only when the file has changed."""

    def __init__(self, inner: WaitingRead, path: Path) -> None:
        self._kept: Kept[Waiting] = Kept(lambda: stamp_of(path), inner.read)

    def read(self) -> Waiting:
        return self._kept.get()
