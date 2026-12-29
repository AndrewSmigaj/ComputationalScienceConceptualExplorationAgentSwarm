"""A question to another model: its shape, the yes that covers it, the record kept, and the rules of the door.

The rules are here and not in the door itself so that each can be tested with plain values: when a question
is refused, how its tokens are estimated, and what makes a start not clean.
"""

from __future__ import annotations

import json
import math
from collections.abc import Sequence
from enum import StrEnum
from typing import Any, Literal

from suite.domain.shapes import Record, map_strings

# A token is at least about three characters of English or mathematics, so this never counts too few.
CHARS_PER_TOKEN = 3
PRIVATE = "[private]"


class Role(StrEnum):
    PROBE = "probe"  # a test of the door itself
    CRITIC = "critic"  # sees only what its recipe gives it; its result counts toward trust
    COLLEAGUE = "colleague"  # sees more and suggests; its agreement counts for nothing


class Effort(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    XHIGH = "xhigh"
    MAX = "max"


class Model(Record):
    """A model the suite may ask. Its full name is written in config/models.toml and nowhere else."""

    key: str
    name: str
    title: str
    knowledge: str


class Question(Record):
    role: Role
    model: str  # a key of config/models.toml
    purpose: str  # why this question, and why this model
    system: str  # the whole standing text the model is given; nothing else is added by us
    prompt: str
    effort: Effort
    max_output_tokens: int
    answer_schema: dict[str, Any] | None = None

    @property
    def sent(self) -> str:
        return self.system + self.prompt


class Yes(Record):
    """One go-ahead of the owner's for questions to other models, with its limits."""

    id: str
    given: str  # when
    record: str  # where it is written down
    covers: str  # what it covers, in plain words
    roles: frozenset[Role]
    models: frozenset[str]
    questions_per_model: int
    tokens: int


class Usage(Record):
    input: int = 0
    cache_write: int = 0
    cache_read: int = 0
    output: int = 0

    @property
    def read(self) -> int:
        """Every token the model was shown, however it was billed."""
        return self.input + self.cache_write + self.cache_read

    @property
    def total(self) -> int:
        return self.read + self.output


class Launch(Record):
    """Exactly how the carrying program was started."""

    argv: tuple[str, ...]
    env: dict[str, str]
    cwd: str
    stdin: str


class StartUp(Record):
    """What the run itself reports it started with."""

    model: str
    tools: tuple[str, ...]
    mcp_servers: tuple[str, ...]
    skills: tuple[str, ...]
    commands: tuple[str, ...]
    agents: tuple[str, ...]
    plugins: tuple[str, ...]
    key_source: str
    carrier_version: str


class Carrier(Record):
    """What the program that carries a question adds to a clean start by its own doing. A start with more
    than the question and this is not clean."""

    answer_tool: str = ""  # the one tool it adds when a fixed answer shape is asked for
    agents: frozenset[str] = frozenset()
    plugins: frozenset[str] = frozenset()
    tokens: int = 0  # the most its own standing text takes
    standing_text: str = ""  # that text, as a reviewed clean start reported it


class Answer(Record):
    """What a runner brings back. `raw` is everything the program printed, kept whatever else went wrong;
    it stays on this computer (session ids and account details are in it) and is not part of the record."""

    raw: str = ""
    text: str = ""
    structured: dict[str, Any] | None = None
    start: StartUp | None = None
    models_used: tuple[str, ...] = ()
    usage: Usage = Usage()
    cost_usd: float | None = None
    seconds: float = 0.0
    error: str = ""  # empty when the question was answered
    launch: Launch | None = None


class Status(StrEnum):
    DRY_RUN = "dry run"  # written to be read; nothing was sent
    ANSWERED = "answered"
    FAILED = "failed"  # tried; no usable answer, and the answer's error says why


class RunRecord(Record):
    version: Literal[1] = 1
    id: str
    at: str
    status: Status
    question: Question
    model_name: str
    yes: str
    estimate: int  # tokens, worst case, worked out before sending
    answer: Answer | None = None

    @property
    def spent(self) -> int:
        return self.answer.usage.total if self.answer else 0


def tokens_sent_at_most(question: Question, carrier: Carrier) -> int:
    """The most a clean start can read for this question: our text and the answer shape, counted generously,
    and the carrier's own standing text."""
    shape = json.dumps(question.answer_schema) if question.answer_schema else ""
    return math.ceil((len(question.sent) + len(shape)) / CHARS_PER_TOKEN) + carrier.tokens


def estimate(question: Question, carrier: Carrier) -> int:
    """The most tokens this question can cost: what is sent, and the most the model may write."""
    return tokens_sent_at_most(question, carrier) + question.max_output_tokens


def private_hits(text: str, private: Sequence[str]) -> list[tuple[int, int]]:
    """Where `text` contains a private string: (its number in the list from 1, the character position)."""
    lowered = text.lower()
    return [
        (number, lowered.index(entry.lower()))
        for number, entry in enumerate(private, start=1)
        if entry and entry.lower() in lowered
    ]


def redact(text: str, private: Sequence[str]) -> str:
    """`text` with every private string replaced, whatever its capitals."""
    for entry in sorted((e for e in private if e), key=len, reverse=True):
        lowered, needle, kept, at = text.lower(), entry.lower(), [], 0
        while (found := lowered.find(needle, at)) >= 0:
            kept += [text[at:found], PRIVATE]
            at = found + len(needle)
        text = "".join([*kept, text[at:]])
    return text


def redacted(answer: Answer, private: Sequence[str]) -> Answer:
    """The answer as it may be written down: no private string anywhere in it."""
    return Answer.model_validate(
        map_strings(answer.model_dump(mode="json"), lambda text: redact(text, private))
    )


def refusal(
    question: Question,
    model: Model | None,
    yes: Yes | None,
    earlier: Sequence[RunRecord],
    private: Sequence[str],
    carrier: Carrier,
) -> str | None:
    """Why the door will not send this question, or None when it may. Never repeats a private string."""
    for name, text in (
        ("system text", question.system),
        ("prompt", question.prompt),
        ("purpose", question.purpose),
    ):
        for number, position in private_hits(text, private):
            return f"the {name} contains private string number {number} of the list, at character {position}"
    if model is None:
        return f"'{question.model}' is not a model in config/models.toml"
    if yes is None:
        return "no yes of the owner's is named for this question, or the one named is not in config/yes.toml"
    if question.role not in yes.roles:
        return f"the yes '{yes.id}' does not cover a {question.role.value}'s question"
    if question.model not in yes.models:
        return f"the yes '{yes.id}' does not cover the model '{question.model}'"
    under_this_yes = [r for r in earlier if r.yes == yes.id and r.spent > 0]
    asked = sum(1 for r in under_this_yes if r.question.model == question.model)
    if asked >= yes.questions_per_model:
        allowed = f"{yes.questions_per_model} question(s) to '{question.model}'"
        return f"the yes '{yes.id}' covers {allowed}, and {asked} were asked"
    spent, needed = sum(r.spent for r in under_this_yes), estimate(question, carrier)
    if spent + needed > yes.tokens:
        return (
            f"the yes '{yes.id}' covers {yes.tokens} tokens; {spent} are spent and this one may take {needed}"
        )
    return None


def start_findings(record: RunRecord, carrier: Carrier) -> tuple[str, ...]:
    """Everything in a record that shows the model was given more than the question and what the carrier
    adds by itself; empty for a clean start. Worked out from the record each time, never stored, so every
    record is judged by the rules as they stand."""
    answer, question = record.answer, record.question
    if answer is None:
        return ()
    found = []
    start = answer.start
    if start is None:
        found.append("the run did not report what it started with")
    else:
        answer_tool = {carrier.answer_tool} if question.answer_schema and carrier.answer_tool else set()
        for what, names, expected in (
            ("tools", start.tools, answer_tool),
            ("tool servers", start.mcp_servers, set()),
            ("skills", start.skills, set()),
            ("commands", start.commands, set()),
            ("agents", start.agents, carrier.agents),
            ("plug-ins", start.plugins, carrier.plugins),
        ):
            extra = [name for name in names if name not in expected]
            if extra:
                found.append(f"it started with {what} a clean start does not have: {', '.join(extra)}")
        if start.model != record.model_name:
            found.append(f"it started as the model '{start.model}', not '{record.model_name}'")
    others = [name for name in answer.models_used if name != record.model_name]
    if others:
        found.append(f"other models were used as well: {', '.join(others)}")
    most = tokens_sent_at_most(question, carrier)
    if answer.usage.read > most:
        found.append(f"it read {answer.usage.read} tokens, and a clean start reads at most {most}")
    if PRIVATE in answer.text:
        found.append("its answer held a private string (removed before it was written down)")
    return tuple(found)
