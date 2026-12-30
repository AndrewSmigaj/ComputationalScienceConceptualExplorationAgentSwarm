"""What a question can be about, as it is laid before a recipe: a claim with what it rests on, or a text.

Whoever asks lays the subject out; a recipe's view (views.py) then takes from it what the recipe is for and
nothing else. What is laid out is narrow already. Of a claim: the claim, and for each piece of its evidence
what the check it names says of itself where it is declared, with the Lean file such a check compiles. Of a
text: the text, and nothing of any claim. Reviews, ideas, logs and answer keys are never laid out.
"""

from __future__ import annotations

from suite.domain.claims import Claim, Evidence
from suite.domain.shapes import Record


class Rests(Record):
    """One piece of a claim's evidence, with what the check it names says of itself."""

    evidence: Evidence
    declared: str = ""  # lean, script: what the check is declared to do or to prove
    theorems: tuple[str, ...] = ()  # lean: the theorems the file is checked for, by their full names
    lean: str = ""  # lean: the file as it is written


class Claimed(Record):
    """A claim, and what each piece of its evidence rests on, in the order of its evidence."""

    claim: Claim
    rests: tuple[Rests, ...] = ()


class Written(Record):
    """A text, as it would be handed in."""

    text: str
