"""The recipe "scope": the critic holds a claim against what it rests on, and says where it says more.

Our commonest mistake is not a wrong step. It is a statement that says more than was shown: "never" where
five variables were searched, a name for a quantity that the computation does not give it, a value printed
without the constant it depends on. A critic that reads a proof does not see this, because nothing in the
proof is wrong. This one is shown the statement beside each piece of its evidence, with how much that piece
is said to cover and what its check says of itself, and is asked only for the places where the statement
goes further. It takes the evidence at its word; whether the evidence is right is for checks and for the
critic that reads the proof.
"""

from __future__ import annotations

from typing import Literal

from suite.critics import recipe
from suite.critics.recipe import Recipe
from suite.critics.subjects import Claimed
from suite.critics.views import Scoped, Support, scoped
from suite.domain.claims import Covers, Kind
from suite.domain.reviews import Finding, Said
from suite.domain.shapes import Record

SYSTEM = (
    "You hold one mathematical claim against the evidence it is said to rest on. You have nothing to "
    "compute with and nothing to look anything up in: work by reasoning alone. You are not told whether "
    "the claim says more than its evidence covers: it may, and it may not. Give your answer once, as one "
    "JSON object in the shape asked for, and nothing else."
)
TASK = """\
Hold the claim against what it rests on.

You are not asked whether the evidence is right. Take each piece at its word: a script did what it is \
declared to do, a Lean file proves the theorems written in it, an argument by hand proves what its steps \
reach, a source says what it is said to say. Where an argument by hand is written out, you are not asked \
whether its steps are right (another reader is asked that), only which assertions of the claim they reach. \
The question is only whether the claim says more than its evidence, taken at its word, covers.

1. Take the claim apart into what it asserts, one assertion at a time: every sentence, every number with \
the range or the cases it is asserted for, every name it gives to a quantity, every conclusion it draws.
2. For each assertion, find what covers it and how far: proved in general (by the Lean file as it is \
written, or by the steps of the argument by hand), computed on instances (which ones), or resting on \
someone else's word.
3. Find every place where the claim says more than what covers it. The ways this happens:
   - a general statement where only instances were computed, or a range, a size or a depth beyond the ones \
that were;
   - a quantity given a name or a meaning that the evidence does not give it: the evidence computes one \
thing and the claim calls it another;
   - a condition the result depends on (a constant, a window, a way of counting, somebody else's result) \
that the claim leaves out;
   - a conclusion that none of the evidence bears;
   - something asserted for which no evidence is listed at all;
   - a part said to be covered by a piece of evidence that, as it is described or written, does not reach it.
4. For each such place give the words of the claim, what the evidence covers there, and how the claim would \
have to read to say no more than that.

A claim that says how far each of its parts reaches, and is covered that far, says no more than its \
evidence covers: say so. An excess you cannot point to in the words of the claim is worth nothing here, so \
do not invent one.

Reply with one JSON object with these fields:
"working": the assertions and what covers each, as short as it can be and still be checked.
"verdict": "says more" if at least one place in the claim says more than its evidence covers; "covered" if \
none does.
"excess": those places, the most serious first; an empty list when your verdict is "covered". Each has \
"words": the words of the claim, quoted exactly; "covered": what the evidence covers there, and which piece \
of it; "would_read": how those words would have to read to say no more.
"""

_KIND = {
    Kind.LEAN: "A proof in Lean, checked by compiling the file.",
    Kind.SCRIPT: "A script: a program that was run, and whose results were kept.",
    Kind.BY_HAND: "An argument by hand.",
    Kind.LITERATURE: "A published source.",
    Kind.HUB: "A statement on a public research hub, by someone else.",
}
_COVERS = {
    Covers.WHOLE: "the whole claim",
    Covers.PART: "a part of the claim",
    Covers.INSTANCES: "instances only",
}


class Excess(Record):
    """One place where a claim says more than its evidence covers."""

    words: str
    covered: str
    would_read: str


class Reply(recipe.Reply):
    """What the critic gives back."""

    working: str
    verdict: Literal["says more", "covered"]
    excess: tuple[Excess, ...]

    def said(self) -> Said:
        if self.verdict == "covered":
            return Finding(objects=False)
        places = (f"'{one.words}': {one.covered} Would read: {one.would_read}" for one in self.excess)
        return Finding(objects=True, text="\n".join(places))


def _piece(number: int, one: Support, in_steps: bool) -> str:
    """One piece of evidence as the critic reads it: what kind it is, how much of the claim it is said to
    cover, and what it says of itself."""
    reach = _COVERS[one.covers] + (f": {one.what}" if one.what else "")
    lines = [f"Evidence {number}. {_KIND[one.kind]} Said to cover {reach}."]
    match one.kind:
        case Kind.LEAN:
            lines.append(f"What the file is declared to prove: {one.declared}")
            lines.append(f"The theorems it is checked for: {', '.join(one.theorems)}")
            lines.append(f"The Lean file as it is written:\n{one.lean.strip()}")
        case Kind.SCRIPT:
            lines.append(f"What the script is declared to do: {one.declared}")
        case Kind.BY_HAND:
            lines.append(
                "It is written out below, in numbered steps."
                if in_steps
                else "It is not written out in steps, so it is not shown to you."
            )
        case Kind.LITERATURE:
            lines.append(f"The source: {one.source}")
            lines.append(
                "The source itself was opened and read."
                if one.opened
                else "The source itself was not opened: it is known from a summary only."
            )
            for kept in one.passages:
                lines.append(f'Kept from it, word for word ({kept.where}): "{kept.words}"')
                if kept.shows:
                    lines.append(f"What the page shows there, read by eye: {kept.shows}")
        case Kind.HUB:
            lines.append(f"Where: {one.source}")
    return "\n".join(lines)


def prompt(shown: Scoped) -> str:
    in_steps = bool(shown.steps)
    pieces = "\n\n".join(_piece(n, one, in_steps) for n, one in enumerate(shown.supports, start=1))
    by_hand = "\n".join(f"Step {step.n}. {step.text}" for step in shown.steps)
    argument = f"THE ARGUMENT BY HAND, IN NUMBERED STEPS\n{by_hand}\n\n" if in_steps else ""
    return f"THE CLAIM\n{shown.statement}\n\nWHAT IT RESTS ON\n{pieces}\n\n{argument}{TASK}"


def lacks(shown: Scoped) -> str | None:
    if not shown.supports:
        return "no evidence is recorded for it, so there is nothing to hold it against"
    if any(one.kind is Kind.LEAN and not one.lean.strip() for one in shown.supports):
        return "the Lean file of one of its checks is not there to be shown"
    return None


RECIPE = Recipe(
    id="scope",
    what="hold the claim against what it rests on and say where it says more",
    system=SYSTEM,
    of=Claimed,
    shows=scoped,
    prompt=prompt,
    lacks=lacks,
    answer=Reply,
    part=(
        "whether the statement says more than its evidence covers (the look 'scope'); the proof was not shown"
    ),
)
