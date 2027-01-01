"""Records kept in mind between two questions, and read again only when their files have changed.

A command reads the records once and ends. The program that serves the pages is asked the same things over
and over, and the project's folder is on a drive where every read is slow: reading one opening takes a
sixth of a second, and working out how its claims stand three times that. So what was read is kept together
with a stamp of the files it was read from (each file's size and the time it was last written), and the
stamp alone is taken again at each question. (A file written anew to the same size within one tick of the
drive's clock would be missed; the clock ticks in fractions of a microsecond.)
"""

from __future__ import annotations

import os
from collections.abc import Callable, Sequence
from pathlib import Path

from suite.domain.claimsets import ClaimSet
from suite.domain.hub import Look
from suite.ports import ClaimSets, HubLooks

Stamp = tuple[tuple[str, int, int], ...]


def stamp_of(path: Path) -> Stamp:
    """What stands for the state of a file, or of every file under a folder: each one's path, size and time
    of writing. It is empty for what is not there."""
    if path.is_file():
        stat = path.stat()
        return ((path.name, stat.st_size, stat.st_mtime_ns),)
    found = []
    folders = [str(path)] if path.is_dir() else []
    while folders:
        with os.scandir(folders.pop()) as entries:
            for entry in entries:
                if entry.is_dir(follow_symlinks=False):
                    folders.append(entry.path)
                else:
                    stat = entry.stat()
                    found.append((entry.path, stat.st_size, stat.st_mtime_ns))
    return tuple(sorted(found))


class Kept[Value]:
    """One thing read from disk. `read` is called again only when `stamp` no longer says what it said."""

    def __init__(self, stamp: Callable[[], Stamp], read: Callable[[], Value]) -> None:
        self._stamp, self._read = stamp, read
        self._held: tuple[Stamp, Value] | None = None

    def get(self) -> Value:
        # The stamp is taken before the read: a file written between the two is read again next time.
        now = self._stamp()
        if self._held is None or self._held[0] != now:
            self._held = (now, self._read())
        return self._held[1]


class RememberedClaimSets:
    """Claim sets that are read again only when a file of their folder has changed. A claim set that
    cannot be read is not kept: it is tried again at the next question."""

    def __init__(self, inner: ClaimSets, root: Path) -> None:
        self._inner, self._root = inner, root
        self._kept: dict[str, Kept[ClaimSet]] = {}

    def ids(self) -> Sequence[str]:
        return self._inner.ids()

    def load(self, claim_set_id: str) -> ClaimSet:
        if claim_set_id not in self._kept:
            self._kept[claim_set_id] = Kept(
                lambda: stamp_of(self._root / claim_set_id), lambda: self._inner.load(claim_set_id)
            )
        return self._kept[claim_set_id].get()


class RememberedHubLooks:
    """The looks at the hub, read again only when their file has changed."""

    def __init__(self, inner: HubLooks, path: Path) -> None:
        self._kept: Kept[Sequence[Look]] = Kept(lambda: stamp_of(path), inner.looks)

    def looks(self) -> Sequence[Look]:
        return self._kept.get()
