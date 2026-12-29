"""Guards: the number trace. Each decimal of a text has a declared source that gives it as written."""

from __future__ import annotations

from typing import Any

import pytest
from pydantic import ValidationError

from suite.domain.checks import ScriptCheck, Standing
from suite.domain.numbers import (
    FromFormula,
    FromOutput,
    Given,
    Source,
    Sources,
    numerals,
    reads_as,
    trace,
)
from tests.support import a_result, a_verdict

TEXT = "The exponent is ln 5/ln 1.5 = 3.9694. The table gives 197.2 at k = 14 (Thm 14.3)."
TABLE = ScriptCheck(
    kind="script", id="table", what="Makes the table.", script="t.py", seconds=5, writes=("t.json",)
)
DOCUMENTS = {"t.json": {"rows": [{"k": 14, "ratio": 197.16967964662336}], "name": "a table"}}
PASSED = {"table": Standing(check="table", last=a_result(check="table"))}

EXPONENT = FromFormula(kind="formula", number="3.9694", formula="ln(5)/ln(1.5)")
BASE = FromFormula(kind="formula", number="1.5", formula="3/2")
RATIO = FromOutput(kind="output", number="197.2", file="t.json", at=("rows", 0, "ratio"))
THEOREM = Given(kind="given", number="14.3", why="the number of a theorem")
ALL = (EXPONENT, BASE, RATIO, THEOREM)


def traced(*numbers: Source, text: str | None = TEXT, **changes: Any) -> tuple[str, ...]:
    """The problems of the made-up text with these declared sources."""
    given: dict[str, Any] = {"documents": DOCUMENTS, "checks": (TABLE,), "standings": PASSED} | changes
    sources = Sources(version=1, text="finding.txt", numbers=numbers)
    return trace("findings/finding.sources.json", sources, text, **given).problems


def test_numerals_are_found_with_their_places() -> None:
    text = "Q(q) = 1.5q, 27 cases; note cd7d3a, q_0, v2.3.43, x = 0.25."
    found = numerals(text)
    assert [one.numeral for one in found] == ["1.5", "27", "0.25"]
    assert [one.start for one in found] == [text.index("1.5"), text.index("27"), text.index("0.25")]


@pytest.mark.parametrize(
    ("text", "found"),
    [
        ("between 3.419 and 3.969, since", ["3.419", "3.969"]),
        ("It ends in 3.27.", ["3.27"]),
        ("5^k and [1/9, 1]", ["5", "1", "9", "1"]),
        ("in 1995; 20,732 cases", ["1995", "20", "732"]),
        ("ids 047f3ec10ac1 and 0bc7c8cb9c23", []),
        ("0.19-0.20", ["0.19", "0.20"]),
    ],
)
def test_which_numerals_a_text_holds(text: str, found: list[str]) -> None:
    assert [one.numeral for one in numerals(text)] == found


@pytest.mark.parametrize(
    ("value", "numeral", "same"),
    [
        (3.9693622959161177, "3.9694", True),
        (3.9693622959161177, "3.969", True),
        (3.9693622959161177, "3.97", True),
        (3.9693622959161177, "3.9693", False),  # cut off, not rounded
        (197.16967964662336, "197.2", True),
        (197.99238260984515, "198.0", True),
        (197.99238260984515, "198", True),
        (197.94, "198.0", False),
        (0.18755555555555553, "0.19", True),
        (0.19866666666666666, "0.19", False),
        (0.19866666666666666, "0.20", True),
        (2.675, "2.68", True),  # exactly between two numerals: either way of rounding
        (2.675, "2.67", True),
        (19683, "19683", True),
        (19683.0, "19683", True),
        (19684, "19683", False),
        (10**400, "1", False),
        (-1.5, "1.5", False),
        (True, "1", False),
        ("1.5", "1.5", False),
        (None, "0", False),
        (float("nan"), "1.5", False),
        (float("inf"), "1.5", False),
    ],
)
def test_when_a_value_is_the_numeral_as_written(value: object, numeral: str, same: bool) -> None:
    assert reads_as(value, numeral) is same


def test_a_text_whose_decimals_all_have_a_right_source_holds() -> None:
    sources = Sources(version=1, text="finding.txt", numbers=ALL)
    whole = trace("findings/finding.sources.json", sources, TEXT, DOCUMENTS, (TABLE,), PASSED)
    assert whole.problems == () and whole.holds
    assert (whole.text, whole.sources) == ("finding.txt", "findings/finding.sources.json")
    assert whole.decimals == 4
    assert whole.declared == {"formula": 2, "given": 1, "output": 1}
    assert whole.rests_on == ("table",)
    assert whole.given == ("14.3: the number of a theorem",)


def test_a_decimal_with_no_declared_source_is_refused() -> None:
    assert traced(EXPONENT, BASE, THEOREM) == ("197.2 has no declared source",)
    assert traced(text="0.5 and 0.5 again, with 7 and 12") == (
        "0.5 has no declared source (2 times in the text)",
    )


def test_a_whole_number_needs_no_source_and_may_have_one() -> None:
    cases = FromFormula(kind="formula", number="27", formula="3^3")
    assert traced(cases, text="All 27 cases at 4 values.") == ()
    wrong = FromFormula(kind="formula", number="27", formula="3^4")
    assert traced(wrong, text="All 27 cases.") == ("27: 3^4 comes to 81.0, which is not 27 as written",)


def test_a_formula_that_does_not_give_the_number_is_refused() -> None:
    wrong = FromFormula(kind="formula", number="3.9694", formula="ln(5)/ln(2)")
    (problem,) = traced(wrong, BASE, RATIO, THEOREM)
    assert problem.startswith("3.9694: ln(5)/ln(2) comes to 2.32") and problem.endswith(
        "not 3.9694 as written"
    )


def test_a_value_in_a_file_that_is_not_the_number_is_refused() -> None:
    documents = {"t.json": {"rows": [{"k": 14, "ratio": 197.9}]}}
    assert traced(*ALL, documents=documents) == (
        "197.2: t.json: rows[0].ratio is 197.9, which is not 197.2 as written",
    )


@pytest.mark.parametrize(
    ("at", "problem"),
    [
        (("rows", 3, "ratio"), "197.2: t.json: there is nothing at rows[3]"),
        (("name",), "197.2: t.json: name is 'a table', which is not 197.2 as written"),
        (
            ("rows",),
            "197.2: t.json: rows is [{'k': 14, 'ratio': 197.16967964662336}], which is not 197.2 as written",
        ),
    ],
)
def test_an_address_that_does_not_lead_to_the_number_is_refused(
    at: tuple[str | int, ...], problem: str
) -> None:
    assert traced(EXPONENT, BASE, THEOREM, RATIO.model_copy(update={"at": at})) == (problem,)


def test_a_file_that_cannot_be_read_is_said() -> None:
    assert traced(*ALL, documents={}) == ("197.2: t.json is not there, or is not a JSON file",)


def test_a_file_no_declared_check_writes_is_not_a_checked_output() -> None:
    assert traced(*ALL, checks=()) == ("197.2: t.json is written by no declared check",)


@pytest.mark.parametrize(
    ("standings", "stands"),
    [
        ({}, "never run"),
        ({"table": Standing(check="table")}, "never run"),
        (
            {"table": Standing(check="table", last=a_result(check="table"), changed=("t.py has changed",))},
            "pass, stale",
        ),
        (
            {
                "table": Standing(
                    check="table", last=a_result(check="table", verdict=a_verdict(outcome="fail"))
                )
            },
            "fail",
        ),
    ],
)
def test_a_number_holds_only_while_the_check_that_wrote_its_file_holds(
    standings: dict[str, Standing], stands: str
) -> None:
    assert traced(*ALL, standings=standings) == (
        f"197.2: it rests on the check 'table', which stands as: {stands}",
    )


def test_a_declared_number_that_is_not_in_the_text_is_refused() -> None:
    gone = FromFormula(kind="formula", number="2.7095", formula="ln(3)/ln(1.5)")
    assert traced(*ALL, gone) == ("2.7095: it is not in the text",)


def test_a_source_says_how_often_the_text_holds_its_number() -> None:
    text = "Q = 1.5q and D(0) = 1.5."
    assert traced(BASE, text=text) == ("1.5: the text holds it 2 times, its source says 1",)
    assert traced(BASE.model_copy(update={"times": 2}), text=text) == ()


def test_words_say_which_of_several_equal_numerals_a_source_speaks_for() -> None:
    text = "It needs 9 gates on 9 inputs, at ratio 0.5 and bias 0.5."
    gates = Given(kind="given", number="9", where="needs 9 gates", why="from a table")
    ratio = FromFormula(kind="formula", number="0.5", where="ratio 0.5", formula="1/2")
    bias = Given(kind="given", number="0.5", why="chosen")
    assert traced(gates, ratio, bias, text=text) == ()
    # Without its words, a source speaks for every place of its numeral no worded source speaks for.
    assert traced(gates, ratio, text=text) == ("0.5 has no declared source",)
    assert traced(gates, bias, text=text) == ("0.5: the text holds it 2 times, its source says 1",)


def test_words_that_are_not_in_the_text_speak_for_nothing() -> None:
    elsewhere = Given(kind="given", number="14.3", where="Theorem 14.3", why="the number of a theorem")
    assert traced(EXPONENT, BASE, RATIO, elsewhere) == (
        "14.3 in 'Theorem 14.3': it is not in the text",
        "14.3 has no declared source",
    )


def test_words_must_stand_where_the_numeral_is_whole() -> None:
    piece = Given(kind="given", number="5", where="5 gates", why="from a table")
    assert traced(piece, text="It needs 15 gates.") == ("5 in '5 gates': it is not in the text",)


def test_two_sources_may_not_speak_for_the_same_place() -> None:
    first = Given(kind="given", number="0.5", where="ratio 0.5", why="chosen")
    second = FromFormula(kind="formula", number="0.5", where="at ratio 0.5", formula="1/2")
    assert traced(first, second, text="Taken at ratio 0.5.") == (
        "0.5 in 'ratio 0.5' and 0.5 in 'at ratio 0.5' speak for the same place in the text",
    )


def test_a_text_that_is_not_there_is_the_one_problem() -> None:
    assert traced(*ALL, text=None) == ("finding.txt is not there, or is not text",)


@pytest.mark.parametrize(
    ("source", "why"),
    [
        ({"kind": "formula", "number": "1.5", "formula": "three/2"}, "cannot be read"),
        ({"kind": "formula", "number": "1.5", "formula": "__import__('os')"}, "cannot be read"),
        ({"kind": "formula", "number": "1.5e3", "formula": "1500"}, "not a numeral"),
        ({"kind": "formula", "number": "-1.5", "formula": "0 - 3/2"}, "not a numeral"),
        ({"kind": "given", "number": "14.3", "why": ""}, "at least 1 character"),
        ({"kind": "given", "number": "14.3"}, "Field required"),
        ({"kind": "given", "number": "5", "where": "15 gates", "why": "x"}, "exactly once"),
        ({"kind": "given", "number": "5", "where": "5 of 5", "why": "x"}, "exactly once"),
        ({"kind": "output", "number": "1.5", "file": "../t.json", "at": ["x"]}, "not a plain path"),
        (
            {"kind": "output", "number": "1.5", "file": "t.json", "at": ["x"], "times": 0},
            "greater than or equal to 1",
        ),
        ({"kind": "guess", "number": "1.5"}, "does not match any of the expected tags"),
    ],
)
def test_a_source_that_is_not_one_is_refused_when_read(source: dict[str, Any], why: str) -> None:
    with pytest.raises(ValidationError, match=why):
        Sources.model_validate({"version": 1, "text": "finding.txt", "numbers": [source]})


def test_a_number_is_declared_once_for_one_place() -> None:
    with pytest.raises(ValidationError, match="declared more than once: 1.5"):
        Sources(version=1, text="finding.txt", numbers=(BASE, BASE.model_copy(update={"formula": "6/4"})))
