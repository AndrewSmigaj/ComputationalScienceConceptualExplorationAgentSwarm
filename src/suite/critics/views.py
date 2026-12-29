"""What a critic is shown of a claim.

A critic is worth something only while it has seen nothing but the claim. So a view is made of a claim's
statement and the steps of its proof and of nothing else: not its title, not the label typed by hand, not
its evidence, not where it was written down or which idea it came from. A recipe is handed a view and never
a claim, so it cannot show a critic more even by mistake.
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


def view(claim: Claim) -> View:
    return View(statement=claim.statement, steps=claim.proof)
