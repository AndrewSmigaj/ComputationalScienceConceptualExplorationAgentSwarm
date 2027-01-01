"""The hub's state, as Claude found it each time it looked.

Looking at the hub is Claude's to do, once at the start of a working session. A page shows what the last
look found and when; it never looks itself."""

from __future__ import annotations

from collections.abc import Sequence
from enum import StrEnum
from typing import Literal, Self

from pydantic import AwareDatetime, model_validator

from suite.domain.shapes import Record


class Found(StrEnum):
    ON = "on"
    OFF = "switched off"


class Look(Record):
    at: AwareDatetime
    found: Found


class LooksFile(Record):
    """Every look, oldest first (hub/looks.json)."""

    version: Literal[1]
    looks: tuple[Look, ...] = ()

    @model_validator(mode="after")
    def _in_order(self) -> Self:
        for earlier, later in zip(self.looks, self.looks[1:], strict=False):
            if later.at <= earlier.at:
                raise ValueError(f"the look of {later.at.isoformat()} is not later than the one before it")
        return self


class Standing(Record):
    """How the hub stands by the last look: what it found, and the first of the unbroken row of looks that
    found the same."""

    found: Found
    looked: AwareDatetime
    since: AwareDatetime


def standing(looks: Sequence[Look]) -> Standing | None:
    """How the hub stands by `looks`, oldest first; None when nobody has looked."""
    if not looks:
        return None
    last = looks[-1]
    since = last.at
    for look in reversed(looks):
        if look.found is not last.found:
            break
        since = look.at
    return Standing(found=last.found, looked=last.at, since=since)
