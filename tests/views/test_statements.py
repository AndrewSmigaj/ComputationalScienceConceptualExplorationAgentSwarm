"""Guards: the Statements page and one statement's page. A line for an earlier wording is marked."""

from __future__ import annotations

import pytest

from suite.domain.claims import Covers, Evidence, Kind
from suite.domain.desk import Named
from suite.views import notes
from suite.views import statements as view
from suite.views.opening import BAD, DIM, EARLIER_WORDING, OK, PLAIN, WAITS, Mark, Ref
from suite.views.statements import Option
from suite.views.text import Brief
from tests.opening import some_work
from tests.project import BOUNDED, COUNTED
from tests.support import ADesk
from tests.texts import PASSES


def test_every_statement_is_listed_with_its_line_what_holds_it_and_who_looked() -> None:
    page = view.statements(some_work())
    assert page.heading == "3 statements" and not page.filtered
    assert page.bar.says == "1 checked, 1 by hand, 1 cited"
    assert [ref.number for ref in page.in_text] == ["C1", "C2"] and all(ref.ringed for ref in page.in_text)
    assert page.checks == (
        "the checks of 1 statement are up to date; 2 statements have no check to run; "
        "1 statement has a point open."
    )
    first, second, third = page.rows
    assert (first.ref.number, first.ref.name, first.trust.word) == ("C1", "Three gears at size 3", "checked")
    assert first.line is not None and (first.line.says, first.line.earlier) == ("Counted by a script.", False)
    assert first.holds == (("By machine:", "a script for the whole statement."),)
    assert first.looked == Mark(PLAIN, "looked at; no point open") and first.known == "not looked up yet"
    assert first.ideas == (Ref("I-1", "Count the gears", "/openings/widgets/ideas/I-1"),)
    assert second.looked == Mark(BAD, "a point is open") and second.trust.word == "by hand"
    # No line is written for the third: it goes by its record's title and says nothing in Claude's words.
    assert (third.ref.name, third.line, third.ideas) == ("The bound in the handbook", None, ())
    # Where the checks stand is said once above the list; a row says it only when something is not well.
    assert [row.fresh for row in page.rows] == [None, None, None]


def test_a_line_written_for_an_earlier_wording_is_marked_and_is_never_shown_as_current() -> None:
    reworded = BOUNDED.model_copy(update={"statement": "Every widget of size n has at most n + 1 gears."})
    work = some_work(claims=(COUNTED, reworded))
    row = view.statements(work).rows[1]
    assert row.line is not None and row.line.earlier and row.line.says == "Argued by hand."
    page = view.statement(work, "C2")
    assert page is not None and page.line is not None and page.line.earlier
    assert page.earlier_wording == EARLIER_WORDING == "written for an earlier wording"
    assert page.statement == "Every widget of size n has at most n + 1 gears."
    # The statement that was not reworded keeps its line as it is.
    unchanged = view.statement(work, "C1")
    assert unchanged is not None and unchanged.line is not None and not unchanged.line.earlier


def test_a_check_that_is_not_up_to_date_shows_on_its_statements_row() -> None:
    stale = {"count": PASSES["count"].model_copy(update={"changed": ("count.py",)})}
    page = view.statements(some_work(standings=stale))
    assert page.rows[0].fresh == Mark(WAITS, "a check is out of date")
    assert page.checks == (
        "2 statements have no check to run; 1 statement has a check out of date; "
        "1 statement has a point open."
    )
    never = view.statements(some_work(standings={}))
    assert never.rows[0].fresh == Mark(WAITS, "a check was never run")


@pytest.mark.parametrize(
    ("trusted", "idea", "search", "shown", "heading"),
    [
        ("", "", "", ["C1", "C2", "C3"], "3 statements"),
        ("by hand", "", "", ["C2"], "1 of 3 statements"),
        ("", "I-1", "", ["C1"], "1 of 3 statements"),
        ("", "", "GEARS  widget", ["C1", "C2", "C3"], "3 of 3 statements"),
        ("", "", "handbook", ["C3"], "1 of 3 statements"),
        ("", "", "never more", ["C2"], "1 of 3 statements"),  # in Claude's name for it
        ("checked", "I-2", "", [], "0 of 3 statements"),
        # What names nothing lets everything through, and is not kept.
        ("no such word", "I-9", "   ", ["C1", "C2", "C3"], "3 statements"),
    ],
)
def test_the_list_is_narrowed_by_trust_by_idea_and_by_words(
    trusted: str, idea: str, search: str, shown: list[str], heading: str
) -> None:
    page = view.statements(some_work(), trusted, idea, search)
    assert [row.ref.number for row in page.rows] == shown
    assert page.heading == heading and page.filtered == (heading != "3 statements")
    # The bar and the text's statements are of the whole opening, whatever is shown.
    assert page.bar.total == 3 and len(page.in_text) == 2


def test_the_filters_offer_the_words_and_the_ideas_that_occur() -> None:
    page = view.statements(some_work(), "cited", "I-2")
    assert page.trusted == (
        Option("", "any"),
        Option("checked", "checked"),
        Option("by hand", "by hand"),
        Option("cited", "cited", on=True),
    )
    assert page.ideas == (
        Option("", "any"),
        Option("I-1", "I-1 Count the gears"),
        Option("I-2", "I-2 Bound the gears", on=True),
    )
    assert view.statements(some_work(ideas=None)).ideas == (Option("", "any", on=True),)
    assert page.here == "/openings/widgets/statements"


def test_one_statement_shows_its_proof_what_holds_it_its_checks_and_who_looked() -> None:
    page = view.statement(some_work(), "C2")
    assert page is not None
    assert (page.ref.number, page.ref.name, page.title) == (
        "C2",
        "Never more gears than parts",
        "The gear bound",
    )
    assert page.statement == BOUNDED.statement and page.label == "By hand; one case counted"
    assert [(step.n, step.text) for step in page.proof] == [
        (1, "A widget of size 1 has one gear."),
        (2, "Adding a part adds a gear."),
    ]
    assert page.fresh == Mark(DIM, "no check to run") and page.checks == ()
    assert page.looks_aside == "2 looks, 1 point open"
    critic, colleague = page.looks
    assert (critic.who, critic.when, critic.earlier) == ("Large 1, as a critic", "2 Jan, 12:00", False)
    assert critic.sub == "the whole statement · raised 1 point"
    assert critic.points[0].point == Brief(
        "step 2: A part can be added without a gear.", "Then the count is off by one."
    )
    assert critic.points[0].mark == Mark(OK, "answered")
    assert critic.points[0].answer == Brief(
        "It cannot: a part is defined with its gear.", "The definition is in step 1."
    )
    # The colleague looked at an earlier wording: the look stays, and says so.
    assert (colleague.who, colleague.earlier) == ("Small 1, as a colleague", True)
    assert colleague.points[0].mark == Mark(BAD, "open") and colleague.points[0].answer is None
    # What is typed by hand and what is worked out do not agree: the page says where.
    assert page.differs == ("idea I-2 is typed 'checked'; the evidence recorded for C2 comes to 'by hand'",)


def test_a_statement_with_a_check_names_it_and_leads_to_it() -> None:
    page = view.statement(some_work(), "C1")
    assert page is not None and page.proof == ()
    (check,) = page.checks
    assert (check.name, check.mark, check.when) == ("The gears, counted", Mark(OK, "pass"), "2 Jan, 12:00")
    assert check.href == "/openings/widgets/evidence#check-count"
    (held,) = page.evidence
    assert (held.kind, held.covers, held.check, held.check_href) == (
        "a script",
        "covers the whole statement",
        "The gears, counted",
        "/openings/widgets/evidence#check-count",
    )
    assert page.looks_aside == "1 look, 0 points open"
    assert page.looks[0].sub == "the whole statement · found nothing"


def test_a_cited_statement_leads_to_its_source_and_what_the_hub_says_does_not_count() -> None:
    page = view.statement(some_work(), "C3")
    assert page is not None and page.line is None and page.no_line
    (held,) = page.evidence
    assert held.kind == "a source" and held.source_href == "/openings/widgets/evidence#source-author-1990"
    assert held.source == "B. Author, 'Gears of Widgets' (1990), Journal of Mechanisms 3 (passage 1)"
    assert page.outside == () and page.looks == ()
    hub = Evidence(kind=Kind.HUB, covers=Covers.WHOLE, source="note n-1, by another account")
    with_hub = COUNTED.model_copy(update={"evidence": (*COUNTED.evidence, hub)})
    page = view.statement(some_work(claims=(with_hub,)), "C1")
    assert page is not None and page.outside == ("note n-1, by another account",)
    assert [one.kind for one in page.evidence] == ["a script"]


def test_a_number_that_names_no_statement_has_no_page() -> None:
    assert view.statement(some_work(), "C9") is None
    assert view.statement(some_work(claims=()), "C1") is None


def test_a_note_can_be_left_on_each_step_and_shows_where_it_was_left() -> None:
    assert view.of_statement("widgets", "Gears", "C2", "Never more") == Named(
        id="statement:widgets/C2", words="C2 “Never more” of “Gears”"
    )
    step = view.of_step("widgets", "C2", "Never more", 2)
    assert step == Named(id="step:widgets/C2/2", words="C2 “Never more”, step 2")
    page = view.statement(some_work(), "C2")
    assert page is not None
    places = [one.place for one in page.proof]
    assert [place.id for place in places if place] == ["step:widgets/C2/1", "step:widgets/C2/2"]
    assert all(place is not None and place.label == "✎ Note" and not place.kept for place in places)
    # A note kept on step 2 shows on step 2 and nowhere else.
    desk = ADesk()
    desk.keep(notes.press(view.of_step("widgets", "C2", "Never more gears than parts", 2), "Why?"))
    noted = view.statement(some_work(sheet=desk.shown), "C2")
    assert noted is not None
    first, second = (one.place for one in noted.proof)
    assert first is not None and second is not None
    assert not first.kept and [one.words for one in second.kept] == ["Why?"]
    # Pages started without a desk offer no note.
    bare = view.statement(some_work(sheet=None), "C2")
    assert bare is not None and [one.place for one in bare.proof] == [None, None]
