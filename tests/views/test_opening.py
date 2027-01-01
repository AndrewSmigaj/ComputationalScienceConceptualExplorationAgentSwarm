"""Guards: what every page of an opening says alike. Statement names, marks, the trust bar, who looked."""

from __future__ import annotations

import pytest

from suite.domain.asking import Role
from suite.domain.checks import Outcome, Standing
from suite.domain.claims import Covers, Evidence, Kind
from suite.domain.readings import Plain
from suite.domain.trust import Attack, Freshness, InAWord
from suite.views import opening as view
from suite.views.opening import BAD, DIM, OK, PLAIN, WAITS, Mark, Ref, Segment
from tests.opening import CITED, POINTED, some_work
from tests.project import COUNT, COUNTED
from tests.support import a_result, a_verdict


def test_a_statement_goes_by_claudes_short_name_and_by_its_records_title_where_none_is_written() -> None:
    work = some_work()
    assert work.ref("C1") == Ref(
        "C1", "Three gears at size 3", "/openings/widgets/statements/C1", ringed=True
    )
    # No line is written for C3, and the text does not rest on it.
    assert work.ref("C3") == Ref("C3", "The bound in the handbook", "/openings/widgets/statements/C3")
    assert work.line(CITED) is None
    # A number that names no statement leads nowhere.
    assert work.ref("C9") == Ref("C9", "", "")
    assert some_work(texts=()).ref("C1").ringed is False
    assert some_work(readings=None).name_of(COUNTED) == "The gear count"


def test_a_check_goes_by_claudes_name_and_by_the_suites_own_where_none_is_written() -> None:
    assert some_work().check_name(COUNT) == Plain(name="The gears, counted")
    assert some_work(readings=None).check_name(COUNT) == Plain(name="count")
    slower = COUNT.model_copy(update={"seconds": 99})
    assert some_work().check_name(slower) == Plain(name="The gears, counted", earlier=True)


def test_who_looked_is_the_models_title_and_its_role_read_from_the_log_of_questions() -> None:
    work = some_work()
    assert work.who(POINTED, Role.CRITIC) == "Large 1, as a critic"
    assert work.asked_words(POINTED) == "2 Jan, 12:00"
    # A look whose question the log does not hold is still shown, without a name or a time.
    assert work.who("no-such-run", Role.COLLEAGUE) == "another model, as a colleague"
    assert work.asked("no-such-run") is None and work.asked_words("no-such-run") == ""


def test_the_bar_has_a_segment_for_each_word_that_occurs_strongest_first() -> None:
    work = some_work()
    drawn = view.bar(list(work.trusts.values()))
    assert drawn.segments == (
        Segment("checked", "checked", 1, 0),
        Segment("by hand", "hand", 1, 1),
        Segment("cited", "cited", 1, 2),
    )
    assert (drawn.total, drawn.says) == (3, "1 checked, 1 by hand, 1 cited")
    assert view.bar([]).segments == () and view.bar([]).total == 0
    twice = view.bar([work.trusts["C2"], work.trusts["C1"], work.trusts["C2"]])
    assert [(one.word, one.count, one.start) for one in twice.segments] == [
        ("checked", 1, 0),
        ("by hand", 2, 1),
    ]


def part(kind: Kind, covers: Covers, **more: object) -> Evidence:
    what = "" if covers is Covers.WHOLE else "some of it"
    check = "count" if kind in (Kind.LEAN, Kind.SCRIPT) else ""
    return Evidence(kind=kind, covers=covers, what=what, check=check, **more)


@pytest.mark.parametrize(
    ("evidence", "word", "says"),
    [
        (
            (
                part(Kind.LEAN, Covers.PART),
                part(Kind.SCRIPT, Covers.PART),
                part(Kind.SCRIPT, Covers.INSTANCES),
            ),
            InAWord.PARTLY,
            (("By machine:", "Lean for a part; a script for a part and instances."),),
        ),
        (
            (part(Kind.SCRIPT, Covers.INSTANCES), part(Kind.BY_HAND, Covers.WHOLE)),
            InAWord.PARTLY,
            (("By machine:", "a script for instances."), ("By hand:", "the whole statement.")),
        ),
        (
            (part(Kind.LEAN, Covers.WHOLE),),
            InAWord.CHECKED,
            (("By machine:", "Lean for the whole statement."),),
        ),
        (
            CITED.evidence,
            InAWord.CITED,
            (("Cited:", "what 1 opened source says; nothing of our own stands behind it."),),
        ),
        (
            CITED.evidence * 2,
            InAWord.CITED,
            (("Cited:", "what 2 opened sources say; nothing of our own stands behind it."),),
        ),
        ((), InAWord.IDEA, (("Nothing holds it yet:", "it is an idea."),)),
    ],
)
def test_what_holds_a_statement_is_said_in_a_line(
    evidence: tuple[Evidence, ...], word: InAWord, says: tuple[tuple[str, str], ...]
) -> None:
    assert view.holds(evidence, word) == says


def test_every_state_of_looking_of_freshness_and_of_a_check_has_its_mark() -> None:
    work = some_work()
    trust = work.trusts["C1"]
    looked = {at: view.looked(trust.model_copy(update={"attack": at})) for at in Attack}
    assert {at: mark.kind for at, mark in looked.items()} == {
        Attack.UNTESTED: PLAIN,
        Attack.EARLIER: WAITS,
        Attack.IN_PART: PLAIN,
        Attack.NOTHING_OPEN: PLAIN,
        Attack.OPEN: BAD,
        Attack.REFUTED: BAD,
    }
    fresh = {at: view.fresh(trust.model_copy(update={"freshness": at})) for at in Freshness}
    assert {at: mark.kind for at, mark in fresh.items()} == {
        Freshness.NOTHING: DIM,
        Freshness.FRESH: OK,
        Freshness.STALE: WAITS,
        Freshness.NEVER_RUN: WAITS,
        Freshness.COULD_NOT_RUN: BAD,
        Freshness.FAILS: BAD,
    }
    assert len({mark.words for mark in (*looked.values(), *fresh.values())}) == len(Attack) + len(Freshness)


@pytest.mark.parametrize(
    ("standing", "mark", "last"),
    [
        (None, Mark(WAITS, "never run"), ""),
        (Standing(check="count"), Mark(WAITS, "never run"), ""),
        (Standing(check="count", last=a_result(check="count")), Mark(OK, "pass"), "2 Jan, 12:00"),
        (
            Standing(check="count", last=a_result(check="count"), changed=("count.py",)),
            Mark(WAITS, "out of date"),
            "2 Jan, 12:00",
        ),
        (
            Standing(check="count", last=a_result(check="count", verdict=a_verdict(outcome=Outcome.FAILED))),
            Mark(BAD, "fails"),
            "2 Jan, 12:00",
        ),
        (
            Standing(
                check="count", last=a_result(check="count", verdict=a_verdict(outcome=Outcome.COULD_NOT_RUN))
            ),
            Mark(BAD, "could not run"),
            "2 Jan, 12:00",
        ),
    ],
)
def test_a_check_stands_by_its_last_result_unless_a_file_it_read_has_changed(
    standing: Standing | None, mark: Mark, last: str
) -> None:
    assert view.check_mark(standing) == mark
    assert view.last_run(standing) == last


def test_whether_a_statement_is_known_is_said_in_the_pages_words() -> None:
    work = some_work()
    assert view.known(work.trusts["C1"]) == "not looked up yet"
    assert view.known(work.trusts["C2"]) == "not found in the sources opened"
    assert view.known(work.trusts["C3"]) == "known, with the source opened"
    part_only = work.trusts["C3"].model_copy(update={"known": "known, with the source opened (a part only)"})
    assert view.known(part_only) == "a part of it: known, with the source opened"
