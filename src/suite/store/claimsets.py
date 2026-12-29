"""Claim sets as folders of files."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

from suite.domain.checks import ChecksFile
from suite.domain.claims import ClaimsFile
from suite.domain.claimsets import ClaimSet
from suite.domain.ideas import Ideas
from suite.domain.shapes import Broken, Record, read_as, written
from suite.store.files import write_whole

CLAIMS, CHECKS, IDEAS = "claims.json", "checks.json", "ideas.json"
NOT_RECORDS = "__pycache__"


def headings_of(markdown: str) -> tuple[str, ...]:
    lines = (line.strip() for line in markdown.splitlines())
    return tuple(line.lstrip("#").strip() for line in lines if line.startswith("#"))


class FileClaimSets:
    """Every folder directly under one of `parents` (folders of the project) is a claim set, named by its
    path from the project's folder."""

    def __init__(self, root: Path, parents: Sequence[str]) -> None:
        self.root = root
        self.parents = tuple(parents)

    def ids(self) -> list[str]:
        folders = (
            folder
            for parent in self.parents
            if (self.root / parent).is_dir()
            for folder in (self.root / parent).iterdir()
        )
        return sorted(folder.relative_to(self.root).as_posix() for folder in folders if folder.is_dir())

    def load(self, claim_set_id: str) -> ClaimSet:
        folder = self.root / claim_set_id
        if claim_set_id not in self.ids():
            raise Broken(f"there is no claim set '{claim_set_id}'")
        files = frozenset(
            path.relative_to(folder).as_posix()
            for path in folder.rglob("*")
            if path.is_file() and NOT_RECORDS not in path.parts and not path.name.startswith(".")
        )
        claims = self._read(ClaimsFile, folder, CLAIMS)
        checks = self._read(ChecksFile, folder, CHECKS)
        return ClaimSet(
            id=claim_set_id,
            claims=() if claims is None else claims.claims,
            checks=() if checks is None else checks.checks,
            ideas=self._read(Ideas, folder, IDEAS),
            files=files,
            headings={
                name: headings_of((folder / name).read_text(encoding="utf-8"))
                for name in sorted(files)
                if name.endswith(".md")
            },
        )

    def write(self, claim_set: ClaimSet) -> None:
        """Write the claims and the declared checks of a claim set. Its ideas are not written: that file's
        shape is a draft, read as it stands."""
        folder = self.root / claim_set.id
        write_whole(folder / CLAIMS, written(ClaimsFile(version=1, claims=claim_set.claims)))
        write_whole(folder / CHECKS, written(ChecksFile(version=1, checks=claim_set.checks)))

    def _read[Shape: Record](self, shape: type[Shape], folder: Path, name: str) -> Shape | None:
        path = folder / name
        if not path.exists():
            return None
        return read_as(
            shape, path.read_text(encoding="utf-8"), f"{folder.relative_to(self.root).as_posix()}/{name}"
        )
