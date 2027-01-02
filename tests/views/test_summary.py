"""Guards: the Summary page. The eight stages and what is next follow the records, state by state."""

from __future__ import annotations

from typing import Any

import pytest

from suite.domain.texts import Posted
from suite.views import evidence as evidence_view
from suite.views import ideas as ideas_view
from suite.views import notes, requests
from suite.views import summary as view
from suite.views.evidence import Tile
from suite.views.summary import DONE, HOLD, NOT_YET, NOW, Stage
from tests.domain.test_ready import a_stop
from tests.opening import REVIEWS, THE_OPENING, some_work
from tests.support import NOON, ADesk, a_press
from tests.texts import HUB_OFF, PASSES, a_text
from tests.views.test_ideas import hundreds, wider

# The two looks that leave no point open: with them every condition of the text is met.
QUIET: dict[str, Any] = {"reviews": REVIEWS[:2]}


def test_the_stages_before_the_text_are_read_from_what_the_records_hold() -> None:
    stages = view.summary(some_work()).stages
    assert stages[:6] == (
        Stage(DONE, "Chosen", "picked with you"),
        Stage(DONE, "Read", "the whole thread"),
        Stage(DONE, "Explored", "run 1"),
        Stage(DONE, "Ideas ranked", "2 ideas"),
        Stage(DONE, "Checked", "1 of 1 check passes"),
        Stage(DONE, "Looked at", "3 looks by other models"),
    )
    assert [stage.name for stage in stages[6:]] == ["Text", "On the hub"]


def test_a_stage_the_records_say_nothing_about_is_not_claimed() -> None:
    bare = THE_OPENING.model_copy(update={"chosen": "", "read": ""})
    work = some_work(opening=bare, ideas=None, reviews=(), rounds=(), texts=(), standings={})
    assert view.summary(work).stages == (
        Stage(NOT_YET, "Chosen", "not recorded"),
        Stage(NOT_YET, "Read", "not recorded"),
        Stage(NOT_YET, "Explored", "no run yet"),
        Stage(NOT_YET, "Ideas ranked", "none yet"),
        Stage(NOW, "Checked", "0 of 1 check passes"),
        Stage(NOT_YET, "Looked at", "not yet"),
        Stage(NOT_YET, "Text", "none yet"),
        Stage(NOT_YET, "On the hub", "nothing is posted"),
    )
    none = view.summary(some_work(claims=(), checks=(), reviews=(), texts=()))
    assert none.stages[4] == Stage(NOT_YET, "Checked", "no check yet")


@pytest.mark.parametrize(
    ("changes", "text", "hub", "label", "whose", "head"),
    [
        (QUIET, (DONE, "your yes, 2 Jan"), (NOW, "ready to go"), "Claude, now", "claude", "Post the answer."),
        (
            QUIET | {"facts": {"hub": HUB_OFF}},
            (DONE, "your yes, 2 Jan"),
            (HOLD, "waits: the hub is off"),
            "Waiting",
            "hub",
            "Post the answer when the hub is back.",
        ),
        (
            {},  # a point on a statement the text rests on is open
            (DONE, "your yes, 2 Jan"),
            (HOLD, "waits: 9 of 10 conditions met"),
            "Claude, now",
            "claude",
            "Get the text ready to go.",
        ),
        (
            QUIET | {"texts": (a_text(yes=None),)},
            (HOLD, "waits for your yes"),
            (NOT_YET, "nothing is posted"),
            "Yours, now",
            "you",
            "Read the text and say whether it may go.",
        ),
        (
            QUIET | {"facts": {"held": a_stop()}},
            (HOLD, "your yes does not stand"),
            (NOT_YET, "nothing is posted"),
            "Yours, any time",
            "you",
            "Nothing will be posted while your yes does not stand.",
        ),
        (
            QUIET | {"facts": {"held": a_stop(lifted=True)}},
            (HOLD, "your yes counts from your next message"),
            (NOT_YET, "nothing is posted"),
            "Yours, any time",
            "you",
            "Write to Claude for your yes to count.",
        ),
    ],
)
def test_the_text_and_the_hub_stand_as_the_text_on_its_way_out_does_and_next_says_whose_move_it_is(
    changes: dict[str, Any], text: tuple[str, str], hub: tuple[str, str], label: str, whose: str, head: str
) -> None:
    page = view.summary(some_work(**changes))
    assert page.stages[6:] == (Stage(text[0], "Text", text[1]), Stage(hub[0], "On the hub", hub[1]))
    (step,) = page.next
    assert (step.label, step.whose, step.head) == (label, whose, head)
    assert step.link == view.Part("The answer on gears", "/openings/widgets/text")
    assert all(step.subs)


def test_a_yes_that_waits_for_the_hub_asks_nothing_of_the_owner_and_says_what_happens_then() -> None:
    (step,) = view.summary(some_work(facts={"hub": HUB_OFF}, **QUIET)).next
    assert step.whose_words == "for the hub"
    assert step.subs == (
        "Nothing is needed from you. You said yes to this exact text on 2 Jan, 12:00.",
        view.WHEN_THE_HUB_IS_BACK,
    )
    assert "never in a loop" in view.WHEN_THE_HUB_IS_BACK


def test_without_a_text_on_its_way_out_nothing_is_next_and_a_posted_text_is_done() -> None:
    none = view.summary(some_work(texts=(), ideas=None))
    assert none.next == () and none.asks is None and none.text_href == ""
    posted = view.summary(some_work(texts=(a_text(posted=Posted(at=NOON, id="p-1")),), **QUIET))
    assert posted.next == ()
    assert posted.stages[6:] == (
        Stage(DONE, "Text", "your yes, 2 Jan"),
        Stage(DONE, "On the hub", "posted 2 Jan"),
    )
    assert ["".join(part.words for part in event.parts) for event in posted.lately][0] == (
        "“The answer on gears” was posted on the hub."
    )


def test_claudes_line_on_the_opening_is_marked_once_the_text_it_was_written_for_has_changed() -> None:
    page = view.summary(some_work())
    assert page.line is not None
    assert (page.line.says, page.line.more, page.line.earlier) == (
        "The question is answered.",
        "No more gears than parts.",
        False,
    )
    changed = view.summary(some_work(facts={"words": "Gears of a widget, told anew."}))
    assert (
        changed.line is not None and changed.line.earlier and changed.line.says == "The question is answered."
    )
    gone = view.summary(some_work(texts=()))
    assert gone.line is not None and gone.line.earlier
    assert view.summary(some_work(readings=None)).line is None


def test_how_far_to_trust_it_is_worked_out_from_the_statements_the_text_rests_on() -> None:
    # The looks at statements and the looks at the text are counted apart, each with its own points: run
    # together they read as two counts of one thing (a critic's point, 2027-01-01).
    assert view.summary(some_work(**QUIET)).trust == (
        "The text rests on 2 statements: 1 checked, 1 by hand. Other models looked at statements 2 times "
        "and raised 1 point; every one is answered. They looked at the text 2 times and raised 2 points; "
        "every one of those was tested."
    )
    assert view.summary(some_work()).trust.endswith(
        "Other models looked at statements 3 times and raised 2 points; 1 point not answered yet. They "
        "looked at the text 2 times and raised 2 points; every one of those was tested."
    )
    assert view.summary(some_work(texts=())).trust == (
        "Its 3 statements: 1 checked, 1 by hand, 1 cited. Other models looked at statements 3 times and "
        "raised 2 points; 1 point not answered yet."
    )
    assert view.summary(some_work(texts=(), reviews=REVIEWS[:1])).trust.endswith(
        "Other models looked at statements 1 time and raised no point."
    )
    assert view.summary(some_work(texts=(), reviews=())).trust.endswith(
        "No other model has looked at a statement yet."
    )
    assert view.summary(some_work(claims=(), checks=(), reviews=(), texts=())).trust == (
        "No statement is written yet, so there is nothing to trust or to doubt."
    )


def test_what_happened_lately_is_told_latest_first_each_leading_to_where_it_is_shown() -> None:
    told = [
        (
            event.when,
            "".join(part.words for part in event.parts),
            [part.href for part in event.parts if part.href],
        )
        for event in view.summary(some_work()).lately
    ]
    assert told == [
        ("2 Jan, 12:00", "You said yes to the text. Text approved · not ready.", ["/openings/widgets/text"]),
        (
            "2 Jan",
            "3 looks at statements by another model: 2 raised a point; 1 point not answered yet.",
            ["/openings/widgets/feedback"],
        ),
        (
            "2 Jan",
            "2 colleagues made 3 suggestions: 2 taken, 1 not.",
            ["/openings/widgets/feedback#colleagues"],
        ),
        ("2 Jan", "Run 1 of the exploration made 2 ideas.", ["/openings/widgets/ideas"]),
    ]
    quiet = view.summary(some_work(reviews=REVIEWS[:1], rounds=(), ideas=None, texts=())).lately
    assert ["".join(part.words for part in event.parts) for event in quiet] == [
        "1 look at a statement by another model: none raised a point."
    ]
    assert view.summary(some_work(reviews=(), rounds=(), ideas=None, texts=())).lately == ()


def test_the_counts_lead_to_the_pages_that_show_what_they_count() -> None:
    page = view.summary(some_work())
    assert page.ideas == Tile(
        "2", "ideas from run 1", "0 to work on · 2 in the text", "/openings/widgets/ideas"
    )
    assert page.statements == Tile("3", "statements", href="/openings/widgets/statements")
    assert page.bar.says == "1 checked, 1 by hand, 1 cited"
    assert page.checks == Tile(
        "1 of 1",
        "checks pass, on Evidence",
        "all up to date · 0 in Lean, 1 by script",
        "/openings/widgets/evidence",
    )
    assert page.feedback == Tile(
        "1",
        "point still open",  # one point, said as one: a critic met "1 points still open" (2027-01-02)
        "3 looks: 2 by a critic, 1 by a colleague · 2 points raised",
        "/openings/widgets/feedback",
    )
    stale = {"count": PASSES["count"].model_copy(update={"changed": ("count.py",)})}
    assert (
        view.summary(some_work(standings=stale)).checks.small == "0 of 1 up to date · 0 in Lean, 1 by script"
    )
    bare = view.summary(some_work(claims=(), checks=(), reviews=(), ideas=None, texts=()))
    assert (bare.ideas, bare.checks.big, bare.checks.small) == (None, "0", "this opening declares none")
    assert bare.feedback.small == "no other model has looked yet"
    answered = view.summary(some_work(**QUIET)).feedback
    assert (answered.big, answered.small.endswith("1 point raised, every one is answered")) == ("0", True)


def test_the_hubs_question_is_shown_word_for_word_with_claudes_reading_of_it() -> None:
    asks = view.summary(some_work()).asks
    assert asks is not None and asks.reading is not None
    assert asks.words == "How many gears has a widget of size n? Cite a source for any known value."
    assert (asks.reading.lead, asks.reading.stale) == ("It asks how many gears a widget has.", False)


def test_what_the_owner_sent_about_this_opening_is_listed_and_nothing_about_another() -> None:
    desk = ADesk()
    work = some_work()
    asked = desk.keep(requests.press(evidence_view.offers(work)[1]))
    desk.keep(notes.press(notes.of_tab("widgets", "Gears", "feedback", "Feedback"), "Good so far."))
    desk.keep(notes.press(notes.of_line("widgets", "answer", "The answer on gears", 2), "Plainer."))
    desk.keep(notes.press(notes.of_tab("gadgets", "Gadgets", "text", "Text"), "Another opening."))
    desk.keep(notes.press(notes.of_page("key", "Marks and words"), "No opening at all."))
    desk.keep(a_press())  # an answer to a question
    page = view.summary(some_work(sheet=desk.shown))
    assert (page.requests, page.kept, page.desk) == ((), 3, True)
    desk.send()
    page = view.summary(some_work(sheet=desk.shown))
    assert page.kept == 0
    assert [(one.head, one.note) for one in page.requests] == [
        ("Note on “The answer on gears”, line 2", "Plainer."),
        ("Note on The page “Feedback” of “Gears”", "Good so far."),
        ("Run all again", ""),
    ]
    assert page.requests[2].id == asked.id and page.requests[2].what == "The checks of “Gears”"
    assert view.summary(some_work(sheet=None)).desk is False


@pytest.mark.parametrize(
    ("about", "of_it"),
    [
        ("page:widgets/summary", True),
        ("line:widgets/answer/3", True),
        ("statement:widgets/C1", True),
        ("step:widgets/C2/1", True),
        ("checks:widgets", True),
        ("text:tasks/widgets/answer", True),  # a stop on the post of its text
        ("page:widgets", True),
        ("page:widgets-two/summary", False),
        ("text:tasks/widgets-two/answer", False),
        ("page:key", False),
        ("question:colour", False),
        ("widgets", False),
    ],
)
def test_something_on_the_desk_is_about_an_opening_by_the_name_it_is_kept_under(
    about: str, of_it: bool
) -> None:
    assert notes.about_opening(about, "widgets", "tasks/widgets") is of_it


def test_the_ideas_to_work_on_next_are_named_in_order_and_claude_starts_at_the_top() -> None:
    page = view.summary(some_work(ideas=wider()))
    assert page.ideas == Tile(
        "6", "ideas from run 1", "3 to work on · 2 in the text · 1 set aside", "/openings/widgets/ideas"
    )
    top = page.top
    assert top is not None and top.of == "the first 3 of 3"
    assert [(row.place, row.ref.number, row.ref.href, row.why) for row in top.rows] == [
        (1, "I-3", "/openings/widgets/ideas/I-3", "It is the only one."),
        (2, "I-4", "/openings/widgets/ideas/I-4", "It is the only one."),
        (3, "I-5", "/openings/widgets/ideas/I-5", "It is the only one."),
    ]
    assert top.all == view.Part(
        "all 6 ideas, each with its reason in full, its next check and its cost", "/openings/widgets/ideas"
    )
    after = page.next[-1]
    assert (after.label, after.whose, after.head) == (
        "After that", "claude", "The ideas, from the top of the list below.",
    )  # fmt: skip
    assert after.subs == (
        "When work comes back to this opening, Claude starts with I-3 “Idea 3”, unless you change the order.",
    )
    # Nothing else is in hand without a text on its way out: the ideas are what is next.
    alone = view.summary(some_work(ideas=wider(), texts=())).next
    assert [one.label for one in alone] == ["Next"]


def test_the_order_named_on_the_summary_is_the_owners_once_they_moved_a_row() -> None:
    desk, held = ADesk(), wider()
    offer = ideas_view.offer(some_work(ideas=held), "idea:widgets/I-5", "above:I-4")
    assert offer is not None
    desk.keep(requests.press(offer))
    page = view.summary(some_work(ideas=held, sheet=desk.shown))
    assert page.top is not None and [row.ref.number for row in page.top.rows] == ["I-3", "I-5", "I-4"]
    assert page.kept == 1  # the move is about this opening, and it is not sent yet


def test_only_the_first_three_of_many_are_named_and_in_a_text_none_is_to_work_on() -> None:
    page = view.summary(some_work(ideas=hundreds(), texts=()))
    assert page.top is not None and page.top.of == "the first 3 of 12" and len(page.top.rows) == 3
    assert page.top.rows[0].why == "It is the only one."
    text_only = view.summary(some_work())
    assert text_only.top is None and [one.label for one in text_only.next] == ["Claude, now"]
