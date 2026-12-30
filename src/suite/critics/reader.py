"""The recipe "reader": the critic reads a text as a stranger would, and says what it takes it to claim.

It is shown the text that would be handed in and nothing else: no claim of ours, no evidence, no word on how
the text was made. What comes back is a list of what a reader would come away believing, each with how firmly
the text seems to establish it and the words it rests on. We then hold that list against our claims. A
sentence that a reader takes for more than its claim says is a mistake of the text, whatever we meant by it.
"""

from __future__ import annotations

from typing import Literal

from suite.critics import recipe
from suite.critics.recipe import Recipe
from suite.critics.subjects import Written
from suite.critics.views import Read, read
from suite.domain.asking import Effort
from suite.domain.reviews import Gathered, Said
from suite.domain.shapes import Record

SYSTEM = (
    "You read one short research text as a careful stranger would: someone who works in the field and "
    "knows nothing of how the text was made. You have nothing to compute with and nothing to look anything "
    "up in. Give your answer once, as one JSON object in the shape asked for, and nothing else."
)
TASK = """\
Say what a reader would take this text to claim.

You are not asked whether any of it is true. Read it as the stranger would who has this text and nothing \
else, and write down what they would come away believing its authors have shown, and how firmly.

1. List every claim a reader would take the text to make, one at a time, each as one sentence that stands \
by itself: its quantities named, and the range, the cases and the conditions it holds for as the reader \
would understand them. Include what the text only implies: what a heading promises, what a "so" or a "not" \
concludes, what a comparison suggests, and what a number given without a condition would be taken to hold \
for.
2. For each, say how firmly the reader would take it to be established: "proved" (a proof checked by a \
machine, or a complete proof), "argued" (reasoning that is given or pointed at, short of that), "computed" \
(a calculation on particular cases), "cited" (someone else's word) or "asserted" (stated with nothing said \
of how it is known). Go by what the text says of itself and by how it reads, also where the two pull apart.
3. Give the words of the text it rests on, quoted exactly.
4. List every place a reader could take two ways, with both readings; and every term, symbol or reference \
that the text uses without explaining it and that the reader would need.

Reply with one JSON object with these fields:
"headline": in one sentence, what the reader would say this text found.
"claims": the claims, in the order of the text. Each has "says": the claim as the reader takes it, in one \
sentence that stands by itself; "how_firmly": one of "proved", "argued", "computed", "cited", "asserted"; \
"words": the words of the text it rests on, quoted exactly.
"two_ways": the places that can be read two ways, each with both readings; an empty list when there are none.
"unexplained": the terms, symbols and references a reader would need and is not given; an empty list when \
there are none.
"""


class Taken(Record):
    """One claim a reader takes a text to make."""

    says: str
    how_firmly: Literal["proved", "argued", "computed", "cited", "asserted"]
    words: str


class Reply(recipe.Reply):
    """What the critic gives back."""

    headline: str
    claims: tuple[Taken, ...]
    two_ways: tuple[str, ...]
    unexplained: tuple[str, ...]

    def said(self) -> Said:
        return Gathered(claims=tuple(one.says for one in self.claims))


def prompt(shown: Read) -> str:
    return f"THE TEXT\n{shown.text.strip()}\n\n{TASK}"


def lacks(shown: Read) -> str | None:
    return None if shown.text.strip() else "the text is empty"


RECIPE = Recipe(
    id="reader",
    what="read the text as a stranger would and say what it is taken to claim",
    system=SYSTEM,
    of=Written,
    shows=read,
    prompt=prompt,
    lacks=lacks,
    answer=Reply,
    effort=Effort.HIGH,
    # As for "scope": the limit is wide until what a question really takes has been measured.
    max_output_tokens=32_000,
)
