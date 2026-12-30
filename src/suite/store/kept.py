"""The kept copies of opened sources: files under one folder that is outside the project's history."""

from __future__ import annotations

from pathlib import Path


class FileKept:
    """Each copy is the text taken from a source that was read, at <a reference's id>/<a file>."""

    def __init__(self, root: Path) -> None:
        self.root = root

    def read(self, file: str) -> bytes | None:
        path = self.root / file
        return path.read_bytes() if path.is_file() else None
