"""Guards: Claude's plain-words lines. A line is current only while what it reads stands as it was worded."""

from __future__ import annotations

from suite.domain.checks import declaration
from suite.domain.claims import wording
from suite.domain.claimsets import problems as problems_of
from suite.domain.readings import (
    Fits,
    OfCheck,
    OfIdea,
    OfOpening,
    OfStatement,
    Plain,
    Readings,
    idea_name,
    of_check,
    of_idea,
    of_opening,
    of_statement,
    problems,
    rows,
)
from tests.support import A_PROOF, A_SCRIPT, a_claim, a_claim_set, an_idea, some_ideas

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


IDEA = an_idea(id="I-1", title="Count the gears of every small widget", statement="A widget has three gears.")
IDEA_LINES = Readings(
    version=1,
    ideas=(
        OfIdea(
            id="I-1",
            of=wording(IDEA.statement),
            name="Count the gears",
            says="Count them, widget by widget.",
            gain="A table every later idea reads from.",
        ),
    ),
)


def test_an_ideas_line_carries_its_short_name_and_what_is_gained_if_it_holds() -> None:
    assert of_idea(IDEA_LINES, IDEA) == Plain(
        says="Count them, widget by widget.",
        name="Count the gears",
        more="A table every later idea reads from.",
    )
    assert idea_name(IDEA_LINES, IDEA) == "Count the gears"
    # Spacing is no new wording. Stated anew, the line is marked and still names the idea.
    spaced = IDEA.model_copy(update={"statement": "A  widget has three\ngears."})
    assert of_idea(IDEA_LINES, spaced) == of_idea(IDEA_LINES, IDEA)
    anew = IDEA.model_copy(update={"statement": "A widget has four gears."})
    line = of_idea(IDEA_LINES, anew)
    assert line is not None and line.earlier and idea_name(IDEA_LINES, anew) == "Count the gears"
    # Its title, its result and where it stands are not what the line reads.
    moved = IDEA.model_copy(update={"title": "Another title", "result": "It gave a table."})
    assert of_idea(IDEA_LINES, moved) == of_idea(IDEA_LINES, IDEA)


def test_an_idea_without_a_line_goes_by_its_records_title() -> None:
    other = an_idea(id="I-2", title="Weigh the gears")
    assert of_idea(IDEA_LINES, other) is None and idea_name(IDEA_LINES, other) == "Weigh the gears"
    assert of_idea(None, IDEA) is None and idea_name(None, IDEA) == "Count the gears of every small widget"


def test_the_rows_and_the_problems_count_the_ideas_with_the_rest() -> None:
    other = an_idea(id="I-2", statement="Gears can be weighed.")
    anew = IDEA.model_copy(update={"statement": "A widget has four gears."})
    found = rows(IDEA_LINES, (), (), "", "", (IDEA, other))
    assert [(row.kind, row.id, row.fits, row.now) for row in found] == [
        ("idea", "I-1", Fits.YES, wording(IDEA.statement)),
        ("idea", "I-2", Fits.NONE, wording(other.statement)),
    ]
    assert [row.fits for row in rows(IDEA_LINES, (), (), "", "", (anew,))] == [Fits.EARLIER]
    assert problems(IDEA_LINES, (), (), (IDEA,)) == []
    assert problems(IDEA_LINES, (), (), ()) == [
        "readings: a line is about the idea 'I-1', which is not there"
    ]
    twice = IDEA_LINES.model_copy(update={"ideas": IDEA_LINES.ideas * 2})
    assert problems(twice, (), (), (IDEA,)) == ["readings: the idea 'I-1' has more than one line"]
    # A claim set says so with its other problems, and a line for an idea it does not hold is one of them.
    assert problems_of(a_claim_set(readings=IDEA_LINES, ideas=some_ideas(IDEA))) == ()
    assert problems_of(a_claim_set(readings=IDEA_LINES, ideas=some_ideas(other))) == (
        "readings: a line is about the idea 'I-1', which is not there",
    )
