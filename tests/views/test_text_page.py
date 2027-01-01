"""Guards: the Text page of an opening and its presses. A press that does not fit the page changes nothing."""

from __future__ import annotations

from pathlib import Path

import pytest

from suite.domain import desk as rules
from suite.domain.hub import Found
from suite.views import site
from suite.views import text as view
from suite.views.pages import NoSuchPage, Pages, PressRefused
from tests.project import SET, Project, a_project
from tests.support import Clock, MemoryDesk, SomeLooks, a_look
from tests.texts import FILE, MARK, NAME, WORDS, a_text, on_disk, the_pages, the_texts

STAND, TAKE_BACK, HOLD = "stand", "take-back", "hold"
ABOUT = "text:tasks/widgets/answer"
OFF = SomeLooks(a_look(7))


@pytest.fixture
def project(tmp_path: Path) -> Project:
    made = a_project(tmp_path)
    on_disk(made)
    return made


def the_card(pages: Pages) -> view.YesCard:
    _, page = pages.text("widgets")
    assert page.text is not None and page.text.yes is not None
    return page.text.yes


def test_the_page_shows_the_text_in_hand_inside_the_openings_frame(project: Project) -> None:
    project.store.write_text(SET, a_text(name="draft", short="A draft", set_aside="never approved"))
    frame, page = the_pages(project, looks=OFF).text("widgets")
    assert (page.title, page.lead) == ("The answer on gears", view.LEAD)
    assert frame.opening is not None and frame.opening.stands == "text approved · waits for the hub"
    assert [tab.label for tab in frame.opening.tabs if tab.on] == ["Text"]
    assert [(one.title, one.current) for one in page.listing] == [("The answer", True), ("A draft", False)]
    assert page.text is not None
    assert (page.text.name, page.text.mark, page.text.met) == (NAME, MARK, "9 of 10")
    # The statements' titles come from the opening, and the question's reading is held against the question.
    # What a statement goes by comes from the opening, and its number leads to its own page.
    assert page.text.lines[1].hows[0].rests == (
        view.Piece("C1", statement="The gear count", href="/openings/widgets/statements/C1"),
    )
    assert page.text.asks is not None and not page.text.asks.stale
    (project.folder / "hand-in" / "question.txt").write_text("Another question?\n", encoding="utf-8")
    _, asked_anew = the_pages(project).text("widgets")
    assert asked_anew.text is not None and asked_anew.text.asks is not None and asked_anew.text.asks.stale


def test_an_opening_without_a_text_on_its_way_says_so_and_lists_what_it_has(tmp_path: Path) -> None:
    bare = a_project(tmp_path)
    _, none = the_pages(bare).text("widgets")
    assert (none.title, none.lead, none.listing, none.text) == (view.NO_TEXT, view.NO_TEXT_LEAD, (), None)
    on_disk(bare, a_text(set_aside="dropped"))
    _, aside = the_pages(bare).text("widgets")
    assert aside.text is None and [one.stands for one in aside.listing] == ["dropped"]
    with pytest.raises(NoSuchPage):
        the_pages(bare).text("nobody")


def test_the_frame_says_where_each_opening_stands_and_counts_the_texts_that_wait(project: Project) -> None:
    waiting = the_pages(project, looks=OFF).frame(site.KEY)
    openings = next(group for group in waiting.side if group.tall)
    assert [(link.label, link.small) for link in openings.links] == [
        ("widgets", "Text approved · waits for the hub")
    ]
    assert (waiting.hub.words, waiting.hub.href) == (
        "The hub is switched off · 1 text waits",
        "/openings/widgets/text",
    )
    stopped = MemoryDesk()
    pages = the_pages(project, stopped, OFF)
    pages.press_text("widgets", NAME, MARK, TAKE_BACK, "")
    frame = pages.frame(site.KEY)
    assert (frame.hub.words, frame.hub.href) == ("The hub is switched off", "")
    openings = next(group for group in frame.side if group.tall)
    assert openings.links[0].small == "Your yes does not stand · not posted"


@pytest.mark.parametrize(
    ("choice", "how", "label"),
    [(TAKE_BACK, "Your yes is taken back", "Take my yes back"), (HOLD, "Your yes is on hold", "Hold it")],
)
def test_a_stop_is_kept_on_the_owners_desk_and_is_in_force_at_once(
    project: Project, choice: str, how: str, label: str
) -> None:
    store = MemoryDesk()
    pages = the_pages(project, store)
    pages.press_text("widgets", NAME, MARK, choice, " Why 3 and not 4? ")
    (entry,) = store.desk.entries
    assert (entry.kind, entry.about.id, entry.guards) == (rules.Kind.STOP, ABOUT, rules.Guarded.POST)
    assert entry.what is not None and (entry.what.id, entry.note) == (choice, "Why 3 and not 4?")
    assert entry.what.words.startswith(label) and entry.sent == entry.kept  # in force from the press
    card = the_card(pages)
    assert card.head.startswith(how) and (card.stopped, card.note) == (True, "Why 3 and not 4?")


def test_my_yes_stands_lifts_the_stop_and_counts_from_the_owners_next_message(project: Project) -> None:
    store, clock = MemoryDesk(), Clock()
    pages = the_pages(project, store, now=clock)
    pages.press_text("widgets", NAME, MARK, TAKE_BACK, "")
    pages.press_text("widgets", NAME, MARK, STAND, "")
    (entry,) = store.desk.entries
    assert entry.taken_back is not None
    assert the_card(pages).head == "Your yes stands again: it counts from your next message to Claude"
    _, page = pages.text("widgets")
    assert page.text is not None and page.text.steps[9].state == "now"

    store.wrote_at = clock()  # the owner writes to Claude
    assert the_card(pages).head == "Your yes stands"
    # With nothing in force, "My yes stands" is how things are: the press changes nothing.
    pages.press_text("widgets", NAME, MARK, STAND, "")
    assert store.desk.entries == (entry,)


def test_a_later_stop_takes_the_place_of_an_earlier_one(project: Project) -> None:
    store = MemoryDesk()
    pages = the_pages(project, store, now=Clock())
    pages.press_text("widgets", NAME, MARK, TAKE_BACK, "")
    pages.press_text("widgets", NAME, MARK, HOLD, "One question first.")
    first, second = store.desk.entries
    assert first.taken_back is not None and second.taken_back is None
    assert (
        the_card(pages).head.startswith("Your yes is on hold")
        and the_card(pages).note == "One question first."
    )
    pages.press_text("widgets", NAME, MARK, STAND, "")
    assert the_card(pages).head.startswith("Your yes stands again")


@pytest.mark.parametrize(
    ("text", "mark", "choice", "note", "says"),
    [
        (NAME, "the-mark-of-another-wording", TAKE_BACK, "", "The text has changed since the page"),
        (NAME, MARK, "post-it-now", "", "names none of the page’s choices"),
        (NAME, MARK, "", "", "names none of the page’s choices"),
        (NAME, MARK, HOLD, "x" * 2001, "A note holds at most 2,000 characters"),
    ],
)
def test_a_press_that_does_not_fit_the_page_is_refused_and_changes_nothing(
    project: Project, text: str, mark: str, choice: str, note: str, says: str
) -> None:
    store = MemoryDesk()
    with pytest.raises(PressRefused, match=says):
        the_pages(project, store).press_text("widgets", text, mark, choice, note)
    assert store.desk.entries == ()


def test_a_press_on_a_text_that_has_no_yes_or_is_not_there_is_refused(project: Project) -> None:
    store = MemoryDesk()
    with pytest.raises(NoSuchPage):
        the_pages(project, store).press_text("widgets", "other", MARK, TAKE_BACK, "")
    with pytest.raises(NoSuchPage):
        the_pages(project, store).press_text("nobody", NAME, MARK, TAKE_BACK, "")
    (project.folder / FILE).write_text(WORDS + " One more sentence.\n", encoding="utf-8")
    changed = the_pages(project, store)
    _, page = changed.text("widgets")
    assert page.text is not None and page.text.yes is None
    with pytest.raises(PressRefused, match="There is no yes of yours on this text"):
        changed.press_text("widgets", NAME, page.text.mark, TAKE_BACK, "")
    with pytest.raises(PressRefused, match="started without the owner’s desk"):
        on_disk(project)
        read_only = Pages(project.store, OFF, the_texts(project, store, OFF))
        read_only.press_text("widgets", NAME, MARK, TAKE_BACK, "")
    assert store.desk.entries == ()


def test_pages_without_texts_show_every_opening_as_having_none(project: Project) -> None:
    bare = Pages(project.store, SomeLooks(a_look(12, Found.ON)))
    _, page = bare.text("widgets")
    assert page.text is None and bare.frame(site.KEY).hub.words == "The hub is on"
