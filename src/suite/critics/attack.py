"""The recipe "attack": the critic finds the weakest step of a proof and says how a program could settle it.

The critic is never told whether the proof is sound. What it objects to is worth acting on only when it can
be checked, so the recipe asks for the step by its number, for the objection as a test a short program could
run, and for a counterexample with its values written out where there is one.
"""

from __future__ import annotations

from typing import Literal

from suite.critics.recipe import Recipe
from suite.critics.views import View
from suite.domain.asking import Effort
from suite.domain.shapes import Record

SYSTEM = (
    "You check one mathematical claim and its proof. You have no tools. You are not told whether the proof "
    "is sound: it may be, and it may not. Reply with one JSON object and nothing else."
)
TASK = """\
Attack the proof.

1. Find its weakest step: the one that is wrong, or that does not follow from the steps before it, or that \
uses something the claim does not grant. Rework every calculation yourself; do not take one on trust.
2. Say exactly what is wrong with that step or missing from it, so that someone else can check what you say.
3. Put your objection as a test that a short computer program could settle, with the values written out \
(for example: "for n = 3 the left side is 7 and the right side is 8"). If you have a counterexample to the \
step or to the claim itself, give it in full.

If after a real attempt every step holds, say so. An objection you cannot make exact is worth nothing here, \
so do not invent one.

Reply with one JSON object with these fields:
"working": your own working, as short as it can be and still be checked.
"verdict": "wrong" if a step or the claim is false; "gap" if a step is not justified as it is written, \
though it may be true; "sound" if every step holds.
"weakest_step": the number of the weakest step, also when your verdict is "sound".
"objection": what is wrong or missing; an empty string when your verdict is "sound".
"test": the test a program could run to settle it; an empty string when you have none.
"counterexample": the counterexample with its values; an empty string when you have none.
"""


class Reply(Record):
    """What the critic gives back."""

    working: str
    verdict: Literal["wrong", "gap", "sound"]
    weakest_step: int
    objection: str
    test: str
    counterexample: str


def prompt(shown: View) -> str:
    return f"THE CLAIM\n{shown.statement}\n\nITS PROOF\n{shown.proof}\n\n{TASK}"


def lacks(shown: View) -> str | None:
    return None if shown.steps else "its proof is not written as numbered steps, so there is none to point at"


RECIPE = Recipe(
    id="attack",
    what="find the weakest step of the proof and say how a program could settle it",
    system=SYSTEM,
    prompt=prompt,
    lacks=lacks,
    answer=Reply,
    effort=Effort.HIGH,
    max_output_tokens=8000,
)
