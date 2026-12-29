"""The folder a check runs in: a copy of the files it may read and nothing else."""

from __future__ import annotations

import os
import shutil
import tempfile
from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from pathlib import Path

from suite.domain.checks import fingerprint

LINES = 12  # how much of what a program printed is kept as the reason it failed


@contextmanager
def copy_of(folder: Path, names: Iterable[str]) -> Iterator[Path]:
    """A new folder that holds a copy of the named files of `folder`; it is gone afterwards."""
    with tempfile.TemporaryDirectory(prefix="suite-check-") as made:
        scratch = Path(made)
        for name in names:
            (scratch / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(folder / name, scratch / name)
        yield scratch


def leave(scratch: Path, folder: Path, name: str) -> str:
    """Put a file a run wrote into the claim set, whole or not at all. Returns its fingerprint."""
    content = (scratch / name).read_bytes()
    target = folder / name
    target.parent.mkdir(parents=True, exist_ok=True)
    beside = target.with_name(f".{target.name}.writing")
    beside.write_bytes(content)
    os.replace(beside, target)
    return fingerprint(content)


def last_lines(text: str, scratch: Path, most: int = LINES) -> tuple[str, ...]:
    """The end of what a program printed, without the name of the folder it ran in."""
    lines = [line.rstrip() for line in text.replace(f"{scratch}/", "").splitlines() if line.strip()]
    return tuple(lines[-most:])
