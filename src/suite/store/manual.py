"""The owner's manual of exploration techniques, as the one file it is."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

from suite.domain.explorations import Technique, techniques_of
from suite.ports import Manual
from suite.store.remembered import Kept, stamp_of


class FileManual:
    def __init__(self, path: Path) -> None:
        self.path = path

    def techniques(self) -> Sequence[Technique]:
        try:
            return techniques_of(self.path.read_text(encoding="utf-8")) if self.path.is_file() else ()
        except UnicodeDecodeError:
            return ()


class RememberedManual:
    """The manual's techniques, read again only when its file has changed."""

    def __init__(self, inner: Manual, path: Path) -> None:
        self._kept: Kept[Sequence[Technique]] = Kept(lambda: stamp_of(path), inner.techniques)

    def techniques(self) -> Sequence[Technique]:
        return self._kept.get()
