"""What a critic is shown of a claim.

A critic is worth something only while it has seen nothing but what its recipe is for. So there are two views
and nothing else. One is for a critic that reads a proof: the claim's statement and the steps of its proof.
The other is for a critic that must work out the answer itself: the question the claim answers and the names
of the numbers wanted, without the statement, the proof or any number of ours. Neither holds the claim's
title, the label typed by hand, its evidence, where it was written down or which idea it came from. A recipe's
question is made of a view and never of a claim, so it cannot show a critic more even by mistake.
"""

from __future__ import annotations

from suite.domain.claims import Claim, Step
from suite.domain.shapes import Record


class View(Record):
    statement: str
    steps: tuple[Step, ...] = ()

    @property
    def proof(self) -> str:
        """The proof as numbered lines, as a critic reads it and points into it."""
        return "\n".join(f"Step {step.n}. {step.text}" for step in self.steps)


class Blind(Record):
    question: str = ""  # empty when no question is written for the claim
    wanted: tuple[str, ...] = ()  # the numbers it asks for, by name, in order

    @property
    def numbered(self) -> str:
        """The numbers wanted as numbered lines, in the order the answer must give them."""
        return "\n".join(f"{n}. {name}" for n, name in enumerate(self.wanted, start=1))


def view(claim: Claim) -> View:
    return View(statement=claim.statement, steps=claim.proof)


def blind(claim: Claim) -> Blind:
    asked = claim.forecast
    if asked is None:
        return Blind()
    return Blind(question=asked.question, wanted=tuple(one.name for one in asked.quantities))
