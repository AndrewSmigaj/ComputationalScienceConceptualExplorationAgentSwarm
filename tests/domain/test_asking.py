"""Guards: the door's rules. When a question is refused, how it is estimated, what makes a start not clean."""

from __future__ import annotations

import json
import math

import pytest

from suite.domain.asking import (
    MARGIN,
    NO_RESULT,
    Answer,
    Launch,
    Question,
    Role,
    RunRecord,
    Status,
    Usage,
    Yes,
    answer_shape,
    estimate,
    not_an_answer,
    read_again,
    refusal,
    start_findings,
    tokens_at_most,
    tokens_sent_at_most,
    uncovered,
    unsendable,
)
from suite.domain.private import MARK, hits
from suite.domain.shapes import Record
from tests.support import (
    CARRIER,
    MODEL,
    OTHER_MODEL,
    PRIVATE,
    a_question,
    a_record,
    a_start,
    a_yes,
    an_answer,
)

SHAPE = {"type": "object", "properties": {"verdict": {"type": "string"}}, "required": ["verdict"]}


def test_a_covered_question_is_not_refused() -> None:
    assert refusal(a_question(), MODEL, a_yes(), [], PRIVATE, CARRIER) is None


@pytest.mark.parametrize(
    ("field", "text", "said"),
    [
        ("prompt", "As Jordan Example noted, step 2 fails.", "the prompt contains private string number 1"),
        ("prompt", "Write to JEXAMPLE@example.org.", "the prompt contains private string number 2"),
        ("system", "You read /home/jexample/notes.", "the system text contains private string number 3"),
        ("purpose", "jordan example asked for it.", "the purpose contains private string number 1"),
    ],
)
def test_a_question_holding_a_private_string_is_refused_without_repeating_it(
    field: str, text: str, said: str
) -> None:
    reason = refusal(a_question(**{field: text}), MODEL, a_yes(), [], PRIVATE, CARRIER)
    assert reason is not None and reason.startswith(said)
    assert hits(reason, PRIVATE) == []


def test_a_question_no_yes_covers_is_refused() -> None:
    reason = refusal(a_question(), MODEL, None, [], PRIVATE, CARRIER)
    assert reason is not None and reason.startswith("no yes of the owner's is named")


@pytest.mark.parametrize(
    ("question", "yes", "said"),
    [
        (a_question(role=Role.COLLEAGUE), a_yes(), "does not cover a colleague's question"),
        (a_question(model="large"), a_yes(), "does not cover the model 'large'"),
        (
            a_question(max_output_tokens=20_000),
            a_yes(),
            "covers 10000 tokens; 0 are spent and this one may take",
        ),
    ],
)
def test_a_question_outside_what_the_yes_covers_is_refused(question: Question, yes: Yes, said: str) -> None:
    reason = refusal(question, MODEL, yes, [], PRIVATE, CARRIER)
    assert reason is not None and said in reason


def test_a_model_that_is_not_listed_is_refused() -> None:
    reason = refusal(a_question(model="unheard-of"), None, a_yes(), [], PRIVATE, CARRIER)
    assert reason == "'unheard-of' is not a model in config/models.toml"


def test_the_questions_a_yes_allows_run_out() -> None:
    asked = [a_record(id="one"), a_record(id="two")]
    assert refusal(a_question(), MODEL, a_yes(), asked[:1], PRIVATE, CARRIER) is None
    reason = refusal(a_question(), MODEL, a_yes(), asked, PRIVATE, CARRIER)
    assert reason == "the yes 'made-up-yes' covers 2 question(s) to 'small', and 2 were asked"


def test_a_yes_that_names_no_token_ceiling_covers_whatever_was_spent_and_still_counts_questions() -> None:
    yes = a_yes(tokens="no ceiling")
    spent = a_record(id="one", answer=an_answer(usage=Usage(input=600_000, output=400_000)))
    much = a_question(max_output_tokens=128_000)
    assert refusal(much, MODEL, yes, [spent], PRIVATE, CARRIER) is None
    reason = refusal(much, MODEL, yes, [spent, a_record(id="two")], PRIVATE, CARRIER)
    assert reason == "the yes 'made-up-yes' covers 2 question(s) to 'small', and 2 were asked"


def test_a_record_read_again_keeps_what_only_the_first_reading_knew() -> None:
    launch = Launch(argv=("claude",), env={}, cwd="/room", stdin="Is step 2 justified?")
    why = "no answer after 900 seconds; stopped"
    stopped = a_record(
        status=Status.FAILED, answer=Answer(raw="printed", launch=launch, seconds=900.0, error=why)
    )
    assert stopped.spent == 0
    reading = Answer(
        raw="printed", start=a_start(), usage=Usage(input=5, output=7, estimated=True), error=NO_RESULT
    )
    again = read_again(stopped, reading)
    # The raw output of a run that was stopped holds no result and no reason: why it was stopped, how it
    # was started and how long it ran are what the first reading wrote down.
    assert again.answer == reading.model_copy(update={"launch": launch, "seconds": 900.0, "error": why})
    assert (again.status, again.spent) == (Status.FAILED, 12)
    # A reading with a result says by itself how the run ended.
    answered = read_again(stopped, an_answer())
    assert answered.status is Status.ANSWERED and answered.answer is not None and answered.answer.error == ""
    assert answered.answer.launch == launch


def test_what_does_not_count_against_a_yes() -> None:
    under_another_yes = a_record(id="one", yes="another-yes")
    never_reached_a_model = a_record(id="two", answer=an_answer(usage=Usage(), error="it ended with code 1"))
    to_another_model = a_record(id="three", question=a_question(model="large"))
    earlier = [under_another_yes, never_reached_a_model, to_another_model]
    yes = a_yes(questions_per_model=1, models=frozenset({"small", "large"}))
    assert refusal(a_question(), MODEL, yes, earlier, PRIVATE, CARRIER) is None


def test_a_yes_for_which_the_owner_named_no_count_refuses_no_question_for_how_many_were_asked() -> None:
    earlier = [a_record(id=f"run-{n}") for n in range(40)]
    counted = a_yes(questions_per_model=40, tokens="no ceiling")
    assert "covers 40 question(s) to 'small', and 40 were asked" in (
        refusal(a_question(), MODEL, counted, earlier, PRIVATE, CARRIER) or ""
    )
    open_ended = a_yes(questions_per_model="no ceiling", tokens="no ceiling")
    assert refusal(a_question(), MODEL, open_ended, earlier, PRIVATE, CARRIER) is None
    # What it does not cover is still refused: here, another model.
    assert "does not cover the model" in (
        refusal(a_question(model="large"), OTHER_MODEL, open_ended, earlier, PRIVATE, CARRIER) or ""
    )


def test_the_tokens_a_yes_allows_run_out() -> None:
    spent = a_record(answer=an_answer(usage=Usage(input=5_000, cache_read=2_000, output=1_600)))
    needed = estimate(a_question(), CARRIER)
    assert refusal(a_question(), MODEL, a_yes(tokens=8_600 + needed), [spent], PRIVATE, CARRIER) is None
    reason = refusal(a_question(), MODEL, a_yes(tokens=8_600 + needed - 1), [spent], PRIVATE, CARRIER)
    assert reason is not None and f"8600 are spent and this one may take {needed}" in reason


@pytest.mark.parametrize(
    ("text", "pieces"),
    [
        ("", 0),
        ("a cat sat", 3),  # a word is one token; the white space between words is none
        ("extraordinary", 4),  # and one more for every four letters past its first four
        ("3.9694", 4),  # digits two a token, and the point by itself
        ("q_(j+1) = Q(q_j)", 14),  # a formula: every sign by itself, which is why it takes the most
        ("x \u2264 y", 4),  # a sign beyond ASCII is counted as two
    ],
)
def test_our_text_is_counted_by_what_it_is_made_of_and_then_generously(text: str, pieces: int) -> None:
    assert tokens_at_most(text) == math.ceil(pieces * MARGIN)


def test_a_formula_is_counted_as_more_tokens_than_as_many_characters_of_plain_words() -> None:
    """The fault this count mends: a bound by length took a long question with formulas for a start that
    had read more than its question."""
    formula = "q_(j+1) = Q(q_j), E_k(p) = p * D(q_0) * D(q_1) * ... * D(q_(k-1))"
    words = "the expected number of leaves that are left after a random restrict"
    assert len(words) >= len(formula) and tokens_at_most(formula) > 2 * tokens_at_most(words)


def test_the_estimate_is_our_text_the_carriers_and_the_most_the_model_may_write() -> None:
    question = a_question(max_output_tokens=4_000)
    ours = tokens_sent_at_most(question, CARRIER) - CARRIER.tokens
    assert ours == tokens_at_most(question.sent) > 0
    assert estimate(question, CARRIER) == ours + CARRIER.tokens + 4_000
    # An answer shape is counted as its text would be.
    with_shape = a_question(max_output_tokens=4_000, answer_schema=SHAPE)
    assert (
        tokens_sent_at_most(with_shape, CARRIER) == ours + tokens_at_most(json.dumps(SHAPE)) + CARRIER.tokens
    )


def test_a_clean_start_has_no_findings() -> None:
    assert start_findings(a_record(), CARRIER) == ()
    what_the_carrier_adds = a_start(
        tools=("GiveAnswer",), agents=("built-in-agent",), plugins=("built-in-plugin",)
    )
    with_shape = a_record(
        question=a_question(answer_schema=SHAPE), answer=an_answer(start=what_the_carrier_adds)
    )
    assert start_findings(with_shape, CARRIER) == ()


def test_a_record_with_no_answer_has_no_findings() -> None:
    assert start_findings(a_record(answer=None), CARRIER) == ()


NOT_CLEAN = "a clean start does not have"


@pytest.mark.parametrize(
    ("answer", "said"),
    [
        (an_answer(start=None), "the run did not report what it started with"),
        (an_answer(start=a_start(tools=("Bash", "Read"))), f"tools {NOT_CLEAN}: Bash, Read"),
        (an_answer(start=a_start(tools=("GiveAnswer",))), f"tools {NOT_CLEAN}: GiveAnswer"),
        (an_answer(start=a_start(mcp_servers=("drive",))), f"tool servers {NOT_CLEAN}: drive"),
        (an_answer(start=a_start(skills=("explore",))), f"skills {NOT_CLEAN}: explore"),
        (an_answer(start=a_start(commands=("compact",))), f"commands {NOT_CLEAN}: compact"),
        (an_answer(start=a_start(agents=("built-in-agent", "helper"))), f"agents {NOT_CLEAN}: helper"),
        (an_answer(start=a_start(plugins=("docs",))), f"plug-ins {NOT_CLEAN}: docs"),
        (
            an_answer(start=a_start(model="maker-large-1")),
            "as the model 'maker-large-1', not 'maker-small-1'",
        ),
        (
            an_answer(models_used=("maker-small-1", "maker-tiny-1")),
            "other models were used as well: maker-tiny-1",
        ),
        (
            an_answer(usage=Usage(input=10, cache_read=2_300)),
            "it read 2310 tokens, and a clean start reads at most 1",
        ),
        (an_answer(text=f"You are {MARK}."), "its answer held a private string"),
    ],
)
def test_each_sign_of_a_start_that_was_not_clean_is_found(answer: Answer, said: str) -> None:
    found = start_findings(a_record(answer=answer), CARRIER)
    assert len(found) == 1 and said in found[0]


def test_what_the_carrier_itself_tells_a_model_is_not_a_finding_when_the_model_repeats_it() -> None:
    told = f"I was shown: The account is held by\n{MARK}. Nothing else."
    assert start_findings(a_record(answer=an_answer(text=told)), CARRIER) == ()
    more = an_answer(text=f"{told} Also, you live in {MARK}.")
    assert len(start_findings(a_record(answer=more), CARRIER)) == 1
    silent = CARRIER.model_copy(update={"tells": ()})
    assert len(start_findings(a_record(answer=an_answer(text=told)), silent)) == 1


def test_what_can_go_nowhere_and_what_no_yes_covers_are_told_apart() -> None:
    private = a_question(prompt="Ask Jordan Example.")
    assert unsendable(a_question(), MODEL, PRIVATE) is None
    assert "private string number 1" in (unsendable(private, MODEL, PRIVATE) or "")
    assert (
        unsendable(a_question(model="huge"), None, PRIVATE) == "'huge' is not a model in config/models.toml"
    )
    # A question no yes covers can still be written out to be read: that is what a yes is asked for with.
    assert uncovered(a_question(), a_yes(), [], CARRIER) is None
    assert "no yes of the owner's is named" in (uncovered(a_question(), None, [], CARRIER) or "")
    assert refusal(private, MODEL, None, [], PRIVATE, CARRIER) == unsendable(private, MODEL, PRIVATE)


class Part(Record):
    what: str


class Whole(Record):
    reading: str
    parts: tuple[Part, ...]


def test_an_answer_shape_is_written_out_whole_with_nothing_pointing_elsewhere_in_it() -> None:
    shape = answer_shape(Whole)
    assert "$defs" not in shape and "$ref" not in json.dumps(shape)
    part = shape["properties"]["parts"]["items"]
    assert (part["type"], list(part["properties"]), part["additionalProperties"]) == (
        "object",
        ["what"],
        False,
    )
    assert shape["required"] == ["reading", "parts"]
    # A shape that holds no other shape is its schema as it stands.
    assert answer_shape(Part) == Part.model_json_schema()


@pytest.mark.parametrize(
    ("record", "said"),
    [
        (a_record(), ()),
        (a_record(answer=None), ("nothing came back",)),
        (
            a_record(status=Status.FAILED, answer=an_answer(error="no answer after 900 seconds; stopped")),
            ("no answer after 900 seconds; stopped",),
        ),
        (
            a_record(answer=an_answer(declined="a safeguard: flagged", models_used=(MODEL.name, "other-1"))),
            ("a safeguard: flagged", "answered in its place, and not counted: other-1"),
        ),
        (
            a_record(status=Status.FAILED, answer=an_answer(declined="a safeguard: flagged", error="x")),
            ("a safeguard: flagged",),
        ),
        (
            a_record(answer=an_answer(models_used=(MODEL.name, "other-1"))),
            ("other models were used, so it is not this model's answer: other-1",),
        ),
    ],
)
def test_a_run_that_is_not_the_asked_models_answer_says_why(record: RunRecord, said: tuple[str, ...]) -> None:
    assert not_an_answer(record) == said
