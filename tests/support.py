"""Made-up values for the tests: a model, a yes, a question, an answer; each can be changed field by field."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

from suite.domain.asking import (
    Answer,
    Carrier,
    Effort,
    Model,
    Question,
    Role,
    RunRecord,
    StartUp,
    Status,
    Usage,
    Yes,
)

MODEL = Model(key="small", name="maker-small-1", title="Small 1", knowledge="2026-01")
OTHER_MODEL = Model(key="large", name="maker-large-1", title="Large 1", knowledge="2026-01")
MODELS = {MODEL.key: MODEL, OTHER_MODEL.key: OTHER_MODEL}
# Nobody's: the tests never hold a real private string.
PRIVATE = ("Jordan Example", "jexample@example.org", "/home/jexample")
NOON = datetime(2026, 1, 2, 12, 0, 0, tzinfo=timezone(timedelta(hours=-8)))
# A made-up carrier: it adds one answer tool, one agent, one plug-in and up to 100 tokens of its own text.
CARRIER = Carrier(
    answer_tool="GiveAnswer",
    agents=frozenset({"built-in-agent"}),
    plugins=frozenset({"built-in-plugin"}),
    tokens=100,
    standing_text="You are carried by a made-up program. Today's date is 2026-01-02.",
)


def a_question(**changes: Any) -> Question:
    fields: dict[str, Any] = {
        "role": Role.CRITIC,
        "model": MODEL.key,
        "purpose": "A made-up question.",
        "system": "You check one claim.",
        "prompt": "Is step 2 justified?",
        "effort": Effort.LOW,
        "max_output_tokens": 1000,
    }
    return Question(**(fields | changes))


def a_yes(**changes: Any) -> Yes:
    fields: dict[str, Any] = {
        "id": "made-up-yes",
        "given": "2026-01-02 11:00",
        "record": "a made-up decision log",
        "covers": "Two questions to the small model.",
        "roles": frozenset({Role.CRITIC}),
        "models": frozenset({MODEL.key}),
        "questions_per_model": 2,
        "tokens": 10_000,
    }
    return Yes(**(fields | changes))


def a_start(**changes: Any) -> StartUp:
    fields: dict[str, Any] = {
        "model": MODEL.name,
        "tools": (),
        "mcp_servers": (),
        "skills": (),
        "commands": (),
        "agents": (),
        "plugins": (),
        "key_source": "none",
        "carrier_version": "0.0.0",
    }
    return StartUp(**(fields | changes))


def an_answer(**changes: Any) -> Answer:
    fields: dict[str, Any] = {
        "raw": "{}",
        "text": "Step 2 is justified.",
        "start": a_start(),
        "models_used": (MODEL.name,),
        "usage": Usage(input=40, output=60),
    }
    return Answer(**(fields | changes))


def a_record(**changes: Any) -> RunRecord:
    question = changes.pop("question", a_question())
    fields: dict[str, Any] = {
        "id": "20260102-120000-critic-small",
        "at": NOON.isoformat(),
        "status": Status.ANSWERED,
        "question": question,
        "model_name": changes.pop("model_name", None) or MODELS[question.model].name,
        "yes": "made-up-yes",
        "estimate": 1500,
        "answer": an_answer(),
    }
    return RunRecord(**(fields | changes))
