"""Guards: For you and its presses. Kept is not sent; a guarded yes waits for the owner's message."""

from __future__ import annotations

from pathlib import Path

import pytest

from suite.domain.desk import Kind, Named, Stands
from suite.services.desk import ClaudesDesk
from suite.views import for_you as view
from suite.views import frame as bar
from suite.views import notes, site
from suite.views import pages as refusals
from suite.views.pages import Pages, PressRefused
from tests.project import Project, a_project
from tests.support import Clock, MemoryDesk, SomeLooks, a_look
from tests.texts import on_disk, the_pages
from tests.waiting import HELPER, LOOK, SomeQuestions, an_ask, some_questions

OFF = SomeLooks(a_look(7))
THREE = SomeQuestions(some_questions(an_ask(), LOOK, HELPER))


@pytest.fixture
def project(tmp_path: Path) -> Project:
    made = a_project(tmp_path)
    on_disk(made)
    return made


@pytest.fixture
def desk() -> MemoryDesk:
    return MemoryDesk()


@pytest.fixture
def clock() -> Clock:
    """One clock for both sides of the desk: it moves a minute at each reading."""
    return Clock()


@pytest.fixture
def pages(project: Project, desk: MemoryDesk, clock: Clock) -> Pages:
    return the_pages(project, desk, OFF, clock, THREE)


@pytest.fixture
def claude(desk: MemoryDesk, clock: Clock) -> ClaudesDesk:
    return ClaudesDesk(desk, clock)


def kept(desk: MemoryDesk) -> list[tuple[str, str, str, bool]]:
    """What lies on the desk, in short: what each entry is about, the choice, the note, and whether sent."""
    return [
        (entry.about.id, entry.what.id if entry.what else "", entry.note, entry.sent is not None)
        for entry in desk.desk.entries
    ]


def refused(press: object, *args: object) -> str:
    assert callable(press)
    with pytest.raises(PressRefused) as wrong:
        press(*args)
    return str(wrong.value)


# ---------- the page ----------


def test_the_page_shows_what_waits_and_the_frame_counts_it_on_every_page(pages: Pages) -> None:
    frame, page = pages.for_you()
    assert (frame.title, page.lead) == ("For you", view.LEAD)
    assert [card.id for card in page.now] == ["colour"]
    assert [card.id for card in page.later] == ["look", "helper"]
    assert (page.rest, page.left_out, page.unsent, page.desk) == (2, 1, 0, True)
    assert (frame.for_you.label, frame.for_you.href) == ("For you: 1 now · 2 when you like", "/for-you")
    assert frame.unsent is None
    assert frame.note is not None and frame.note.id == "page:for-you"
    link = next(one for group in frame.side for one in group.links if one.label == "For you")
    assert (link.on, link.count, link.says) == (True, 1, bar.NEEDS_YOUR_WORD)
    # The same counts stand in the frame of every other page.
    assert pages.frame(site.KEY).for_you.label == "For you: 1 now · 2 when you like"
    assert pages.text("widgets")[0].for_you.label == "For you: 1 now · 2 when you like"


def test_the_page_and_the_bar_count_the_questions_that_wait_in_one_way(pages: Pages) -> None:
    # A critic met "8 when you like" in the bar beside "When you like · 9" on the page (2027-01-01): the
    # bar counted what still waits, the page the cards it shows.
    frame, page = pages.for_you()
    assert (page.now_count, page.later_count) == ("1", "2")
    pages.press_answer("look", "not-now", "")
    frame, page = pages.for_you()
    assert (page.later_count, frame.for_you.label) == ("2", "For you: 1 now · 2 when you like")  # kept only
    pages.press_send()
    frame, page = pages.for_you()
    assert frame.for_you.label == "For you: 1 now · 1 when you like"
    assert (page.now_count, page.later_count) == ("1", "1 · 1 answered")
    assert len(page.later) == 2  # the answered question stays on the page


def test_a_text_with_the_owners_yes_is_listed_as_approved_and_not_yet_done(pages: Pages) -> None:
    (row,) = pages.for_you()[1].approved
    assert row.what == "Posting “The answer on gears” on the hub"
    assert (row.href, row.chip) == ("/openings/widgets/text", "text approved · waits for the hub")
    assert "The hub is switched off" in row.sub


def test_a_record_of_questions_that_cannot_be_read_takes_no_page_down(project: Project) -> None:
    pages = the_pages(project, questions=SomeQuestions(broken="desk/questions.json: version: not 1"))
    frame, page = pages.for_you()
    assert (page.trouble, page.now, page.later) == ("desk/questions.json: version: not 1", (), ())
    assert frame.for_you.label == "For you" and pages.text("widgets")[1].text is not None


# ---------- a press on a question ----------


def test_a_choice_is_kept_at_once_and_reaches_claude_only_when_sent(
    pages: Pages, desk: MemoryDesk, claude: ClaudesDesk
) -> None:
    assert pages.press_answer("colour", "red", "Not blue.") == "/for-you#ask-colour"
    assert kept(desk) == [("question:colour", "red", "Not blue.", False)]
    frame, page = pages.for_you()
    assert page.now[0].state == view.ANSWERED_NOT_SENT and page.unsent == 1
    assert frame.unsent is not None and frame.unsent.label == "Not sent: 1 answer · send"
    assert frame.for_you.label == "For you: 1 now · 2 when you like"  # kept is not answered for Claude
    assert claude.read().shown == () and claude.read().unsent == 1
    # A change of mind before sending takes the earlier choice's place.
    pages.press_answer("colour", "blue", "")
    assert kept(desk) == [("question:colour", "blue", "", False)]
    assert pages.press_send() == "/for-you#sent"
    assert kept(desk) == [("question:colour", "blue", "", True)]
    frame, page = pages.for_you()
    assert (frame.for_you.label, frame.unsent, page.unsent) == ("For you: 2 when you like", None, 0)
    (shown,) = claude.read().shown
    assert (shown.new, shown.counts) == (True, True)


def test_keep_note_keeps_a_note_alone_and_then_goes_with_the_choice(pages: Pages, desk: MemoryDesk) -> None:
    pages.press_answer("colour", "", "Why not green?")
    assert kept(desk) == [("question:colour", "", "Why not green?", False)]
    assert desk.desk.entries[0].kind is Kind.NOTE
    pages.press_answer("colour", "red", "Why not green?")
    assert kept(desk) == [("question:colour", "red", "Why not green?", False)]
    pages.press_answer("colour", "", "Red, then.")
    assert kept(desk) == [("question:colour", "red", "Red, then.", False)]
    pages.press_answer("colour", "", "")  # the choice stays; its note is emptied
    assert kept(desk) == [("question:colour", "red", "", False)]


def test_send_sends_nothing_twice(pages: Pages, desk: MemoryDesk) -> None:
    pages.press_answer("colour", "red", "")
    pages.press_send()
    first = desk.desk
    pages.press_send()
    pages.press_answer("colour", "red", "")  # exactly what was sent
    pages.press_send()
    assert desk.desk == first


@pytest.mark.parametrize(
    ("question", "choice", "note", "says"),
    [
        ("size", "red", "", refusals.NO_SUCH_QUESTION),
        ("rounded", "", "A note.", refusals.NO_SUCH_QUESTION),  # what Claude decided is no question
        ("colour", "green", "", refusals.NOT_A_CHOICE),
        ("colour", "one-look", "", refusals.NOT_A_CHOICE),  # another question's choice
        ("colour", "red", "x" * 2001, refusals.NOTE_TOO_LONG),
    ],
)
def test_a_press_that_fits_no_question_changes_nothing(
    pages: Pages, desk: MemoryDesk, question: str, choice: str, note: str, says: str
) -> None:
    assert refused(pages.press_answer, question, choice, note) == says
    assert desk.desk.entries == ()


def test_without_a_desk_the_page_says_so_and_every_press_is_refused(project: Project) -> None:
    pages = Pages(project.store, OFF, questions=THREE)
    frame, page = pages.for_you()
    assert (page.desk, page.mine, frame.note, frame.unsent) == (False, (), None, None)
    assert frame.for_you.label == "For you: 1 now · 2 when you like"
    for press, args in (
        (pages.press_answer, ("colour", "red", "")),
        (pages.press_note, ("page:key", "A note.")),
        (pages.press_take_back, ("d-1",)),
        (pages.press_send, ()),
        (pages.press_picks, ()),
        (pages.press_clear, ()),
    ):
        assert refused(press, *args) == refusals.NO_DESK


# ---------- a yes to one of the three ----------


def test_a_yes_given_on_the_page_counts_only_after_the_owner_wrote_to_claude(
    pages: Pages, desk: MemoryDesk, claude: ClaudesDesk, clock: Clock
) -> None:
    """The rule the whole desk rests on: a yes to a post, to an agent or to a question to another model
    never arrives while Claude works alone."""
    pages.press_answer("look", "one-look", "")
    pages.press_answer("colour", "red", "")
    desk.wrote_at = clock()  # the owner wrote before sending: that is not the word
    pages.press_send()
    sheet = {one.entry.about.id: one for one in claude.read().shown}
    yes, plain = sheet["question:look"], sheet["question:colour"]
    assert (yes.entry.guards, yes.waits, yes.counts) == (LOOK.options[1].guards, True, False)
    assert (plain.waits, plain.counts) == (False, True)
    card = next(one for one in pages.for_you()[1].later if one.id == "look")
    assert card.state.endswith(notes.WAITS_FOR_YOUR_MESSAGE)
    desk.wrote_at = clock()  # the owner's own message, after the yes was sent
    yes = next(one for one in claude.read().shown if one.entry.about.id == "question:look")
    assert (yes.waits, yes.counts) == (False, True)
    card = next(one for one in pages.for_you()[1].later if one.id == "look")
    assert notes.WAITS_FOR_YOUR_MESSAGE not in card.state


def test_claudes_pick_for_the_rest_leaves_out_a_yes_and_what_the_owner_chose(
    pages: Pages, desk: MemoryDesk
) -> None:
    pages.press_answer("colour", "red", "Mine.")
    pages.press_answer("look", "", "Ask me again in spring.")  # a note alone: the pick takes it along
    assert pages.press_picks() == "/for-you#yours"
    assert sorted(kept(desk)) == [
        ("question:colour", "red", "Mine.", False),
        ("question:look", "not-now", "Ask me again in spring.", False),
    ]
    # Claude's pick on the helper is a yes to an agent. It is not taken, and the page says one is left out.
    page = pages.for_you()[1]
    assert (page.rest, page.left_out) == (0, 1)
    assert all(entry.guards is None for entry in desk.desk.entries)
    pages.press_picks()  # nothing is left for it to do
    assert len(desk.desk.entries) == 2


# ---------- taking back ----------


def test_clear_all_drops_what_is_kept_and_leaves_what_was_sent(pages: Pages, desk: MemoryDesk) -> None:
    pages.press_answer("colour", "red", "")
    pages.press_send()
    pages.press_answer("look", "not-now", "")
    pages.press_note("page:key", "Plainer.")
    assert pages.press_clear() == "/for-you#yours"
    assert kept(desk) == [("question:colour", "red", "", True)]


def test_what_is_kept_goes_without_a_trace_and_what_claude_read_shows_as_taken_back(
    pages: Pages, desk: MemoryDesk, claude: ClaudesDesk
) -> None:
    pages.press_answer("colour", "red", "")
    assert pages.press_take_back("d-1") == "/for-you#yours"
    assert desk.desk.entries == ()
    pages.press_answer("colour", "red", "")
    pages.press_send()
    claude.read()
    assert pages.press_take_back("d-2") == "/for-you#sent"
    (entry,) = claude.read().shown
    assert (entry.stands, entry.counts, entry.new) == (Stands.TAKEN_BACK, False, True)  # Claude is told
    frame, page = pages.for_you()
    assert page.now[0].state == view.NOT_ANSWERED and frame.for_you.label.startswith("For you: 1 now")
    assert [(one.mark, one.can_take_back) for one in page.sent] == [("back", False)]


def test_a_note_taken_back_where_it_was_left_leads_back_there(pages: Pages, desk: MemoryDesk) -> None:
    pages.press_note("line:widgets/answer/2", "Plainer.")
    assert pages.press_take_back("d-1", to_place=True) == "/openings/widgets/text#line-2"
    pages.press_note("decided:rounded", "Why down?")
    assert pages.press_take_back("d-2", to_place=True) == "/for-you#decided-rounded"
    pages.press_answer("colour", "red", "")
    assert pages.press_take_back("d-3", to_place=True) == "/for-you#yours"  # an answer has no such place
    assert desk.desk.entries == ()


def test_what_cannot_be_taken_back_is_refused_and_says_why(
    pages: Pages, desk: MemoryDesk, claude: ClaudesDesk
) -> None:
    assert refused(pages.press_take_back, "d-9") == refusals.NO_SUCH_ENTRY
    pages.press_text("widgets", "answer", pages.text("widgets")[1].text.mark, "hold", "")  # type: ignore[union-attr]
    stop = desk.desk.entries[0]
    assert stop.kind is Kind.STOP
    # A stop on a post is lifted on the text's own page, where the owner sees what the lifting means.
    assert refused(pages.press_take_back, stop.id) == refusals.STOP_ELSEWHERE
    pages.press_answer("colour", "red", "")
    pages.press_send()
    claude.read()
    claude.answer("d-2", "Red it is.")
    assert refused(pages.press_take_back, "d-2") == refusals.ANSWERED_ALREADY
    pages.press_note("page:key", "Plainer.")
    pages.press_send()
    claude.read()
    pages.press_take_back("d-3")
    assert refused(pages.press_take_back, "d-3") == refusals.ALREADY_BACK
    assert [entry.id for entry in desk.desk.entries] == [stop.id, "d-2", "d-3"]


# ---------- a note anywhere ----------


@pytest.mark.parametrize(
    ("place", "words", "back"),
    [
        ("page:key", "The page “Key: marks and words”", "/key"),
        ("page:for-you", "The page “For you”", "/for-you"),
        ("page:widgets/text", "The page “Text” of “widgets”", "/openings/widgets/text"),
        ("line:widgets/answer/2", "“The answer on gears”, line 2", "/openings/widgets/text#line-2"),
        ("decided:rounded", "Claude decided: Gear counts are rounded down.", "/for-you#decided-rounded"),
    ],
)
def test_a_note_is_kept_with_the_place_in_the_programs_own_words(
    pages: Pages, desk: MemoryDesk, place: str, words: str, back: str
) -> None:
    assert pages.press_note(place, "  Say this plainer.  ") == back
    (entry,) = desk.desk.entries
    assert (entry.kind, entry.about, entry.note) == (
        Kind.NOTE,
        Named(id=place, words=words),
        "Say this plainer.",
    )
    assert entry.sent is None and entry.guards is None


def test_notes_stand_side_by_side_and_show_where_they_were_left(pages: Pages, desk: MemoryDesk) -> None:
    pages.press_note("line:widgets/answer/2", "First.")
    pages.press_note("line:widgets/answer/2", "Second.")
    pages.press_note("page:widgets/text", "On the whole page.")
    frame, page = pages.text("widgets")
    assert page.text is not None
    line = next(one for one in page.text.lines if one.n == 2)
    assert line.place is not None and [one.words for one in line.place.kept] == ["First.", "Second."]
    assert all(not one.place.kept for one in page.text.lines if one.n != 2 and one.place is not None)
    assert frame.note is not None and [one.words for one in frame.note.kept] == ["On the whole page."]
    assert frame.unsent is not None and frame.unsent.label == "Not sent: 3 notes · send"
    assert [one.head for one in pages.for_you()[1].mine] == [
        "Note on “The answer on gears”, line 2",
        "Note on “The answer on gears”, line 2",
        "Note on The page “Text” of “widgets”",
    ]


@pytest.mark.parametrize(
    "place",
    [
        "page:today",  # a page of the map that is not built
        "page:nowhere",
        "page:widgets/no-such-tab",  # no page of the opening
        "run:widgets/1",  # a run the opening has no record of
        "run:nobody/1",
        "run:widgets/one",
        "idea:widgets/I-9",  # an idea the opening does not hold
        "idea:nobody/I-1",
        "page:nobody/text",
        "line:widgets/answer/99",
        "line:widgets/answer/two",
        "line:widgets/draft/1",
        "line:nobody/answer/1",
        "decided:nothing",
        "question:colour",  # a note on a question goes through its card
        "text:tasks/widgets/answer",  # the name a stop on the post is kept under
        "/key",
        "",
    ],
)
def test_a_note_at_a_place_the_pages_do_not_have_is_refused(
    pages: Pages, desk: MemoryDesk, place: str
) -> None:
    assert refused(pages.press_note, place, "A note.") == refusals.NO_SUCH_PLACE
    assert desk.desk.entries == ()


def test_an_empty_note_or_one_too_long_is_refused(pages: Pages, desk: MemoryDesk) -> None:
    assert refused(pages.press_note, "page:key", " \n ") == refusals.EMPTY_NOTE
    assert refused(pages.press_note, "page:key", "x" * 2001) == refusals.NOTE_TOO_LONG
    pages.press_note("page:key", "x" * 2000)
    assert len(desk.desk.entries) == 1


def test_a_note_never_stops_or_approves_anything(pages: Pages, desk: MemoryDesk) -> None:
    before = pages.text("widgets")[1].text
    pages.press_note("line:widgets/answer/2", "Take my yes back.")  # words are words
    pages.press_send()
    after = pages.text("widgets")[1].text
    assert before is not None and after is not None
    assert (after.met, after.yes) == (before.met, before.yes)
    assert [entry.kind for entry in desk.desk.entries] == [Kind.NOTE]
