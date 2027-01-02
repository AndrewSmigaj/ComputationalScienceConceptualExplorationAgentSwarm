"""Guards: the Ideas page. The order, the counts against the record, the owner's word on top, hundreds."""

from __future__ import annotations

from suite.domain import ideas as rules
from suite.domain.ideas import Domain, Frame, Idea, Ideas, MadeBy
from suite.views import ideas as view
from suite.views import requests
from suite.views.ideas import Query
from suite.views.opening import Work
from tests.opening import some_work
from tests.project import IDEAS
from tests.support import A_DOMAIN, A_REASON, ADesk, an_idea, put_aside, ranked, some_ideas

WEATHER = Domain(name="weather", short="Wx", given_as="weather and its fronts")
FILTERED = "Did not pass the filter"


def more(number: int, **changes: object) -> Idea:
    fields: dict[str, object] = {
        "id": f"I-{number}",
        "title": f"Idea {number}",
        "made_by": MadeBy(run=1, step=number),
        "statement": f"Statement {number}.",
        "status": "idea only",
        "evidence": (),
    }
    return an_idea(**(fields | changes))


def wider(below: int = 0) -> Ideas:
    """The made-up opening's two ideas, which its text rests on, and four that nothing is written for:
    three kept, the last `below` of them below the line, and one set aside."""
    first, second = IDEAS.ideas
    third = more(3)
    fourth = more(4, frames=(Frame(picture="our own earlier count"),), status="by hand")
    fifth = more(
        5, frames=(Frame(domain="clockwork", picture="a spring"), Frame(domain="weather", picture="a front"))
    )
    kept = ranked(first, second, third, fourth, fifth, below=below)
    return some_ideas(*kept, put_aside(more(6)), opening="widgets", domains=(A_DOMAIN, WEATHER))


def ids(rows: tuple[view.Row, ...]) -> list[str]:
    return [row.ref.number for row in rows]


def shown(work: Work, query: Query | None = None) -> view.IdeasPage:
    page = view.ideas(work, query)
    assert page is not None
    return page


def ask(desk: ADesk, work: Work, idea: str, what: str) -> str:
    """The owner presses what a row offers; the entry it is kept as."""
    offer = view.offer(work, view.place("widgets", idea), what)
    assert offer is not None
    return desk.keep(requests.press(offer)).id


def test_the_candidates_to_work_on_come_in_order_and_one_in_a_text_is_not_ranked() -> None:
    page = shown(some_work(ideas=wider()))
    assert [(row.ref.number, row.place) for row in page.work] == [("I-3", 1), ("I-4", 2), ("I-5", 3)]
    assert page.work_head == "Candidates to work on · 3" and page.line is None and page.below is None
    assert ids(page.done) == ["I-1", "I-2"] and {row.place for row in page.done} == {0}
    assert [(row.text, row.text_stands) for row in page.done] == [
        ("The answer on gears", "text approved · not ready")
    ] * 2
    assert [(group.reason, ids(group.listed.rows)) for group in page.aside] == [(A_REASON, ["I-6"])]
    assert page.aside_flat and page.aside_total == 1
    first = page.work[0]
    assert (first.ref.href, first.ref.name) == ("/openings/widgets/ideas/I-3", "Idea 3")
    assert (first.cost, first.cost_words, first.stage.word) == ("none", "nothing to do", "not worked on")
    assert first.came.words == "run 1 · step 3" and [tag.tag for tag in first.came.tags] == ["Clock"]
    # Where a picture came from: our own earlier work is no domain; two domains are both named, once each.
    assert [(tag.tag, tag.earlier) for tag in page.work[1].came.tags] == [("Earlier", True)]
    assert [tag.name for tag in page.work[2].came.tags] == ["Clockwork", "Weather"]


def test_the_counts_narrow_from_the_ideas_found_to_those_in_a_text_and_match_the_record() -> None:
    work = some_work(ideas=wider())
    page = shown(work)
    assert [(box.big, box.label, box.small) for box in page.boxes] == [
        ("6", "ideas found", "by 6 steps of run 1"),
        ("5", "kept after filtering", "1 set aside, each with its reason"),
        # Two of the five are in the text, and the list under the figures counts the three to work on: the
        # figure says the split itself (a critic met "6 candidates" over "Candidates · 5", 2027-01-02).
        ("5", "candidates", "3 to work on · 2 in a text"),
        ("2", "worked into a statement", "something that can be checked"),
        ("2", "in a text", "the text that waits"),
    ]
    assert [box.href.removeprefix("/openings/widgets/") for box in page.boxes] == [
        "ideas", "ideas#aside", "ideas#candidates", "statements", "text",
    ]  # fmt: skip
    record = work.claim_set.ideas
    assert record is not None
    assert len(page.work) + len(page.done) == len(rules.candidates(record))
    assert len(page.work) + len(page.done) + page.aside_total == len(record.ideas)
    assert page.lead.startswith("6 ideas from run 1, each made by one step of the search.")
    assert page.under.startswith("No line is drawn: with 6 ideas")


def test_a_row_the_owner_moved_stands_at_its_new_place_and_says_so_until_it_is_carried_out() -> None:
    desk, held = ADesk(), wider()
    entry = ask(desk, some_work(ideas=held), "I-4", "above:I-3")
    work = some_work(ideas=held, sheet=desk.shown)
    page = shown(work)
    assert [(row.ref.number, row.place) for row in page.work] == [("I-4", 1), ("I-3", 2), ("I-5", 3)]
    moved = page.work[0].yours
    assert moved is not None and (moved.words, moved.state, moved.entry, moved.stop) == (
        "moved by you", "not sent", entry, False,
    )  # fmt: skip
    assert [row.yours for row in page.work[1:]] == [None, None]
    assert work.claim_set.ideas == held  # the record is not written from a page
    desk.send()
    sent = shown(some_work(ideas=held, sheet=desk.shown)).work[0].yours
    assert sent is not None and sent.state.startswith("sent ")
    # Once Claude has answered it, the page shows the record again: the move is in it, or it was not made.
    desk.read()
    desk.answer(entry, "Done: it is first now.")
    assert ids(shown(some_work(ideas=held, sheet=desk.shown)).work) == ["I-3", "I-4", "I-5"]


def test_a_move_taken_back_moves_nothing_and_a_word_that_no_longer_fits_the_record_is_passed_over() -> None:
    desk, held = ADesk(), wider()
    entry = ask(desk, some_work(ideas=held), "I-5", "above:I-4")
    desk.take_back(entry)
    assert ids(shown(some_work(ideas=held, sheet=desk.shown)).work) == ["I-3", "I-4", "I-5"]
    # One that Claude had read stays on the desk as taken back, so that Claude is told; it moves nothing.
    read = ask(desk, some_work(ideas=held), "I-5", "above:I-4")
    desk.send()
    desk.read()
    assert ids(shown(some_work(ideas=held, sheet=desk.shown)).work) == ["I-3", "I-5", "I-4"]
    desk.take_back(read)
    assert [one.entry.id for one in desk.shown] == [read]
    assert ids(shown(some_work(ideas=held, sheet=desk.shown)).work) == ["I-3", "I-4", "I-5"]
    # A move kept while I-4 was a candidate: with I-4 below the line now, it names a row on the other side.
    ask(desk, some_work(ideas=held), "I-3", "beneath:I-4")
    page = shown(some_work(ideas=wider(below=2), sheet=desk.shown))
    assert ids(page.work) == ["I-3"] and page.work[0].yours is None


def test_a_new_move_of_an_idea_takes_the_place_of_one_claude_has_not_been_shown() -> None:
    desk, held = ADesk(), wider()
    first = ask(desk, some_work(ideas=held), "I-5", "above:I-4")
    work = some_work(ideas=held, sheet=desk.shown)
    assert (
        view.gives_way(work, "I-5", "above:I-3") == (first,)
        and view.gives_way(work, "I-4", "above:I-5") == ()
    )
    assert view.gives_way(work, "I-5", "below") == ()  # across the line is no move in the order
    desk.send()
    desk.read()
    assert view.gives_way(some_work(ideas=held, sheet=desk.shown), "I-5", "above:I-3") == ()


def test_a_request_across_the_line_gives_way_to_no_move_and_no_move_takes_its_place() -> None:
    desk, held = ADesk(), wider(below=2)
    up = ask(desk, some_work(ideas=held), "I-4", "candidate")
    work = some_work(ideas=held, sheet=desk.shown)
    assert ids(shown(work).work) == ["I-3", "I-4"]
    assert view.gives_way(work, "I-4", "above:I-3") == ()  # the move rests on it: it stays
    moved = ask(desk, work, "I-4", "above:I-3")
    both = some_work(ideas=held, sheet=desk.shown)
    assert ids(shown(both).work) == ["I-4", "I-3"] and view.gives_way(both, "I-4", "beneath:I-3") == (moved,)
    assert not view.moves_nothing(both, up) and not view.moves_nothing(both, moved)


def test_a_row_moved_back_to_where_it_stood_moves_nothing() -> None:
    desk, held = ADesk(), wider()
    down = ask(desk, some_work(ideas=held), "I-3", "beneath:I-4")
    work = some_work(ideas=held, sheet=desk.shown)
    assert ids(shown(work).work) == ["I-4", "I-3", "I-5"] and not view.moves_nothing(work, down)
    # Shown so, I-3 can be moved above I-4 again. That move takes the first one's place, and with the
    # first gone it asks for what the record already has.
    offer = view.offer(work, "idea:widgets/I-3", "above:I-4")
    assert offer is not None and view.gives_way(work, "I-3", "above:I-4") == (down,)
    desk.take_back(down)
    same = desk.keep(requests.press(offer))
    assert view.moves_nothing(some_work(ideas=held, sheet=desk.shown), same.id)


def test_an_idea_brought_back_is_the_last_candidate_to_work_on() -> None:
    desk, held = ADesk(), wider()
    page = shown(some_work(ideas=held))
    (back,) = page.aside[0].listed.rows[0].presses
    assert (back.label, back.what, back.about) == ("Bring back", "candidate", "idea:widgets/I-6")
    ask(desk, some_work(ideas=held), "I-6", "candidate")
    again = shown(some_work(ideas=held, sheet=desk.shown))
    assert [(row.ref.number, row.place) for row in again.work][-1] == ("I-6", 4)
    assert again.aside == () and again.aside_total == 0 and again.work[-1].yours is not None
    assert again.boxes[1].small == "none set aside"


def test_a_row_offers_a_move_next_to_the_rows_beside_it_and_nothing_else() -> None:
    work = some_work(ideas=wider())
    page = shown(work)
    offered = [[(press.label, press.what) for press in row.presses] for row in page.work]
    assert offered == [
        [("▼", "beneath:I-4")],
        [("▲", "above:I-3"), ("▼", "beneath:I-5")],
        [("▲", "above:I-4")],
    ]
    assert page.work[1].presses[0].says == "Move it above “Idea 3”"
    assert all(row.presses == () for row in page.done)
    for idea, what in (
        ("I-3", "above:I-5"),  # not the row beside it
        ("I-3", "above:I-4"),  # the row beneath it
        ("I-1", "beneath:I-2"),  # in a text: not ranked
        ("I-3", "candidate"),  # a candidate already
        ("I-6", "below"),  # set aside
        ("I-9", "candidate"),  # no such idea
        ("I-3", "delete"),
    ):
        assert view.offer(work, view.place("widgets", idea), what) is None
    assert view.offer(work, "idea:gears/I-4", "above:I-3") is None  # another opening's idea
    offer = view.offer(work, "idea:widgets/I-4", "above:I-3")
    assert offer is not None and (offer.about.id, offer.what.id) == ("idea:widgets/I-4", "above:I-3")
    assert offer.about.words == "I-4 “Idea 4” of “Gears”" and offer.what.words == "Move it above “Idea 3”"


def test_with_a_line_the_ideas_below_it_are_listed_apart_and_the_line_is_the_owners_to_move() -> None:
    desk, held = ADesk(), wider(below=2)
    page = shown(some_work(ideas=held))
    assert page.work_head == "Candidates to work on · 1" and ids(page.work) == ["I-3"] and page.under == ""
    assert page.boxes[2].small == "1 to work on · 2 in a text"
    assert page.below is not None
    assert [(row.ref.number, row.place) for row in page.below.rows] == [("I-4", 2), ("I-5", 3)]
    assert [press.label for row in page.below.rows for press in row.presses] == ["Make it a candidate"] * 2
    assert page.boxes[2].big == "3"
    line = page.line
    assert line is not None and line.up is not None and line.down is not None
    assert (line.up.label, line.up.about, line.up.what) == ("Move the line up", "idea:widgets/I-3", "below")
    assert (line.down.label, line.down.about, line.down.what) == (
        "Move the line down", "idea:widgets/I-4", "candidate",
    )  # fmt: skip
    ask(desk, some_work(ideas=held), "I-4", "candidate")
    moved = shown(some_work(ideas=held, sheet=desk.shown))
    assert moved.below is not None
    assert ids(moved.work) == ["I-3", "I-4"] and ids(moved.below.rows) == ["I-5"]


def test_an_idea_the_owner_stopped_stands_with_those_set_aside_from_the_press() -> None:
    desk, held = ADesk(), wider()
    stop = desk.keep(view.stop_press(some_work(ideas=held), "I-3", " Not worth the time. "))
    assert stop.sent == stop.kept and stop.guards is None  # in force from the press; it holds back no post
    work = some_work(ideas=held, sheet=desk.shown)
    page = shown(work)
    assert ids(page.work) == ["I-4", "I-5"] and page.aside_total == 2
    assert [(group.reason, ids(group.listed.rows)) for group in page.aside] == [
        (A_REASON, ["I-6"]),
        (view.STOPPED, ["I-3"]),
    ]
    row = page.aside[1].listed.rows[0]
    assert row.why == "Not worth the time." and row.presses == ()
    assert row.yours is not None and (row.yours.words, row.yours.stop) == ("stopped by you", True)
    assert row.yours.reason == "Not worth the time." and row.yours.state.startswith("in force since ")
    held_stop = view.stopped(work, "I-3")
    assert held_stop is not None and held_stop.entry.id == stop.id and view.stopped(work, "I-4") is None
    assert work.claim_set.ideas == held  # the record is not written from a page
    # Lifted, the idea stands where the record has it.
    desk.take_back(stop.id)
    lifted = some_work(ideas=held, sheet=desk.shown)
    assert ids(shown(lifted).work) == ["I-3", "I-4", "I-5"] and view.stopped(lifted, "I-3") is None


def test_a_stop_with_no_reason_says_that_none_was_given() -> None:
    desk, held = ADesk(), wider()
    desk.keep(view.stop_press(some_work(ideas=held), "I-3", ""))
    row = shown(some_work(ideas=held, sheet=desk.shown)).aside[1].listed.rows[0]
    assert row.why == view.NO_REASON


def test_a_filter_narrows_every_list_and_a_filtered_list_offers_no_move() -> None:
    work = some_work(ideas=wider())
    by_domain = shown(work, Query(domain="weather"))
    assert ids(by_domain.work) == ["I-5"] and by_domain.done == () and by_domain.aside == ()
    assert by_domain.filtered and by_domain.found == "1 of 6 ideas" and by_domain.work[0].presses == ()
    assert [(one.value, one.label, one.on) for one in by_domain.domains] == [
        ("", "all", False),
        ("clockwork", "Clockwork", False),
        ("weather", "Weather", True),
        ("earlier", "Our earlier work", False),
    ]
    assert ids(shown(work, Query(domain="earlier")).work) == ["I-4"]
    by_stage = shown(work, Query(stage="in a text"))
    assert by_stage.work == () and ids(by_stage.done) == ["I-1", "I-2"] and by_stage.found == "2 of 6 ideas"
    assert [one.value for one in by_stage.stages] == ["", "not worked on", "no statement yet", "in a text"]
    assert ids(shown(work, Query(search="statement 6")).aside[0].listed.rows) == ["I-6"]
    assert ids(shown(work, Query(search="  COUNT gears ")).done) == ["I-1"]
    # What names nothing lets everything through, and is no filter.
    loose = shown(work, Query(domain="astrology", stage="finished"))
    assert not loose.filtered and ids(loose.work) == ["I-3", "I-4", "I-5"] and loose.work[1].presses


def test_pages_started_without_the_owners_desk_offer_no_press() -> None:
    page = shown(some_work(ideas=wider(below=2), sheet=None))
    rows = [*page.work, *(page.below.rows if page.below else ()), *page.aside[0].listed.rows]
    assert len(rows) == 4 and all(row.presses == () for row in rows) and not page.desk
    assert page.line is not None and page.line.up is None and page.line.down is None


def test_an_opening_with_no_record_of_ideas_has_no_page_of_them() -> None:
    work = some_work(ideas=None)
    assert view.ideas(work) is None and view.attempts(work) is None and view.in_short(work) is None
    assert view.offer(work, "idea:widgets/I-1", "candidate") is None


def hundreds() -> Ideas:
    """Three hundred made-up ideas: 12 candidates, 55 kept below the line, 233 set aside under 3 reasons."""
    kept = ranked(*(more(n) for n in range(1, 68)), below=55)
    reasons = (A_REASON, FILTERED, "Said twice")
    gone = tuple(put_aside(more(n), reasons[n % 3], f"Reason {n}.") for n in range(68, 301))
    return some_ideas(*kept, *gone, opening="widgets", reasons=reasons)


def test_three_hundred_ideas_keep_the_candidates_on_top_and_group_the_rest_by_reason() -> None:
    work = some_work(ideas=hundreds(), texts=())
    page = shown(work)
    assert [row.place for row in page.work] == list(range(1, 13)) and ids(page.work)[0] == "I-1"
    assert page.work_head == "Candidates · 12" and page.line is not None
    assert page.boxes[2].small == "above the line; the line is yours to move"  # none is in a text here
    assert [(box.big, box.label) for box in page.boxes[:3]] == [
        ("300", "ideas found"), ("67", "kept after filtering"), ("12", "candidates"),
    ]  # fmt: skip
    assert page.boxes[1].small == "233 set aside, each with its reason"
    below = page.below
    assert below is not None and (below.total, len(below.rows)) == (55, 25)
    assert [row.place for row in below.rows[:2]] == [13, 14]
    assert (below.more, below.more_words, below.show, below.anchor) == (
        (("below", "50"),),
        "30 more below the line",
        "Show 25 more",
        "below",
    )
    assert not page.aside_flat and page.aside_total == 233
    assert [(group.reason, group.listed.total, len(group.listed.rows)) for group in page.aside] == [
        (A_REASON, 78, 25), (FILTERED, 77, 25), ("Said twice", 78, 25),
    ]  # fmt: skip
    assert page.aside[1].listed.more == (("aside1", "50"),) and page.aside[1].anchor == "aside-1"
    assert (page.aside[1].listed.more_words, page.aside[1].listed.show) == (
        "52 more under this reason",
        "Show 25 more",
    )
    # Asked for more, a list shows more, and the address it then offers keeps what the others show.
    further = shown(work, Query(shown={"below": 50, "aside1": 100}))
    assert further.below is not None and len(further.below.rows) == 50
    assert further.below.more == (("below", "75"), ("aside1", "100")) and (
        further.below.more_words,
        further.below.show,
    ) == ("5 more below the line", "Show 5 more")
    assert [len(group.listed.rows) for group in further.aside] == [25, 77, 25]
    assert further.aside[1].listed.more == ()
    # Every idea is in exactly one list.
    everything = shown(work, Query(shown={"below": 300, "aside0": 300, "aside1": 300, "aside2": 300}))
    assert everything.below is not None
    listed = [*ids(everything.work), *ids(everything.below.rows)]
    listed += [number for group in everything.aside for number in ids(group.listed.rows)]
    assert len(listed) == len(set(listed)) == 300


def test_the_attempts_put_each_kept_idea_under_the_furthest_stage_it_reached() -> None:
    work = some_work(ideas=wider())
    board = view.attempts(work)
    assert board is not None
    assert [(lane.name, [card.ref.number for card in lane.cards]) for lane in board.lanes] == [
        ("No statement yet", ["I-3", "I-4", "I-5"]),
        ("Written as a statement", []),
        ("A check passes", []),
        ("Looked at", []),
        ("In a text", ["I-1", "I-2"]),
        ("On the hub", []),
    ]
    assert [card.foot for card in board.lanes[0].cards] == [
        "ranked 1 of 3 · 0 looks · not worked on",
        "ranked 2 of 3 · 0 looks",
        "ranked 3 of 3 · 0 looks · not worked on",
    ]
    in_text = board.lanes[4].cards
    assert [card.foot for card in in_text] == [
        "in a text, not ranked · 1 look",
        "in a text, not ranked · 2 looks",
    ]
    assert [(chip.ref.number, chip.trust.word) for chip in in_text[0].statements] == [("C1", "checked")]
    assert [(card.ref.number, card.foot) for card in board.aside] == [("I-6", "It led nowhere.")]
    assert board.aside_total == 1 and [link.label for link in board.views if link.on] == ["Attempts"]
    assert "Nothing is on the hub yet" in board.reading and "“The answer on gears”" in board.reading
    by_domain = view.attempts(work, "weather")
    assert by_domain is not None and by_domain.aside == ()
    assert [[card.ref.number for card in lane.cards] for lane in by_domain.lanes if lane.cards] == [["I-5"]]
    below = view.attempts(some_work(ideas=wider(below=2)))
    assert below is not None
    assert [card.foot for card in below.lanes[0].cards] == [
        "ranked 1 of 1 · 0 looks · not worked on",
        "kept below the line · 0 looks",
        "kept below the line · 0 looks · not worked on",
    ]


def test_the_ideas_in_short_are_what_another_page_says_of_them() -> None:
    short = view.in_short(some_work(ideas=wider(below=1)))
    assert short is not None and (short.total, short.runs) == (6, "run 1")
    assert short.split == "2 to work on · 2 in the text · 1 below the line · 1 set aside"
    assert ids(short.work) == ["I-3", "I-4"] and short.href == "/openings/widgets/ideas"
    only = view.in_short(some_work())
    assert only is not None and only.split == "0 to work on · 2 in the text" and only.work == ()
