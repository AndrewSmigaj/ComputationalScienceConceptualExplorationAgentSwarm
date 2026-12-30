"""What a question can be about, as it is laid before a recipe: a claim with what it rests on, or a text.

Whoever asks lays the subject out; a recipe's view (views.py) then takes from it what the recipe is for and
nothing else. What is laid out is narrow already. Of a claim: the claim, and for each piece of its evidence
what the check it names says of itself where it is declared, with the Lean file such a check compiles, or
the passages kept from the source it names. Of a text: the text, the question it was written to answer where
the recipe holds it against that, and nothing of any claim. Reviews, ideas, logs and answer keys are never
laid out.
"""

from __future__ import annotations

from suite.domain.claims import Claim, Evidence
from suite.domain.references import Passage
from suite.domain.shapes import Record


class Rests(Record):
    """One piece of a claim's evidence, with what the check it names says of itself, or with the passages
    kept from the source it names."""

    evidence: Evidence
    declared: str = ""  # lean, script: what the check is declared to do or to prove
    theorems: tuple[str, ...] = ()  # lean: the theorems the file is checked for, by their full names
    lean: str = ""  # lean: the file as it is written
    passages: tuple[Passage, ...] = ()  # literature: the passages it rests on, as they were kept


class Claimed(Record):
    """A claim, and what each piece of its evidence rests on, in the order of its evidence."""

    claim: Claim
    rests: tuple[Rests, ...] = ()


class Written(Record):
    """A text, as it would be handed in; and, where it is to be held against the question it answers, that
    question as it was put."""

    text: str
    question: str = ""
