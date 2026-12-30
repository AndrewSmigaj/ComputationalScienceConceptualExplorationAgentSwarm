"""The first question of a colleague round: all of an opening, and three things asked of the colleague.

A colleague is asked what it would try that is not there, where the reasoning looks weakest, and what known
result the work resembles. It is told that agreeing is worth nothing, that it can look nothing up and so
must say how sure it is of whatever it cites, and that "none" is an answer. Its answer comes back as lists,
so that each point can be answered one by one and counted.
"""

from __future__ import annotations

from typing import Literal

from suite.colleagues.views import Shown
from suite.domain.asking import Effort, Model, Question, Role, answer_shape
from suite.domain.rounds import Kind, Point, point_id
from suite.domain.shapes import Record

WHAT = "what to try that is not there, where the reasoning is weakest, what known result it resembles"
# A colleague works as Claude itself does (the owner's decision D18): at the thinking setting Claude runs
# at, and with no limit of ours on what it may write. The one limit left is its maker's. A limit of ours,
# 24,000 tokens, was tried first (2026-12-29): the model thought past it four times and never answered.
EFFORT = Effort.XHIGH

SYSTEM = (
    "You are a colleague on a piece of mathematical research. Another researcher, Claude, has explored an "
    "open question and asks for your view of the work. You have nothing to compute with and nothing to "
    "look anything up in: whatever you cite, you cite from memory, and you say how sure you are of it. "
    "Agreeing is worth nothing here; a different view is what you are asked for. Give your answer once, as "
    "one JSON object in the shape asked for, and nothing else."
)
TASK = """\
WHAT IS ASKED OF YOU

1. What would you try that is not there? An idea, a reframing, a computation or a line of proof that \
neither the ideas, nor the log's candidate next checks, nor the technique index already hold. For each: \
what it is, why you expect it to tell us something, and the smallest first step that would show whether it \
is alive (where you can, one that a short program or an hour by hand would settle).

2. Where does the reasoning look weakest? A statement trusted further than what it rests on allows, a step \
that does not follow, a number that looks wrong, a conclusion drawn from small cases that may not carry. \
For each: which statement or idea (by its label, as S5 or R-4), what is weak, and what would settle it.

3. What known results does this resemble? A theorem, a method or a line of work that a statement or an \
idea here matches, repeats or contradicts, and that the log does not already cite for it. For each: which \
statement or idea, the result with its authors and year as far as you remember them, what it says about \
ours, and how sure you are of it. Do not present a guess as a reference.

Give at most five of each, the ones you would put first. Fewer is fine, and so is none: a point that is \
not worth the reader's time is worth nothing here.

Reply with one JSON object with these fields:
"reading": how you read the work as a whole, in at most three sentences.
"to_try": a list; each entry has "what", "why" and "first_step".
"weakest": a list; each entry has "where", "what" and "settle".
"resembles": a list; each entry has "where", "result", "says" and "sure" (one of "sure", "fairly sure", \
"unsure").
"""
INDEX_LEAD = (
    "Each line is one technique: its name, where it comes from (known: from the literature or the hub; "
    "ours: a move one of our runs made), how far it is trusted, and when to reach for it. You are shown "
    "the index only, not the entries."
)


class ToTry(Record):
    what: str
    why: str
    first_step: str


class Weak(Record):
    where: str
    what: str
    settle: str


class Resembles(Record):
    where: str
    result: str
    says: str
    sure: Literal["sure", "fairly sure", "unsure"]


class Reply(Record):
    """What the colleague gives back."""

    reading: str
    to_try: tuple[ToTry, ...]
    weakest: tuple[Weak, ...]
    resembles: tuple[Resembles, ...]

    def points(self, model: str) -> tuple[Point, ...]:
        """Everything this reply says, one point each, under the colleague's name."""
        said: dict[Kind, list[dict[str, str]]] = {
            Kind.TRY: [
                {"what": one.what, "why": one.why, "first step": one.first_step} for one in self.to_try
            ],
            Kind.WEAK: [
                {"where": one.where, "what": one.what, "what would settle it": one.settle}
                for one in self.weakest
            ],
            Kind.KNOWN: [
                {"where": one.where, "result": one.result, "what it says": one.says, "how sure": one.sure}
                for one in self.resembles
            ],
        }
        return tuple(
            Point(id=point_id(model, kind, number), model=model, kind=kind, parts=parts)
            for kind, group in said.items()
            for number, parts in enumerate(group, start=1)
        )


def prompt(shown: Shown) -> str:
    return (
        f"THE LOG OF THE RUN\n{shown.log}\n\n"
        f"THE IDEAS OF THE RUN\n{shown.ideas}\n\n"
        f"THE INDEX OF OUR TECHNIQUE LIBRARY\n{INDEX_LEAD}\n\n{shown.techniques}\n\n"
        f"{TASK}"
    )


def lacks(shown: Shown) -> str | None:
    """What an opening lacks for a colleague to be asked about it, if anything."""
    missing = [
        what
        for what, text in (
            ("a log its claims are written down in", shown.log),
            ("ideas", shown.ideas),
            ("the technique library's index", shown.techniques),
        )
        if not text
    ]
    return f"there is nothing to show for: {', '.join(missing)}" if missing else None


def question(shown: Shown, model: Model, why: str) -> Question:
    """The first question of a round, made of what the colleague is shown and of nothing else. `why` says
    which round it belongs to and why this model is asked; it goes into the record and is never sent."""
    return Question(
        role=Role.COLLEAGUE,
        model=model.key,
        purpose=why,
        system=SYSTEM,
        prompt=prompt(shown),
        effort=EFFORT,
        max_output_tokens=model.most_written,
        answer_schema=answer_shape(Reply),
    )
