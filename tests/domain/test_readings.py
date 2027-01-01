"""Guards: Claude's plain-words lines. A line is current only while what it reads stands as it was worded."""

from __future__ import annotations

from suite.domain.checks import declaration
from suite.domain.claimsets import problems as problems_of
from suite.domain.readings import (
    Fits,
    OfCheck,
    OfOpening,
    OfStatement,
    Plain,
    Readings,
    of_check,
    of_opening,
    of_statement,
    problems,
    rows,
)
from tests.support import A_PROOF, A_SCRIPT, a_claim, a_claim_set

CLAIM = a_claim()
LINES = Readings(
    version=1,
    opening=OfOpening(text="answer", of="mark-1", plain="The question is answered.", found="About 3 gears."),
    statements=(
        OfStatement(id="C1", of=CLAIM.wording, name="The gear bound", says="No more gears than parts."),
    ),
    checks=(OfCheck(id="count", of=declaration(A_SCRIPT), name="Every small widget, counted"),),
)


def test_a_line_is_current_while_what_it_reads_stands_as_it_was_written_for() -> None:
    assert of_statement(LINES, CLAIM) == Plain(says="No more gears than parts.", name="The gear bound")
    assert of_check(LINES, A_SCRIPT) == Plain(name="Every small widget, counted")
    assert of_opening(LINES, "answer", "mark-1") == Plain(
        says="The question is answered.", more="About 3 gears."
    )


def test_a_line_written_for_an_earlier_wording_is_marked() -> None:
    reworded = a_claim(statement="Every widget of size n has at most n + 1 gears.")
    line = of_statement(LINES, reworded)
    assert line is not None and line.earlier and line.says == "No more gears than parts."
    # Spacing and line breaks are not wording: the line still fits.
    respaced = a_claim(statement="Every widget  of size n\nhas at most n gears.")
    assert of_statement(LINES, respaced) == of_statement(LINES, CLAIM)
    slower = A_SCRIPT.model_copy(update={"seconds": 40})
    described = A_SCRIPT.model_copy(update={"what": "The same check, described anew."})
    assert of_check(LINES, slower) == Plain(name="Every small widget, counted", earlier=True)
    assert of_check(LINES, described) == of_check(LINES, A_SCRIPT)
    # The opening's line was written for one exact text: another text, or the same one changed, is not it.
    for text, mark in (("answer", "mark-2"), ("another", "mark-1"), ("", "")):
        line = of_opening(LINES, text, mark)
        assert line is not None and line.earlier


def test_where_no_line_is_written_there_is_none() -> None:
    assert of_statement(LINES, a_claim(id="C9")) is None
    assert of_check(LINES, A_PROOF) is None
    assert of_statement(None, CLAIM) is None and of_check(None, A_SCRIPT) is None
    assert of_opening(None, "answer", "mark-1") is None
    assert of_opening(LINES.model_copy(update={"opening": None}), "answer", "mark-1") is None


def test_the_rows_say_of_everything_whether_its_line_fits_and_what_a_fitting_line_carries() -> None:
    reworded = a_claim(id="C2", statement="Another statement.")
    lines = LINES.model_copy(
        update={
            "statements": (*LINES.statements, OfStatement(id="C2", of="an earlier one", name="x", says="y"))
        }
    )
    found = rows(lines, (CLAIM, reworded), (A_SCRIPT, A_PROOF), "answer", "mark-1")
    assert [(row.kind, row.id, row.fits) for row in found] == [
        ("opening", "answer", Fits.YES),
        ("statement", "C1", Fits.YES),
        ("statement", "C2", Fits.EARLIER),
        ("check", "count", Fits.YES),
        ("check", "gears", Fits.NONE),
    ]
    assert [row.now for row in found] == [
        "mark-1",
        CLAIM.wording,
        reworded.wording,
        declaration(A_SCRIPT),
        declaration(A_PROOF),
    ]
    # Without a text on its way out there is nothing for the opening's line to be about.
    assert [row.kind for row in rows(None, (CLAIM,), (), "", "")] == ["statement"]


def test_two_lines_about_one_thing_or_a_line_about_nothing_is_a_problem_of_the_records() -> None:
    assert problems(LINES, (CLAIM,), (A_SCRIPT,)) == []
    twice = LINES.model_copy(update={"statements": LINES.statements * 2})
    assert problems(twice, (CLAIM,), (A_SCRIPT,)) == ["readings: the statement 'C1' has more than one line"]
    assert problems(LINES, (), ()) == [
        "readings: a line is about the statement 'C1', which is not there",
        "readings: a line is about the check 'count', which is not there",
    ]
    # A claim set says so with its other problems; a line for an earlier wording is none.
    assert problems_of(a_claim_set(readings=LINES)) == ()
    assert problems_of(a_claim_set(readings=twice)) == (
        "readings: the statement 'C1' has more than one line",
    )
    earlier = LINES.model_copy(update={"statements": (OfStatement(id="C1", of="old", name="n", says="s"),)})
    assert problems_of(a_claim_set(readings=earlier)) == ()
