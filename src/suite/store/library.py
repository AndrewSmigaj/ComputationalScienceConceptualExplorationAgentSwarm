"""The technique library as files: a folder of pages, one of which lists every technique."""

from __future__ import annotations

from pathlib import Path

PAGE = "README.md"


class FileLibrary:
    def __init__(self, folder: Path) -> None:
        self.folder = folder

    def page(self) -> str | None:
        path = self.folder / PAGE
        return path.read_text(encoding="utf-8") if path.is_file() else None
