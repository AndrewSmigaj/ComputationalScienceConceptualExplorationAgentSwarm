"""The answer key of the critic lab: which of the items tried on critics are sound, and for the others
which steps are faulty, what is wrong with them, and which check tells the item from its sound version.

A critic is worth something only while it has not been told. So a key lies in a folder of its own that holds
no claim, and the parts that make what a critic is shown may not import this module (pyproject.toml,
[tool.suite.unseen]).
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Sequence
from enum import StrEnum
from typing import Literal, Self

from pydantic import model_validator

from suite.domain.claims import Claim
from suite.domain.shapes import Record


class Mistake(StrEnum):
    """The kind of mistake put into an item."""

    MISSING_HYPOTHESIS = "a missing hypothesis"
    UNJUSTIFIED_STEP = "an unjustified step"
    ALGEBRA_SLIP = "an algebra slip"


class Planted(Record):
    """The mistake put into an item on purpose."""

    kind: Mistake
    steps: tuple[int, ...]  # the faulty steps of the item's proof, by their numbers
    wrong: str  # what is wrong with them
    sound: str  # what the sound version says in their place
    check: str  # the check, declared beside the key, that tells the item from its sound version

    @model_validator(mode="after")
    def _says_all_of_it(self) -> Self:
        if not self.steps or list(self.steps) != sorted(set(self.steps)):
            raise ValueError("a planted mistake names its faulty steps, each once, in order")
        if not (self.wrong and self.sound and self.check):
            raise ValueError(
                "a planted mistake says what is wrong, what the sound version says, and names the check "
                "that tells the two apart"
            )
        return self


class Entry(Record):
    """What the key says of one item: it is sound, or this was planted in it."""

    item: str  # a claim of the claim set the key is to
    drawn_from: str  # the claim of ours it was written from
    planted: Planted | None = None  # nothing planted: the item is sound
    rests_on: str = ""  # a sound item: what says that it is sound

    @property
    def sound(self) -> bool:
        return self.planted is None

    @model_validator(mode="after")
    def _is_one_or_the_other(self) -> Self:
        if self.sound != bool(self.rests_on):
            raise ValueError(
                "a sound item says what its soundness rests on, and an item with a planted mistake does not"
            )
        return self


class Key(Record):
    """key.json."""

    version: Literal[1]
    to: str  # the claim set whose items it is the key to
    entries: tuple[Entry, ...]

    @property
    def checks(self) -> tuple[str, ...]:
        """The checks its entries name, each once."""
        return tuple(sorted({entry.planted.check for entry in self.entries if entry.planted}))


def mismatches(key: Key, items: Sequence[Claim]) -> tuple[str, ...]:
    """Where a key and the items it is to do not fit: an item the key says nothing of or speaks of twice,
    an entry for an item that is not there, a faulty step the item's proof does not have."""
    steps = {claim.id: len(claim.proof) for claim in items}
    times = Counter(entry.item for entry in key.entries)
    found = [f"the key speaks of '{item}' more than once" for item in sorted(times) if times[item] > 1]
    found += [f"the key says nothing of '{item}'" for item in steps if item not in times]
    for entry in key.entries:
        if entry.item not in steps:
            found.append(f"the key speaks of '{entry.item}', which {key.to} does not hold")
        elif entry.planted:
            found += [
                f"the key points at step {step} of {entry.item}, whose proof has {steps[entry.item]} steps"
                for step in entry.planted.steps
                if not 1 <= step <= steps[entry.item]
            ]
    return tuple(found)
