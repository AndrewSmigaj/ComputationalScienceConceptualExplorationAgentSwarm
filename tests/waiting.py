"""Made-up questions for the owner, with what Claude decided and what comes up later: each can be changed."""

from __future__ import annotations

from typing import Any

from suite.domain.desk import Guarded
from suite.domain.shapes import Broken
from suite.domain.waiting import Ask, Decided, Later, Option, Waiting


def an_ask(ask_id: str = "colour", **changes: Any) -> Ask:
    """A question asked for now, with two choices, of which Claude would take the first."""
    fields: dict[str, Any] = {
        "id": ask_id,
        "topic": "The widget",
        "now": True,
        "source": "The colour of the widget",
        "question": "Which colour is the widget?",
        "about": "It has none yet.",
        "options": (
            Option(id="blue", label="Blue", effect="It is painted blue."),
            Option(id="red", label="Red", effect="It is painted red."),
        ),
        "pick": "blue",
        "why": "Blue hides the scratches.",
        "more": ("D7",),
    }
    return Ask(**(fields | changes))


# A question for when the owner likes, whose second choice is a yes to a question to another model.
LOOK = an_ask(
    "look",
    now=False,
    topic="Other models",
    source="Whether another model looks",
    question="Should another model look at the gear count?",
    about="Claude counted alone.",
    options=(
        Option(id="not-now", label="Not now", effect="Nothing is asked."),
        Option(id="one-look", label="Yes, one look", effect="One question.", guards=Guarded.MODEL),
    ),
    pick="not-now",
    why="It is in no text.",
    more=(),
)
# A question where Claude's own pick is a yes to an agent.
HELPER = an_ask(
    "helper",
    now=False,
    source="A helper for the sources",
    question="Should a helper read the sources?",
    options=(
        Option(id="read", label="Yes, a helper", effect="One helper.", guards=Guarded.AGENT),
        Option(id="leave", label="Leave them", effect="Nothing changes."),
    ),
    pick="read",
)
ROUNDED = Decided(
    id="rounded",
    source="The colour of the widget",
    what="Gear counts are rounded down.",
    why="A widget has no half gear.",
)
TASKS = Later(
    id="tasks",
    source="Which tasks come next",
    what="Which tasks come next",
    when="when the pause ends",
    so_far="Nothing is taken meanwhile.",
)


def some_questions(*asks: Ask) -> Waiting:
    """What waits for the owner in the made-up project: the colour and the look unless others are given."""
    return Waiting(version=1, asks=asks or (an_ask(), LOOK), decided=(ROUNDED,), later=(TASKS,))


class SomeQuestions:
    """The questions held in the test, in the place of their file. With `broken` it cannot be read."""

    def __init__(self, held: Waiting | None = None, broken: str = "") -> None:
        self.held, self.broken = held or some_questions(), broken

    def read(self) -> Waiting:
        if self.broken:
            raise Broken(self.broken)
        return self.held
