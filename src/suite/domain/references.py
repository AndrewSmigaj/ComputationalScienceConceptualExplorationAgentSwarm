"""References: the sources of a claim set that were opened, and the passages kept from each.

A sentence about the literature stays only with its source opened and the passage kept. A reference says
what the work is, where and when it was read and by whom, and holds each passage with its place in the work
and its exact words. The copy that was read is other people's work and is kept outside the project's
history; a reference names the text taken from that copy and carries its fingerprint, so that the quoted
words can be held against the very copy they were read in, by a machine and at any later time."""

from __future__ import annotations

import re
import unicodedata
from datetime import date
from enum import StrEnum
from typing import Literal, Self

from pydantic import model_validator

from suite.domain.checks import fingerprint
from suite.domain.shapes import Record

# A reference's id is also the name of the folder its copy is kept in.
ID = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")


class Passage(Record):
    """Words kept from a source, with where in the work they stand."""

    n: int
    where: str  # its place in the work: "the abstract", "Theorem 1.1, page 2"
    words: str  # the words, as the copy has them
    # What the page shows there and the text of the copy does not carry: an exponent the text writes on the
    # line, a number whose signs the text lost. Read by eye from the page; no machine holds it.
    shows: str = ""


class Kept(Record):
    """The text of the copy that was read, kept on this computer and not in the project's history."""

    file: str  # as a path from the folder of kept sources: <the reference's id>/paper.txt
    fingerprint: str  # of that file, as it was when the passages were taken

    @model_validator(mode="after")
    def _stays_inside(self) -> Self:
        if "\\" in self.file or any(part in ("", ".", "..") for part in self.file.split("/")):
            raise ValueError("a kept copy is named by a path inside the folder of kept sources")
        return self


class Reference(Record):
    """One source that was opened and read."""

    id: str
    work: str  # its authors, title and year, and where it appeared
    read_at: str  # the address it was read at
    read_on: date
    read_by: str
    kept: Kept | None = None  # None when no copy of it could be kept
    passages: tuple[Passage, ...]

    def passage(self, n: int) -> Passage | None:
        return next((one for one in self.passages if one.n == n), None)

    @model_validator(mode="after")
    def _holds_what_was_read(self) -> Self:
        wrong = []
        if not ID.fullmatch(self.id):
            wrong.append("a reference's id is small letters and digits, joined by hyphens")
        if not self.passages:
            wrong.append("a reference holds at least one passage: a source nothing was kept from is not one")
        if [one.n for one in self.passages] != list(range(1, len(self.passages) + 1)):
            wrong.append("the passages of a reference are numbered 1, 2, 3, ... in order")
        if not all(one.where.strip() and one.words.strip() for one in self.passages):
            wrong.append("a passage says where in the work it stands, and has words")
        if wrong:
            raise ValueError("; ".join(wrong))
        return self


class ReferencesFile(Record):
    """references.json."""

    version: Literal[1]
    references: tuple[Reference, ...]


class Held(StrEnum):
    """What holding a kept passage against the kept copy of its source came to."""

    FOUND = "found"
    NOT_FOUND = "not found"
    CHANGED = "the copy has changed"
    NO_COPY = "no copy on this computer"
    NEVER_KEPT = "no copy was kept"


# What shows a passage to be wrong, or no longer shown right. A copy that is not here shows neither.
FAILS = frozenset({Held.NOT_FOUND, Held.CHANGED})


class Holding(Record):
    """One kept passage, held against the kept copy."""

    reference: str
    passage: int
    where: str
    held: Held


def folded(text: str) -> str:
    """A text as it is compared: letters a PDF joins into one sign are taken apart again, and white space is
    left out altogether, because the text taken from a PDF ends lines and breaks words wherever the page
    did. Control signs are left out too: they are not writing, and the text of an old PDF carries them where
    the page has a digit. Nothing else is forgiven."""
    plain = unicodedata.normalize("NFKC", text)
    return "".join(sign for sign in plain if not sign.isspace() and unicodedata.category(sign) != "Cc")


def held(passage: Passage, kept: Kept | None, copy: bytes | None) -> Held:
    """Whether the words of `passage` are in the kept copy, whose content now is `copy` (None when the file
    is not on this computer)."""
    if kept is None:
        return Held.NEVER_KEPT
    if copy is None:
        return Held.NO_COPY
    if fingerprint(copy) != kept.fingerprint:
        return Held.CHANGED
    text = copy.decode("utf-8", errors="replace")
    return Held.FOUND if folded(passage.words) in folded(text) else Held.NOT_FOUND


def holdings(reference: Reference, copy: bytes | None) -> tuple[Holding, ...]:
    """Every passage of one reference, held against its kept copy."""
    return tuple(
        Holding(reference=reference.id, passage=one.n, where=one.where, held=held(one, reference.kept, copy))
        for one in reference.passages
    )
