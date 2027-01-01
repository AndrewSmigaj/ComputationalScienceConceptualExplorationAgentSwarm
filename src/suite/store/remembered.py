"""Records kept in mind between two questions, and read again only when their files have changed.

A command reads the records once and ends. The program that serves the pages is asked the same things over
and over, and the project's folder is on a drive where every read is slow: reading one opening takes a
sixth of a second, working out how its checks stand three times that, and only looking at every file of its
folder a sixteenth. So what was read is kept together with a stamp of the files it was read from (each
file's size and the time it was last written). The stamp is taken again at a question, and not again for a
moment after: one page asks an opening a dozen things, and they are answered from one look at its folder.
(A file written anew to the same size within one tick of the drive's clock would be missed; the clock ticks
in fractions of a microsecond.)
"""

from __future__ import annotations

import os
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from pathlib import Path

from suite.domain.checks import Standing
from suite.domain.claimsets import ClaimSet
from suite.domain.hub import Look
from suite.ports import HubLooks, ReadableClaimSets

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


@dataclass
class _Folder:
    """What was read of one claim set's folder while it stood as `stamp` says."""

    stamp: Stamp
    looked: float  # when the stamp was last taken, by the clock
    claim_set: ClaimSet | None = None
    texts: dict[str, str | None] = field(default_factory=dict)
    standings: tuple[Standing, ...] | None = None


class RememberedClaimSets:
    """Claim sets that are read again only when a file of their folder has changed: their records, what
    their files hold, and where their checks stand. A claim set that cannot be read is not kept: it is
    tried again at the next question.

    `standings` works out where the checks of a claim set stand; it is asked once for each state of the
    folder. `settled` is how long one look at a folder answers for, in seconds: with none, every question
    looks again."""

    def __init__(
        self,
        inner: ReadableClaimSets,
        root: Path,
        standings: Callable[[str], Sequence[Standing]] | None = None,
        settled: float = 0.0,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._inner, self._root = inner, root
        self._standings, self._settled, self._clock = standings, settled, clock
        self._folders: dict[str, _Folder] = {}

    def ids(self) -> Sequence[str]:
        return self._inner.ids()

    def load(self, claim_set_id: str) -> ClaimSet:
        folder = self._folder(claim_set_id)
        if folder.claim_set is None:
            folder.claim_set = self._inner.load(claim_set_id)
        return folder.claim_set

    def text(self, claim_set_id: str, name: str) -> str | None:
        folder = self._folder(claim_set_id)
        if name not in folder.texts:
            folder.texts[name] = self._inner.text(claim_set_id, name)
        return folder.texts[name]

    def standings(self, claim_set_id: str) -> Sequence[Standing]:
        """Where each declared check of the claim set stands, worked out once for each state of its folder."""
        if self._standings is None:
            raise LookupError("these claim sets were not told how to say where checks stand")
        folder = self._folder(claim_set_id)
        if folder.standings is None:
            folder.standings = tuple(self._standings(claim_set_id))
        return folder.standings

    def _folder(self, claim_set_id: str) -> _Folder:
        held, now = self._folders.get(claim_set_id), self._clock()
        if held is not None and now - held.looked < self._settled:
            return held
        # The stamp is taken before anything is read: a file written between the two is read again next time.
        stamp = stamp_of(self._root / claim_set_id)
        if held is None or held.stamp != stamp:
            held = self._folders[claim_set_id] = _Folder(stamp=stamp, looked=now)
        held.looked = now
        return held


class RememberedHubLooks:
    """The looks at the hub, read again only when their file has changed."""

    def __init__(self, inner: HubLooks, path: Path) -> None:
        self._kept: Kept[Sequence[Look]] = Kept(lambda: stamp_of(path), inner.looks)

    def looks(self) -> Sequence[Look]:
        return self._kept.get()
