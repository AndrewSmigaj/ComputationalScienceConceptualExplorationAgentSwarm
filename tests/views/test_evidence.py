"""Guards: the Evidence page. How each check stands, what can be asked of Claude, and the sources opened."""

from __future__ import annotations

from suite.domain.checks import Outcome
from suite.domain.desk import Kind, Named
from suite.views import evidence as view
from suite.views import requests
from suite.views.evidence import Tile
from suite.views.opening import BAD, OK, WAITS, Mark
from tests.opening import some_work
from tests.project import COUNT
from tests.support import ADesk, a_result, a_verdict
from tests.texts import PASSES

STALE = {"count": PASSES["count"].model_copy(update={"changed": ("count.py",)})}
FAILS = {
    "count": PASSES["count"].model_copy(
        update={"last": a_result(check="count", verdict=a_verdict(outcome=Outcome.FAILED, seconds=75.0))}
    )
}


def test_each_check_is_a_row_with_its_name_what_it_settles_and_the_statements_it_supports() -> None:
    page = view.evidence(some_work())
    (check,) = page.checks
    assert (check.id, check.name, check.kind, check.earlier) == (
        "count",
        "The gears, counted",
        "script",
        False,
    )
    assert check.settles == "Counts the gears of the widget of size 3."
    assert [(ref.number, ref.ringed) for ref in check.supports] == [("C1", True)]
    assert (check.mark, check.last, check.took) == (Mark(OK, "pass"), "2 Jan, 12:00", "2 s")
    # Every check passes and is up to date: that is said once, above the rows.
    assert page.same == "the result is “pass”, and the check is up to date."
    assert page.tiles == (
        Tile("1 of 1", "checks pass"),
        Tile("all", "up to date", "a check goes out of date when a file it read changes"),
        Tile("2 s", "to run them all again", "by their last runs"),
        Tile("1", "sources opened", "nothing in a text is cited from memory"),
    )


def test_a_check_that_fails_is_out_of_date_or_never_ran_says_so_in_its_row() -> None:
    stale = view.evidence(some_work(standings=STALE))
    assert stale.checks[0].mark == Mark(WAITS, "out of date") and stale.same == ""
    assert [(tile.big, tile.label) for tile in stale.tiles[:2]] == [
        ("1 of 1", "checks pass"),
        ("0 of 1", "up to date"),
    ]
    failing = view.evidence(some_work(standings=FAILS))
    assert failing.checks[0].mark == Mark(BAD, "fails") and failing.checks[0].took == "1 min"
    assert failing.tiles[0] == Tile("0 of 1", "checks pass") and failing.same == ""
    never = view.evidence(some_work(standings={}))
    assert (never.checks[0].mark, never.checks[0].last, never.checks[0].took) == (
        Mark(WAITS, "never run"),
        "",
        "",
    )
    assert never.tiles[2] == Tile(
        "0 s", "to run them all again", "by their last runs; 1 never ran and is not counted"
    )


def test_a_name_written_for_a_check_as_it_was_declared_before_is_marked() -> None:
    slower = COUNT.model_copy(update={"seconds": 99})
    page = view.evidence(some_work(checks=(slower,)))
    assert (page.checks[0].name, page.checks[0].earlier) == ("The gears, counted", True)
    assert view.evidence(some_work(readings=None)).checks[0].name == "count"


def test_the_owner_can_ask_for_all_checks_and_for_the_stale_ones_only_when_there_are_some() -> None:
    stale_only, every = view.evidence(some_work()).offers
    assert (stale_only.label, stale_only.off, stale_only.then) == ("Run what is out of date", True, "")
    assert stale_only.says.startswith("Nothing is out of date, so there is nothing to run.")
    assert (every.label, every.off, every.about, every.what) == (
        "Run all again",
        False,
        "checks:widgets",
        "run-all",
    )
    assert every.says == "About 2 s on this computer. Claude starts it at its next turn; no model is asked."
    stale_only, _ = view.evidence(some_work(standings=STALE)).offers
    assert not stale_only.off and stale_only.says.startswith(
        "1 check is not up to date. About 2 s by their last"
    )
    # A check that fails is up to date: nothing it read has changed. So the tile and the offer count it the
    # same way, and the offer does not claim a run that would leave it out (a critic met "all up to date"
    # beside "1 check is not up to date", 2027-01-02).
    failing = view.evidence(some_work(standings=FAILS))
    assert failing.tiles[1].big == "all" and failing.offers[0].off
    assert failing.offers[0].says.startswith("Nothing is out of date, so there is nothing to run.")
    # An opening without checks offers neither, and pages without a desk can keep no request.
    assert [one.off for one in view.evidence(some_work(claims=(), checks=(), texts=())).offers] == [
        True,
        True,
    ]
    assert [one.off for one in view.evidence(some_work(sheet=None)).offers] == [True, True]
    assert view.about_checks("widgets", "Gears") == Named(id="checks:widgets", words="The checks of “Gears”")


def test_a_request_shows_how_it_stands_until_claude_has_answered_it() -> None:
    desk = ADesk()
    _, offer = view.offers(some_work())
    press = requests.press(offer)
    assert (press.kind, press.about.id, press.what and press.what.id) == (
        Kind.REQUEST,
        "checks:widgets",
        "run-all",
    )
    kept = desk.keep(press)

    def shown() -> requests.Asked:
        return view.evidence(some_work(sheet=desk.shown)).offers[1]

    assert (shown().entry, shown().state) == (kept.id, "not sent")
    desk.send()
    assert shown().state.startswith("sent ") and shown().entry == kept.id
    desk.read()
    assert shown().state.startswith("read by Claude ")
    desk.answer(kept.id, "All 1 pass.")
    # Answered, it is done: the press is offered again, with what Claude said last time.
    assert (shown().entry, shown().state, shown().reply) == ("", "", "All 1 pass.")
    # The other offer was never asked for.
    assert view.evidence(some_work(sheet=desk.shown)).offers[0].entry == ""


def test_a_request_taken_back_is_no_longer_in_play() -> None:
    desk = ADesk()
    kept = desk.keep(requests.press(view.offers(some_work())[1]))
    desk.take_back(kept.id)
    assert view.evidence(some_work(sheet=desk.shown)).offers[1].entry == ""


def test_each_opened_source_says_when_it_was_read_and_which_statements_rest_on_it() -> None:
    (source,) = view.evidence(some_work()).sources
    assert (source.id, source.read_on, source.passages, source.kept) == ("author-1990", "2 Jan", 1, True)
    assert source.work == "B. Author, 'Gears of Widgets' (1990), Journal of Mechanisms 3"
    assert [(ref.number, ref.name) for ref in source.rests] == [("C3", "The bound in the handbook")]
    bare = view.evidence(some_work(claims=(), checks=(), references=(), texts=()))
    assert (bare.checks, bare.sources, bare.same) == ((), (), "")
    assert bare.tiles == (
        Tile("0", "checks", "this opening declares none"),
        Tile("0", "sources opened", "nothing in a text is cited from memory"),
    )
