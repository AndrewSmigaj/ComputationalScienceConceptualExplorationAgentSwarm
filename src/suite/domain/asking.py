"""A question to another model: its shape, the yes that covers it, the record kept, and the rules of the door.

The rules are here and not in the door itself so that each can be tested with plain values: when a question
is refused, how its tokens are estimated, and what makes a start not clean.
"""

from __future__ import annotations

import json
import math
import re
from collections.abc import Sequence
from enum import StrEnum
from typing import Any, Literal

from pydantic import BaseModel, ValidationError

from suite.domain.private import MARK, hits
from suite.domain.shapes import Record

# How our text is counted when there is no tokenizer to ask: by what it is made of, and not by its length.
# A count by length (so many characters a token) was wrong twice: text with tables and ids took fewer
# characters a token than plain words, and text with formulas fewer again, so that a long question read more
# than its bound with nothing else loaded. Counted piece by piece, the bound follows the text: over the
# questions in runs/, short and long, a clean start read 400 to 850 tokens less than the most it may.
# Measured, not known: a kind of text not asked yet (a Lean file, say) is counted by the same rule, and its
# run would say so if the rule counted it too few.
_PIECES = re.compile(r"[A-Za-z]+|[0-9]+|\s+|.", re.DOTALL)
LETTERS_A_TOKEN = 4  # a word takes one token, and one more for every four letters past its first four
DIGITS_A_TOKEN = 2
BEYOND_ASCII = 2  # a sign that is not ASCII (an arrow, a Greek letter) may take more than one token
MARGIN = 1.15  # the piece count was up to a tenth too few on the densest texts asked


def tokens_at_most(text: str) -> int:
    """The most tokens this text is taken to be, counted by its pieces: words, runs of digits, and every
    other sign by itself. White space is counted with the piece it comes before."""
    counted = 0
    for piece in _PIECES.findall(text):
        if piece.isspace():
            continue
        if not piece.isascii():
            counted += BEYOND_ASCII
        elif piece.isalpha():
            counted += 1 + (len(piece) - 1) // LETTERS_A_TOKEN
        elif piece.isdigit():
            counted += math.ceil(len(piece) / DIGITS_A_TOKEN)
        else:
            counted += 1
    return math.ceil(counted * MARGIN)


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


# The thinking setting Claude itself runs at. A colleague's question is asked at it (the owner's decision
# D18); a critic's is asked one setting lower, which the owner chose after seeing what each had taken
# (suite.critics.recipe, D22). Neither has a limit of ours on what the model may write: the one limit left
# is its maker's. A limit of ours was tried once, 24,000 tokens: the model thought past it four times and
# never answered.
AS_CLAUDE_WORKS = Effort.XHIGH


class Model(Record):
    """A model the suite may ask. Its full name is written in config/models.toml and nowhere else."""

    key: str
    name: str
    title: str
    knowledge: str
    # The most its maker lets it write in one reply, its thinking included. A question that sets no smaller
    # limit of its own runs up to this one.
    most_written: int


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


NO_CEILING: Literal["no ceiling"] = "no ceiling"


class Yes(Record):
    """One go-ahead of the owner's for questions to other models, with its limits."""

    id: str
    given: str  # when
    record: str  # where it is written down
    covers: str  # what it covers, in plain words
    roles: frozenset[Role]
    models: frozenset[str]
    # How many questions it covers to each model, or in so many words that the owner named no count.
    questions_per_model: int | Literal["no ceiling"]
    # The most its questions may take together, or in so many words that the owner named no ceiling: then
    # nothing is refused for what it may take, and what each question took is reported (D18). It is never
    # left out, so that a forgotten line cannot stand for "no ceiling".
    tokens: int | Literal["no ceiling"]


class Usage(Record):
    input: int = 0
    cache_write: int = 0
    cache_read: int = 0
    output: int = 0
    # True when the run gave no count of its own, having been stopped, and this one is put together from
    # what the carrier printed on the way. Both figures are then lower bounds.
    estimated: bool = False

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
    # Sentences in which the carrier itself tells the model something private, the private part written as
    # the mark that replaces it. An answer that repeats one is not a finding: the owner accepted that the
    # carrier does this (D16). A private string anywhere else in an answer still is.
    tells: tuple[str, ...] = ()


# What an answer's `error` says when what the carrier printed holds no result: the run was stopped, or broke.
NO_RESULT = "the run ended without a result"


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
    # Why the model that was asked declined the question, as the carrier reports it; empty when it did not.
    # A carrier may then have handed the question to another model, which `models_used` shows.
    declined: str = ""
    launch: Launch | None = None


def answer_shape(shape: type[BaseModel]) -> dict[str, Any]:
    """The JSON schema an answer must fit, written out whole: where a shape holds other shapes, each is put
    in its place, so nothing in the schema points elsewhere in it and any program that reads schemas can
    read this one."""
    schema = shape.model_json_schema()
    parts = schema.pop("$defs", {})

    def whole(node: Any) -> Any:
        if isinstance(node, dict):
            if "$ref" in node:
                return whole(parts[node["$ref"].rsplit("/", 1)[-1]])
            return {key: whole(value) for key, value in node.items()}
        return [whole(item) for item in node] if isinstance(node, list) else node

    written_out: dict[str, Any] = whole(schema)
    return written_out


def json_in(text: str) -> Any:
    """The JSON object in a model's reply, whether bare or wrapped in a fence or a sentence; None if none."""
    first, last = text.find("{"), text.rfind("}")
    if first < 0 or last < first:
        return None
    try:
        return json.loads(text[first : last + 1])
    except json.JSONDecodeError:
        return None


def read_as_shape[Shape: BaseModel](shape: type[Shape], answer: Answer) -> Shape | None:
    """An answer read as the shape that was asked for: the fixed-shape part when the carrier gave one, else
    the JSON in its text. None when neither fits."""
    for candidate in (answer.structured, json_in(answer.text)):
        try:
            return shape.model_validate(candidate)
        except ValidationError:
            continue
    return None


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


def read_again(record: RunRecord, reading: Answer) -> RunRecord:
    """A record with its answer read anew from what the carrier printed, for a record made when the reading
    was poorer. What only the first reading could know is kept: how the carrier was started, how long it
    ran, and, where the output holds no result, why the run ended (the output of a run that was stopped
    does not say that it was)."""
    first = record.answer or Answer()
    error = first.error if reading.error == NO_RESULT and first.error else reading.error
    answer = reading.model_copy(update={"launch": first.launch, "seconds": first.seconds, "error": error})
    return record.model_copy(update={"status": Status.FAILED if error else Status.ANSWERED, "answer": answer})


def others_used(record: RunRecord) -> tuple[str, ...]:
    """The models used for a question other than the one that was asked. What such a run gives back is not
    the answer of the model asked."""
    used = record.answer.models_used if record.answer else ()
    return tuple(name for name in used if name != record.model_name)


def not_an_answer(record: RunRecord) -> tuple[str, ...]:
    """Why a run gives no answer of the model that was asked: it declined, the run failed, or other models
    were used. Empty when the run is that model's answer. Whether the answer has the shape asked for is
    another question, and the asker's."""
    answer = record.answer
    if answer is None:
        return ("nothing came back",)
    others = others_used(record)
    if answer.declined:
        # Whatever another model wrote in its place is not an answer of the model that was asked.
        instead = (f"answered in its place, and not counted: {', '.join(others)}",) if others else ()
        return (answer.declined, *instead)
    if record.status is not Status.ANSWERED:
        return (answer.error,)
    if others:
        return (f"other models were used, so it is not this model's answer: {', '.join(others)}",)
    return ()


def tokens_sent_at_most(question: Question, carrier: Carrier) -> int:
    """The most a clean start can read for this question: our text and the answer shape, counted generously,
    and the carrier's own standing text."""
    shape = json.dumps(question.answer_schema) if question.answer_schema else ""
    return tokens_at_most(question.sent) + tokens_at_most(shape) + carrier.tokens


def estimate(question: Question, carrier: Carrier) -> int:
    """The most tokens this question can cost: what is sent, and the most the model may write. It holds
    only of a carrier that ends a run whose reply is cut off at that limit and does not start it again."""
    return tokens_sent_at_most(question, carrier) + question.max_output_tokens


def unsendable(question: Question, model: Model | None, private: Sequence[str]) -> str | None:
    """Why this question can go nowhere, not even into a dry run to be read, or None when it can. Never
    repeats a private string."""
    for name, text in (
        ("system text", question.system),
        ("prompt", question.prompt),
        ("purpose", question.purpose),
    ):
        for number, position in hits(text, private):
            return f"the {name} contains private string number {number} of the list, at character {position}"
    if model is None:
        return f"'{question.model}' is not a model in config/models.toml"
    return None


def uncovered(
    question: Question, yes: Yes | None, earlier: Sequence[RunRecord], carrier: Carrier
) -> str | None:
    """Why no yes of the owner's covers this question as things stand, or None when one does."""
    if yes is None:
        return "no yes of the owner's is named for this question, or the one named is not in config/yes.toml"
    if question.role not in yes.roles:
        return f"the yes '{yes.id}' does not cover a {question.role.value}'s question"
    if question.model not in yes.models:
        return f"the yes '{yes.id}' does not cover the model '{question.model}'"
    under_this_yes = [r for r in earlier if r.yes == yes.id and r.spent > 0]
    asked = sum(1 for r in under_this_yes if r.question.model == question.model)
    if yes.questions_per_model != NO_CEILING and asked >= yes.questions_per_model:
        allowed = f"{yes.questions_per_model} question(s) to '{question.model}'"
        return f"the yes '{yes.id}' covers {allowed}, and {asked} were asked"
    spent, needed = sum(r.spent for r in under_this_yes), estimate(question, carrier)
    if yes.tokens != NO_CEILING and spent + needed > yes.tokens:
        return (
            f"the yes '{yes.id}' covers {yes.tokens} tokens; {spent} are spent and this one may take {needed}"
        )
    return None


def refusal(
    question: Question,
    model: Model | None,
    yes: Yes | None,
    earlier: Sequence[RunRecord],
    private: Sequence[str],
    carrier: Carrier,
) -> str | None:
    """Why the door will not send this question, or None when it may."""
    return unsendable(question, model, private) or uncovered(question, yes, earlier, carrier)


def start_findings(record: RunRecord, carrier: Carrier) -> tuple[str, ...]:
    """Everything in a record that shows the run was not the model asked, answering the question and what
    the carrier adds by itself, and nothing else: more given to it, another model used, the question
    declined in its place. Empty for a clean start. Worked out from the record each time, never stored, so
    every record is judged by the rules as they stand."""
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
    if answer.declined:
        found.append(f"the model asked declined to answer ({answer.declined})")
    others = others_used(record)
    if others:
        found.append(f"other models were used as well: {', '.join(others)}")
    most = tokens_sent_at_most(question, carrier)
    if answer.usage.read > most:
        found.append(f"it read {answer.usage.read} tokens, and a clean start reads at most {most}")
    beyond = " ".join(answer.text.split())
    for sentence in carrier.tells:
        beyond = beyond.replace(" ".join(sentence.split()), "")
    if MARK in beyond:
        found.append(
            "its answer held a private string the carrier does not tell it"
            " (removed before it was written down)"
        )
    return tuple(found)
