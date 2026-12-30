"""A forecast: the question a claim answers, put so that our answer is not in it, with our answer as numbers.

A model that is asked the question and has not seen our answer gives its own. Where the two agree, the claim
has a derivation that did not start from ours; where they differ, one of the two is wrong, and which one is
for a check or a person to settle. The comparison itself is arithmetic and is done here.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Self

from pydantic import model_validator

from suite.domain.formulas import Unreadable, value_of
from suite.domain.shapes import Record


class Quantity(Record):
    """One number the question asks for, and our own value for it."""

    name: str  # what is asked for, in the question's own words
    ours: str  # our value, as a short formula the suite works out: ln(5)/ln(1.5)
    within: float  # how far a model's number may lie from ours and still agree

    @property
    def value(self) -> float:
        return value_of(self.ours)

    @model_validator(mode="after")
    def _can_be_compared(self) -> Self:
        if not self.name:
            raise ValueError("a quantity has a name, by which the question asks for it")
        if self.within < 0:
            raise ValueError("how far a number may lie from ours is not negative")
        try:
            value_of(self.ours)
        except Unreadable as wrong:
            raise ValueError(f"our value for '{self.name}' cannot be worked out: {wrong}") from None
        return self


class Forecast(Record):
    question: str  # complete in itself: whoever answers it is shown nothing else
    quantities: tuple[Quantity, ...]  # what it asks for, in the order it asks

    @model_validator(mode="after")
    def _asks_for_something(self) -> Self:
        names = [one.name for one in self.quantities]
        if not self.question or not names or len(set(names)) != len(names):
            raise ValueError(
                "a forecast has a question and asks for at least one number, each by its own name"
            )
        return self


def differences(forecast: Forecast, values: Sequence[float]) -> tuple[str, ...]:
    """Where a model's own numbers, given in the order the question asks for them, are not ours. Empty when
    every one of them agrees."""
    asked = len(forecast.quantities)
    if len(values) != asked:
        return (f"it gave {len(values)} number(s) where {asked} were asked for",)
    return tuple(
        f"{one.name}: it gave {given:.6g}, and ours is {one.value:.6g} ({one.ours})"
        for one, given in zip(forecast.quantities, values, strict=True)
        if abs(given - one.value) > one.within
    )
