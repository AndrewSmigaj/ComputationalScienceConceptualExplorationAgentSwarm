"""The recipe "forecast": the critic is asked the question a claim answers, and never shown our answer.

It sees the question and the names of the numbers wanted, and nothing of the claim itself: not its statement,
not its proof, not a number of ours. What comes back is its own derivation. The suite holds its numbers
against ours; that they agree is worth something only because it could not have started from ours.
"""

from __future__ import annotations

from suite.critics import recipe
from suite.critics.recipe import Recipe
from suite.critics.subjects import Claimed
from suite.critics.views import Blind, blind
from suite.domain.asking import Effort
from suite.domain.reviews import Numbers, Said

SYSTEM = (
    "You answer one mathematical question. You have nothing to compute with and nothing to look anything up "
    "in: work by reasoning alone. Give your answer once, as one JSON object in the shape asked for, and "
    "nothing else."
)
TASK = """\
Work the answer out yourself from the definitions given. Nobody else's answer is shown to you. If you cannot \
derive one of the numbers, give your best value for it and say in your working that it is not derived.

Reply with one JSON object with these fields:
"working": your derivation, as short as it can be and still be checked.
"values": the numbers asked for, in the order they are listed above, each as a decimal with at least four \
digits after the point.
"forms": the exact form of each number, in the same order (for example "ln 2 / ln 3"); an empty string for \
a number that has no closed form.
"""


class Reply(recipe.Reply):
    """What the critic gives back."""

    working: str
    values: tuple[float, ...]
    forms: tuple[str, ...]

    def said(self) -> Said:
        return Numbers(values=self.values)


def prompt(shown: Blind) -> str:
    return f"THE QUESTION\n{shown.question}\n\nGIVE THESE NUMBERS, IN THIS ORDER\n{shown.numbered}\n\n{TASK}"


def lacks(shown: Blind) -> str | None:
    return None if shown.question else "no question is written for it that leaves our answer out"


RECIPE = Recipe(
    id="forecast",
    what="answer the question the claim answers, without having seen our answer",
    system=SYSTEM,
    of=Claimed,
    shows=blind,
    prompt=prompt,
    lacks=lacks,
    answer=Reply,
    effort=Effort.HIGH,
    max_output_tokens=16_000,
)
