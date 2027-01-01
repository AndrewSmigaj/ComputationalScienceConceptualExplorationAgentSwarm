"""The looks at the hub's state, as one file that is only ever added to."""

from __future__ import annotations

from pathlib import Path

from suite.domain.hub import Look, LooksFile
from suite.domain.shapes import Broken, read_as, written
from suite.store.files import write_whole


class FileHubLooks:
    def __init__(self, path: Path, name: str) -> None:
        """`name` is what the file is called in a message: its path from the project's folder."""
        self.path, self.name = path, name

    def looks(self) -> tuple[Look, ...]:
        if not self.path.is_file():
            return ()
        return read_as(LooksFile, self.path.read_text(encoding="utf-8"), self.name).looks

    def add(self, look: Look) -> None:
        """Add one look after those there. A look that is not later than the last one is refused as
        `Broken`, and nothing is written."""
        looks = self.looks()
        if looks and look.at <= looks[-1].at:
            raise Broken(f"{self.name}: a look of {look.at.isoformat()} is not later than the last one kept")
        write_whole(self.path, written(LooksFile(version=1, looks=(*looks, look))))
