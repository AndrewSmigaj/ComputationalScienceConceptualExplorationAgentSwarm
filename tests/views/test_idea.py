"""Guards: the page of one idea. The attempt stage by stage, its statements, and the owner's stop on it."""

from __future__ import annotations

from suite.domain.claims import wording
from suite.domain.readings import OfIdea
from suite.views import idea as view
from suite.views import ideas as ideas_view
from suite.views import notes, requests
from suite.views.idea import IdeaPage
from suite.views.opening import Work
from suite.views.summary import DONE, HOLD, NOT_YET, Stage
from tests.opening import LINES, some_work
from tests.support import ADesk
from tests.views.test_ideas import wider


def page(work: Work, idea: str) -> IdeaPage:
    made = view.idea(work, idea)
    assert made is not None
    return made


def test_an_idea_a_text_rests_on_shows_the_attempt_as_far_as_the_text() -> None:
    made = page(some_work(ideas=wider()), "I-1")
    assert (made.ref.number, made.ref.name, made.title, made.line) == (
        "I-1",
        "Count the gears",
        "Count the gears",
        None,
    )
    assert made.stages[:5] == (
        Stage(DONE, "Idea", "run 1, step 1"),
        Stage(DONE, "Written as a statement", "1 statement"),
        Stage(DONE, "A check passes", "1 check passes"),
        Stage(DONE, "Looked at", "1 look, 0 points raised"),
        Stage(DONE, "In a text", "your yes, 2 Jan"),
    )
    # The last stage is the text's own: not posted, it says how far the text is from going.
    assert (made.stages[5].name, made.stages[5].state) == ("On the hub", HOLD)
    assert made.stages[5].small.endswith("conditions met")
    assert (made.stage.word, made.where) == ("in a text", "a candidate in a text, not ranked")
    assert made.why_head == "Why it is in the text" and made.why == "made up" and made.reason == ""
    (row,) = made.statements
    assert (row.ref.number, row.ref.ringed, row.trust.word, row.looks) == ("C1", True, "checked", 1)
    assert row.checks == ("The gears, counted",)
    assert (
        made.raised == ()
        and made.quiet == "1 look found nothing."
        and made.looks == "1 look at its statements"
    )
    assert made.came.words == "run 1 · step 1" and made.pictures == ("a frame (clockwork)",)
    assert (made.cost, made.cost_words) == ("none", "nothing to do")
    assert made.ideas_href == "/openings/widgets/ideas" and made.about == "idea:widgets/I-1"


def test_the_points_raised_on_its_statements_are_shown_with_what_became_of_each() -> None:
    made = page(some_work(ideas=wider()), "I-2")
    assert [(row.ref.number, row.who) for row in made.raised] == [
        ("C2", "Small 1, as a colleague"),
        ("C2", "Large 1, as a critic"),
    ]
    assert made.looks == "2 looks at its statements" and made.quiet == ""
    assert made.stages[3] == Stage(DONE, "Looked at", "2 looks, 2 points raised")


def test_an_idea_with_nothing_written_down_says_so_and_stands_where_the_order_has_it() -> None:
    made = page(some_work(ideas=wider()), "I-4")
    assert [stage.state for stage in made.stages] == [DONE, NOT_YET, NOT_YET, NOT_YET, NOT_YET, NOT_YET]
    assert [stage.small for stage in made.stages[1:]] == [
        "0 statements", "no check named", "0 looks", "no text rests on it", "nothing is posted",
    ]  # fmt: skip
    assert made.statements == () and made.looks == "no other model has looked yet"
    assert (made.stage.word, made.where) == ("no statement yet", "a candidate, 2 of 3 to work on")
    assert made.why_head == "Why it stands here" and made.pictures == ("our own earlier count",)
    below = page(some_work(ideas=wider(below=2)), "I-4")
    assert below.where == "kept below the line"
    aside = page(some_work(ideas=wider()), "I-6")
    assert aside.where == "set aside: a dead end after work" and aside.why_head == "Why it was set aside"
    assert aside.reason == "A dead end after work" and not aside.can_stop and aside.stop is None


def test_claudes_line_names_the_idea_and_is_marked_once_the_idea_is_worded_anew() -> None:
    held = wider()
    third = next(one for one in held.ideas if one.id == "I-3")
    fits = OfIdea(
        id="I-3", of=wording(third.statement), name="The third", says="It says this.", gain="A gain."
    )
    stale = OfIdea(id="I-4", of="an earlier wording", name="The fourth", says="It said that.")
    lines = LINES.model_copy(update={"ideas": (fits, stale)})
    made = page(some_work(ideas=held, readings=lines), "I-3")
    assert (made.ref.name, made.title) == ("The third", "Idea 3")
    assert made.line is not None and (made.line.says, made.line.more, made.line.earlier) == (
        "It says this.",
        "A gain.",
        False,
    )
    other = page(some_work(ideas=held, readings=lines), "I-4")
    assert other.line is not None and other.line.earlier and other.ref.name == "The fourth"


def test_no_page_for_an_idea_the_record_does_not_hold() -> None:
    assert view.idea(some_work(ideas=wider()), "I-9") is None
    assert view.idea(some_work(ideas=None), "I-1") is None


def test_an_idea_can_be_stopped_with_a_reason_and_the_stop_shows_from_the_press() -> None:
    desk, held = ADesk(), wider()
    before = page(some_work(ideas=held, sheet=desk.shown), "I-3")
    assert before.can_stop and before.stop is None and before.requests == () and before.flagged == ""
    assert before.place is not None and (before.place.id, before.place.label) == (
        "idea:widgets/I-3",
        "✎ Note on this",
    )
    entry = desk.keep(ideas_view.stop_press(some_work(ideas=held), "I-3", "Not worth the time."))
    after = page(some_work(ideas=held, sheet=desk.shown), "I-3")
    assert after.stop is not None and (after.stop.entry, after.stop.reason) == (
        entry.id,
        "Not worth the time.",
    )
    assert after.stop.read == "Claude reads it as its next turn begins" and not after.can_stop
    assert after.where == "set aside: stopped by you" and after.why_head == "Why it was set aside"
    assert (after.why, after.reason) == ("Not worth the time.", "")
    (listed,) = after.requests
    assert (listed.head, listed.mark, listed.note) == ("Stop this idea", "stop", "Not worth the time.")
    desk.read()
    assert page(some_work(ideas=held, sheet=desk.shown), "I-3").stop.read == "read by Claude"  # type: ignore[union-attr]
    desk.take_back(entry.id)
    lifted = page(some_work(ideas=held, sheet=desk.shown), "I-3")
    assert lifted.stop is None and lifted.can_stop and lifted.where == "a candidate, 1 of 3 to work on"


def test_a_text_that_rests_on_a_stopped_idea_is_flagged_and_not_withdrawn() -> None:
    desk, held = ADesk(), wider()
    desk.keep(ideas_view.stop_press(some_work(ideas=held), "I-1", ""))
    work = some_work(ideas=held, sheet=desk.shown)
    stopped = page(work, "I-1")
    assert stopped.flagged == "The answer on gears" and stopped.text_href == "/openings/widgets/text"
    # The text's own page is told the same: which idea, and through which of its statements.
    (told,) = ideas_view.stopped_under_text(work)
    assert (told.number, told.href) == ("I-1", "/openings/widgets/ideas/I-1") and told.statements
    assert set(told.statements.split(", ")) <= set(work.in_text)
    assert ideas_view.stopped_under_text(some_work(ideas=held, sheet=())) == ()
    desk.keep(ideas_view.stop_press(work, "I-3", ""))  # no statement of I-3 is in the text
    assert len(ideas_view.stopped_under_text(some_work(ideas=held, sheet=desk.shown))) == 1
    assert (
        work.current is not None and work.current.text.yes is not None
    )  # the owner's yes to the text stands


def test_a_note_on_an_idea_and_what_was_sent_about_it_show_on_its_page_alone() -> None:
    desk, held = ADesk(), wider()
    work = some_work(ideas=held)
    desk.keep(notes.press(ideas_view.named(work, "I-3"), "Is this the same as I-5?"))
    offer = ideas_view.offer(work, "idea:widgets/I-4", "above:I-3")
    assert offer is not None
    desk.keep(requests.press(offer))
    third = page(some_work(ideas=held, sheet=desk.shown), "I-3")
    assert third.place is not None and [one.words for one in third.place.kept] == ["Is this the same as I-5?"]
    assert (third.kept, third.requests) == (1, ())
    desk.send()
    fourth = page(some_work(ideas=held, sheet=desk.shown), "I-4")
    assert [(one.head, one.mark) for one in fourth.requests] == [("Move it above “Idea 3”", "sent")]
    assert fourth.kept == 0 and fourth.place is not None and fourth.place.kept == ()
    assert page(some_work(ideas=held, sheet=desk.shown), "I-5").requests == ()


def test_pages_started_without_the_owners_desk_offer_no_note_and_no_stop() -> None:
    made = page(some_work(ideas=wider(), sheet=None), "I-3")
    assert made.place is None and not made.can_stop and made.requests == ()
