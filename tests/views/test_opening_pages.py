"""Guards: an opening's pages over its folder, and their presses. A press not offered changes nothing."""

from __future__ import annotations

from pathlib import Path

import pytest

from suite.domain.desk import Kind
from suite.views import site
from suite.views.pages import NO_SUCH_REQUEST, NoSuchPage, PressRefused
from tests.opening import SomeRuns, on_disk, the_pages
from tests.project import SET, Project, a_project
from tests.support import MemoryDesk
from tests.texts import PASSES


@pytest.fixture
def project(tmp_path: Path) -> Project:
    made = a_project(tmp_path)
    on_disk(made)
    return made


def test_each_of_the_five_pages_is_read_from_the_openings_folder_inside_its_frame(project: Project) -> None:
    pages = the_pages(project)
    frame, summary = pages.summary("widgets")
    assert frame.title == "Summary · Gears" and frame.opening is not None
    assert [tab.label for tab in frame.opening.tabs if tab.on] == ["Summary"]
    assert summary.line is not None and summary.line.says == "The question is answered."
    assert [stage.small for stage in summary.stages[:2]] == ["picked with you", "the whole thread"]
    frame, listed = pages.statements("widgets")
    assert [row.ref.number for row in listed.rows] == ["C1", "C2", "C3"]
    assert [crumb.label for crumb in frame.crumbs] == ["Gears", "Statements"]
    _, evidence = pages.evidence("widgets")
    assert evidence.checks[0].name == "The gears, counted" and evidence.sources[0].id == "author-1990"
    _, feedback = pages.feedback("widgets")
    assert [row.who for row in feedback.raised] == ["Small 1, as a colleague", "Large 1, as a critic"]
    assert feedback.rounds[0].rows[0].who == "Large 1"


def test_the_list_is_narrowed_by_what_the_address_carries(project: Project) -> None:
    _, page = the_pages(project).statements("widgets", trusted="by hand", search="gears")
    assert [row.ref.number for row in page.rows] == ["C2"] and page.search == "gears"


def test_one_statement_has_a_page_of_its_own_under_the_statements_tab(project: Project) -> None:
    frame, page = the_pages(project).statement("widgets", "C2")
    assert page.ref.name == "Never more gears than parts"
    assert frame.title == "C2 Never more gears than parts · Gears"
    assert [(crumb.label, crumb.href, crumb.on) for crumb in frame.crumbs] == [
        ("Gears", "/openings/widgets/summary", False),
        ("Statements", "/openings/widgets/statements", False),
        ("C2 Never more gears than parts", "", True),
    ]
    assert frame.opening is not None and [tab.label for tab in frame.opening.tabs if tab.on] == ["Statements"]
    # A note on the page is a note on the statement.
    assert frame.note is not None
    assert (frame.note.id, frame.note.label) == ("statement:widgets/C2", "✎ Note on this statement")


@pytest.mark.parametrize(("name", "claim"), [("widgets", "C9"), ("nobody", "C1"), ("widgets", "")])
def test_a_statement_or_an_opening_that_is_not_there_has_no_page(
    project: Project, name: str, claim: str
) -> None:
    with pytest.raises(NoSuchPage):
        the_pages(project).statement(name, claim)
    for page in ("summary", "statements", "evidence", "feedback"):
        with pytest.raises(NoSuchPage):
            getattr(the_pages(project), page)("nobody")


def test_the_feedback_pages_note_is_left_in_its_own_card_and_the_bar_leads_there(project: Project) -> None:
    frame, page = the_pages(project).feedback("widgets")
    assert frame.note is None and frame.note_link is not None
    assert (frame.note_link.label, frame.note_link.href) == ("✎ Note on this page", "#yours")
    assert page.yours is not None and page.yours.id == "page:widgets/feedback"


def test_the_opening_with_a_text_on_its_way_out_comes_first_in_the_side_bar(project: Project) -> None:
    other = project.root / "tasks" / "a-first"
    other.mkdir()
    (other / "claims.json").write_text('{"version": 1, "claims": []}\n', encoding="utf-8")
    frame, _ = the_pages(project).summary("widgets")
    openings = [link for group in frame.side for link in group.links if "/openings/" in link.href]
    assert [link.href for link in openings] == ["/openings/widgets/summary", "/openings/a-first/summary"]
    assert [link.small for link in openings][1] == "No statement yet"


def test_a_request_is_kept_on_the_owners_desk_and_waits_there_to_be_sent(project: Project) -> None:
    desk = MemoryDesk()
    pages = the_pages(project, desk)
    assert pages.press_request("checks:widgets", "run-all") == "/openings/widgets/evidence#you-can"
    (entry,) = desk.read().entries
    assert (entry.kind, entry.about.id, entry.sent, entry.guards) == (
        Kind.REQUEST,
        "checks:widgets",
        None,
        None,
    )
    assert entry.what is not None and (entry.what.id, entry.what.words) == ("run-all", "Run all again")
    _, evidence = pages.evidence("widgets")
    assert (evidence.offers[1].entry, evidence.offers[1].state) == (entry.id, "not sent")
    # It is listed with what the owner keeps, and leads back to the page it was pressed on.
    _, yours = pages.for_you()
    assert [(one.head, one.choice) for one in yours.mine] == [("The checks of “Gears”", "Run all again")]
    assert pages.press_take_back(entry.id, to_place=True) == "/openings/widgets/evidence#you-can"
    assert pages.evidence("widgets")[1].offers[1].entry == ""


@pytest.mark.parametrize(
    ("about", "what", "why"),
    [
        ("checks:widgets", "run-stale", "Nothing is out of date, so there is nothing to run."),
        ("checks:widgets", "run-everything", NO_SUCH_REQUEST),
        ("checks:widgets", "", NO_SUCH_REQUEST),
        ("checks:nobody", "run-all", NO_SUCH_REQUEST),
        ("checks:widgets/extra", "run-all", NO_SUCH_REQUEST),
        ("statement:widgets/C1", "run-all", NO_SUCH_REQUEST),
        ("text:tasks/widgets/answer", "yes-back", NO_SUCH_REQUEST),
        ("", "", NO_SUCH_REQUEST),
    ],
)
def test_a_request_the_page_does_not_offer_as_things_stand_is_refused_and_nothing_is_kept(
    project: Project, about: str, what: str, why: str
) -> None:
    desk = MemoryDesk()
    with pytest.raises(PressRefused) as refused:
        the_pages(project, desk).press_request(about, what)
    assert str(refused.value).startswith(why) and str(refused.value).endswith("Nothing was changed.")
    assert desk.read().entries == ()


def test_a_note_is_left_on_a_statement_and_on_a_step_of_its_proof(project: Project) -> None:
    desk = MemoryDesk()
    pages = the_pages(project, desk)
    assert pages.press_note("statement:widgets/C2", "Is this new?") == "/openings/widgets/statements/C2"
    assert (
        pages.press_note("step:widgets/C2/2", "Why does it add one?")
        == "/openings/widgets/statements/C2#step-2"
    )
    assert [(one.about.id, one.about.words) for one in desk.read().entries] == [
        ("statement:widgets/C2", "C2 “Never more gears than parts” of “Gears”"),
        ("step:widgets/C2/2", "C2 “Never more gears than parts”, step 2"),
    ]
    frame, page = pages.statement("widgets", "C2")
    assert frame.note is not None and [one.words for one in frame.note.kept] == ["Is this new?"]
    assert [[one.words for one in step.place.kept] for step in page.proof if step.place] == [
        [],
        ["Why does it add one?"],
    ]
    # Both are listed on the opening's Summary once they are sent.
    pages.press_send()
    _, summary = pages.summary("widgets")
    assert [one.note for one in summary.requests] == ["Why does it add one?", "Is this new?"]


@pytest.mark.parametrize(
    "place",
    [
        "statement:widgets/C9",
        "statement:nobody/C1",
        "statement:widgets/C2/1",
        "statement:widgets",
        "step:widgets/C2/3",  # its proof has two steps
        "step:widgets/C1/1",  # it has no proof in steps
        "step:widgets/C2/two",
        "step:widgets/C2",
        "step:nobody/C2/1",
        "checks:widgets/count",
        "checks:nobody",
    ],
)
def test_a_note_at_a_statement_or_a_step_that_is_not_there_is_refused(project: Project, place: str) -> None:
    desk = MemoryDesk()
    with pytest.raises(PressRefused):
        the_pages(project, desk).press_note(place, "A note.")
    assert desk.read().entries == ()


def test_what_cannot_be_read_beside_the_opening_is_said_on_the_page_and_the_page_is_still_shown(
    project: Project,
) -> None:
    pages = the_pages(project, runs=SomeRuns(broken="runs/a.json: ValueError: no"))
    _, feedback = pages.feedback("widgets")
    assert feedback.trouble == (
        "The log of questions to other models cannot be read, so who looked and when is missing: "
        "runs/a.json: ValueError: no",
    )
    assert [row.who for row in feedback.raised] == [
        "another model, as a colleague",
        "another model, as a critic",
    ]
    for page in (pages.summary, pages.statements, pages.evidence):
        assert page("widgets")[1].trouble == feedback.trouble
    assert pages.statement("widgets", "C1")[1].trouble == feedback.trouble


def test_the_pages_are_handed_where_checks_stand_and_nothing_that_runs_one(project: Project) -> None:
    pages = the_pages(project)
    _, evidence = pages.evidence("widgets")
    assert evidence.checks[0].mark.words == "pass" == PASSES["count"].word
    # Nothing on the five pages has written into the opening's folder: no result was added.
    assert not (project.root / SET / "checks" / "results.jsonl").exists()
    assert site.REQUEST in site.PRESSES
