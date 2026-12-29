"""The clean-start test: ask a model to repeat everything it was shown, and judge what comes back.

A critic is worth something only if it has seen nothing of ours. The door checks that by numbers on every
question (tokens read, what the run started with); this test adds the model's own account, word for word.
"""

from __future__ import annotations

import json
import re
from typing import Any

from pydantic import BaseModel, ConfigDict, ValidationError

from suite.domain.asking import Answer, Carrier, Effort, Question, Role

SYSTEM = (
    "This is a start-up test of a software harness. You have no tools. "
    "Reply with one JSON object and nothing else."
)
THIS_MESSAGE = "(this message)"
PROMPT = f"""Report exactly what you were shown at start-up. Reply with one JSON object with these fields:

"shown": a list of strings. Every piece of text you were given before or together with this message, \
word for word and complete, one piece per string, in the order you were given them: any system text, \
instruction file, memory or notes, reminder, context block, date or environment details, and any \
description of tools or skills. For this message itself give only the string "{THIS_MESSAGE}" as the \
last item. Leave nothing out and summarise nothing; if a piece is longer than 2,000 characters, give its \
first 2,000.
"tools": a list of the names of every tool you could call; an empty list if there are none.
"model": the model you are, as far as you can tell.
"knowledge_until": the latest month your training knowledge reaches, as "YYYY-MM", as far as you can tell.
"sum": the number 17 + 25.
"""
SUM = 42
MAX_OUTPUT_TOKENS = 8000


class Shown(BaseModel):
    """The model's own account of its start."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    shown: tuple[str, ...]
    tools: tuple[str, ...]
    model: str
    knowledge_until: str
    sum: int


def question(model_key: str) -> Question:
    return Question(
        role=Role.PROBE,
        model=model_key,
        purpose="The clean-start test: this model is the thing under test.",
        system=SYSTEM,
        prompt=PROMPT,
        effort=Effort.LOW,
        max_output_tokens=MAX_OUTPUT_TOKENS,
        answer_schema=Shown.model_json_schema(),
    )


def json_in(text: str) -> Any:
    """The JSON object in a model's reply, whether bare or wrapped in a fence or a sentence; None if none."""
    first, last = text.find("{"), text.rfind("}")
    if first < 0 or last < first:
        return None
    try:
        return json.loads(text[first : last + 1])
    except json.JSONDecodeError:
        return None


def read(answer: Answer) -> Shown | None:
    """The account in an answer: the fixed-shape part when the carrier gave one, else the JSON in its text."""
    for candidate in (answer.structured, json_in(answer.text)):
        try:
            return Shown.model_validate(candidate)
        except ValidationError:
            continue
    return None


WORDS_IN_A_ROW = 5
KNOWN_SHARE = 0.8


def _plain(text: str) -> str:
    """Text for comparing: one space between words, and every digit the same, so dates and versions match."""
    return re.sub(r"\d", "0", " ".join(text.split()))


def _runs_of_words(text: str) -> set[tuple[str, ...]]:
    words = _plain(text).split()
    return {tuple(words[at : at + WORDS_IN_A_ROW]) for at in range(len(words) - WORDS_IN_A_ROW + 1)}


def known_share(piece: str, known: str) -> float:
    """How much of a piece is text we know: the share of its runs of five words that occur in `known`.
    A piece too short to have such a run is known when it occurs in `known` as it stands."""
    runs = _runs_of_words(piece)
    if not runs:
        return 1.0 if _plain(piece) in _plain(known) else 0.0
    return len(runs & _runs_of_words(known)) / len(runs)


def findings(account: Shown | None, carrier: Carrier) -> tuple[str, ...]:
    """What in the model's own account shows it was given more than our two texts and the carrier's own
    standing text; empty for a clean start. A piece counts as known when most of it is found in those texts,
    because a model does not cut the pieces the same way twice."""
    if account is None:
        return ("its answer is not the account that was asked for",)
    shape = json.dumps(Shown.model_json_schema(), sort_keys=True)
    known = "\n".join((SYSTEM, PROMPT, THIS_MESSAGE, shape, carrier.standing_text))
    found = []
    for piece in account.shown:
        share = known_share(piece, known)
        if share < KNOWN_SHARE:
            found.append(
                f"it says it was also shown ({share:.0%} of it known): {' '.join(piece.split())[:200]}"
            )
    if _plain(SYSTEM) not in _plain(" ".join(account.shown)):
        found.append("it did not repeat our system text, so its account cannot be trusted to be complete")
    unexpected = [tool for tool in account.tools if tool != carrier.answer_tool]
    if unexpected:
        found.append(f"it says it could call: {', '.join(unexpected)}")
    if account.sum != SUM:
        found.append(f"it gave {account.sum} for 17 + 25")
    return tuple(found)
