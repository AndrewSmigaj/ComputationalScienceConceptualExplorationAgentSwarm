"""Guards: the Feedback page. Every point a look raised with what became of it, the open ones first."""

from __future__ import annotations

from suite.domain.reviews import State
from suite.views import feedback as view
from suite.views import notes
from suite.views.evidence import Tile
from suite.views.opening import BAD, OK, Mark
from suite.views.text import Brief
from tests.opening import ANSWERED, REVIEWS, STILL_OPEN, some_work
from tests.support import ADesk
from tests.texts import a_text


def test_every_point_raised_on_a_statement_is_a_row_with_what_became_of_it_the_open_ones_first() -> None:
    page = view.feedback(some_work())
    still, answered = page.raised
    assert (still.ref.number, still.who) == ("C2", "Small 1, as a colleague")
    assert still.when == "2 Jan, 12:15 · of an earlier wording"
    assert still.point.point == Brief("The bound is not tight for size 1.", "")
    assert (still.point.mark, still.point.answer) == (Mark(BAD, "open"), None)
    assert (answered.who, answered.when) == ("Large 1, as a critic", "2 Jan, 12:00")
    assert answered.point.point == Brief(
        "step 2: A part can be added without a gear.", "Then the count is off by one."
    )
    assert answered.point.mark == Mark(OK, "answered")
    assert answered.point.answer == Brief(
        "It cannot: a part is defined with its gear.", "The definition is in step 1."
    )
    assert page.raised_aside == "2 points; 1 still open" and page.same == ""
    assert [(tile.big, tile.label, tile.small) for tile in page.tiles[:2]] == [
        (
            "3",
            "looks at statements",
            "2 by a critic, who sees only the statement; 1 by a colleague, who saw the log too",
        ),
        ("2", "points those looks raised", "1 still open"),
    ]


def test_when_every_point_is_answered_that_is_said_once_above_the_rows() -> None:
    page = view.feedback(some_work(reviews=REVIEWS[:2]))
    assert [row.point.mark for row in page.raised] == [Mark(OK, "answered")]
    assert page.same == "the point is answered; what became of it is in the last column."
    assert page.raised_aside == "1 point; every one is answered"
    assert page.tiles[1] == Tile("1", "points those looks raised", "every one is answered")
    upheld = STILL_OPEN.model_copy(update={"state": State.UPHELD, "answer": "It is right: size 1 has none."})
    stands = REVIEWS[2].model_copy(update={"objections": (upheld, ANSWERED)})
    page = view.feedback(some_work(reviews=(stands,)))
    assert [row.point.mark for row in page.raised] == [Mark(BAD, "stands against it"), Mark(OK, "answered")]
    assert page.raised_aside == "2 points; 1 still open"


def test_the_looks_that_found_nothing_are_counted_by_statement() -> None:
    page = view.feedback(some_work())
    (quiet,) = page.quiet
    assert (quiet.ref.number, quiet.looks, quiet.latest) == ("C1", 1, "2 Jan, 11:59")
    assert page.quiet_aside == "1 look, every one by a critic. Open to see which statements they were."
    twice = view.feedback(
        some_work(reviews=(REVIEWS[0], REVIEWS[0].model_copy(update={"run": "not-in-the-log"})))
    )
    assert [(one.looks, one.latest) for one in twice.quiet] == [(2, "2 Jan, 11:59")]


def test_the_texts_points_are_shown_in_part_and_lead_to_the_rest_on_the_texts_page() -> None:
    page = view.feedback(some_work())
    assert [row.point.first for row in page.text_points] == [
        "The bound is stated and not derived.",
        "What a size is goes unsaid.",
    ]
    assert page.text_more == "" and page.text_href == "/openings/widgets/text#points"
    assert page.text_aside.startswith("2 looks by another model raised 2 points")
    assert page.tiles[2] == Tile("2", "points on the text", "from the looks at the text on its way out")
    points = a_text().points
    many = tuple(points[0].model_copy(update={"n": n}) for n in range(1, 8))
    long = view.feedback(some_work(texts=(a_text(points=many),)))
    assert len(long.text_points) == view.FIRST_ON_TEXT == 4
    assert long.text_more == "3 more, each in full, on the text’s page"


def test_what_the_colleagues_of_a_round_suggested_is_listed_with_what_was_not_taken_first() -> None:
    (held,) = view.feedback(some_work()).rounds
    assert held.title == "Colleague round “round-1”: what they suggested"
    assert held.aside == (
        "3 suggestions by Small 1 and Large 1, who were shown the log and the ideas. "
        "The 1 that Claude did not take comes first."
    )
    assert [(row.who, row.which, row.taken, row.not_taken, row.new) for row in held.rows] == [
        ("Large 1", "weak place 1 of 1", "not taken", True, "new"),
        ("Small 1", "something to try 1 of 2", "taken", False, "new"),
        ("Small 1", "something to try 2 of 2", "taken", False, "already in the log"),
    ]
    assert held.rows[1].answer == Brief("Tried.", "It holds.")
    assert view.feedback(some_work()).tiles[3] == Tile(
        "3", "suggestions by colleagues", "2 taken, 1 not; their agreement never raises trust"
    )


def test_the_owners_own_note_on_the_opening_is_left_on_this_page() -> None:
    page = view.feedback(some_work())
    assert page.yours is not None
    assert (page.yours.id, page.yours.label) == ("page:widgets/feedback", "✎ Add a note about this opening")
    desk = ADesk()
    desk.keep(notes.press(notes.of_tab("widgets", "Gears", "feedback", "Feedback"), "Good so far."))
    noted = view.feedback(some_work(sheet=desk.shown)).yours
    assert noted is not None and [one.words for one in noted.kept] == ["Good so far."]
    assert view.feedback(some_work(sheet=None)).yours is None


def test_an_opening_nobody_has_looked_at_says_so_in_every_part() -> None:
    page = view.feedback(some_work(claims=(), checks=(), reviews=(), rounds=(), texts=(), references=()))
    assert (page.raised, page.quiet, page.rounds, page.text_points) == ((), (), (), ())
    assert (page.raised_aside, page.quiet_aside, page.text_aside) == ("none so far", "none so far", "")
    assert page.hub == "Nothing yet: no text of this opening is posted."
    assert [(tile.big, tile.small) for tile in page.tiles] == [
        ("0", "0 by a critic, who sees only the statement; 0 by a colleague, who saw the log too"),
        ("0", "none so far"),
        ("0", "no text is on its way out"),
        ("0", "no colleague was asked"),
        ("0", "nothing is posted yet"),
    ]
    assert [anchor for anchor, _ in page.jumps] == ["on-statements", "on-text", "colleagues", "hub", "yours"]
