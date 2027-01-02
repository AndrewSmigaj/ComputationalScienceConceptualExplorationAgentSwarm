"""Guards: a step of the search on the other pages. An idea's origin, the two filters, Summary's lines."""

from __future__ import annotations

from dataclasses import replace

from suite.domain.explorations import OPENING
from suite.views import exploration as view
from suite.views import idea as idea_view
from suite.views import ideas as ideas_view
from suite.views import search as said
from suite.views import summary as summary_view
from suite.views.exploration import Building
from suite.views.ideas import FROM_OPENING, Query
from suite.views.search import OUR_OWN
from suite.views.summary import DONE, NOW, Stage
from tests.opening import some_work
from tests.search import COLLIDE, IN_HAND, PUSH, SWAP, TURN, a_run, going, gone_on, searched, searched_work
from tests.support import ADesk, put_aside, ranked
from tests.views.test_exploration import keep


def test_an_idea_says_where_its_step_started_and_the_chain_that_made_it() -> None:
    work = searched_work()
    first, second, third, fourth = (said.came(work, idea) for idea in searched().ideas)
    assert (first.words, first.start) == ("step 1", None) and first.chain is not None
    assert [link.name for link in first.chain.links] == ["Two Pictures", "Turn It Over"]
    assert (third.words, third.start) == ("step 3", work.idea_ref("I-2"))
    assert second.chain is not None and second.chain.links[0].unwritten
    assert fourth.chain is not None and fourth.chain.on == (OUR_OWN,)
    assert fourth.href == "/openings/widgets/exploration#step-1-4"
    assert fourth.in_log == "step 4 of run 1, in the log"


def test_an_idea_of_a_run_with_no_record_says_its_step_and_where_it_borrowed_from() -> None:
    work = searched_work(explorations=(), told={})
    third, fourth = (said.came(work, idea) for idea in searched().ideas[2:])
    assert (third.words, third.chain, third.href) == ("run 1 · step 3", None, "")
    assert [tag.name for tag in third.tags] == ["Weather"] and fourth.tags == (OUR_OWN,)


def test_a_step_is_said_in_one_line_and_labelled_with_its_run_when_there_are_two() -> None:
    work = searched_work()
    name = work.idea_ref("I-2").name
    assert said.step_line(work, OPENING, (COLLIDE,), ("clockwork", "weather")) == (
        "From the opening: Two Pictures (clockwork × weather)"
    )
    assert said.step_line(work, "I-2", (TURN, PUSH), ()) == f"From I-2 {name}: Turn It Over, then Small Push"
    assert said.chain_words(work, (COLLIDE, SWAP), (), earlier=True) == (
        "Two Pictures (our earlier work), then Swap The Roles"
    )
    assert said.chain_words(work, ("CEO-L9-99",), ()) == "CEO-L9-99"  # a technique no record names
    (one,) = [each for each in work.search if each.step.n == 3]
    assert said.label(work, one) == "step 3"
    second = a_run(run=2, steps=(), going=False)
    assert said.label(searched_work(explorations=(a_run(), second)), one) == "run 1 · step 3"
    assert said.began(work, "I-2") == "1 step started from it" and said.began(work, "I-1") == ""
    assert said.start_href(work, "I-2") == "/openings/widgets/exploration?start=I-2#build"


def test_the_ideas_are_narrowed_by_where_their_step_started_and_by_a_technique_of_its_chain() -> None:
    work = searched_work()
    page = ideas_view.ideas(work)
    assert page is not None
    assert [(one.value, one.label) for one in page.starts] == [
        ("", "anywhere"),
        (FROM_OPENING, "the opening"),
        ("I-2", f"I-2 {work.idea_ref('I-2').name}"),
        ("I-3", f"I-3 {work.idea_ref('I-3').name}"),
    ]
    assert [(one.value, one.label) for one in page.techniques] == [
        ("", "any"),
        (TURN, "Turn It Over"),
        (PUSH, "Small Push"),
        (SWAP, "Swap The Roles"),
        (COLLIDE, "Two Pictures"),
    ]

    def found(start: str = "", technique: str = "") -> list[str]:
        narrowed = ideas_view.ideas(work, Query(start=start, technique=technique))
        assert narrowed is not None and narrowed.filtered
        return [row.ref.number for row in (*narrowed.work, *narrowed.done)]

    assert found(start=FROM_OPENING) == ["I-1", "I-2"] and found(start="I-2") == ["I-3"]
    # A frame collision that is Claude's reading of the step counts as a technique of its chain.
    assert found(technique=COLLIDE) == ["I-1", "I-2", "I-3"] and found(technique=PUSH) == ["I-4"]
    assert found(start=FROM_OPENING, technique=SWAP) == ["I-2"]
    # A start or a technique the search does not have narrows nothing.
    wide = ideas_view.ideas(work, Query(start="I-9", technique="CEO-L9-99"))
    assert wide is not None and not wide.filtered and len(wide.work) + len(wide.done) == 4


def test_without_a_record_of_the_run_the_two_filters_are_not_offered() -> None:
    page = ideas_view.ideas(searched_work(explorations=(), told={}), Query(start=FROM_OPENING))
    assert page is not None and page.starts == () and page.techniques == () and not page.filtered


def test_an_idea_set_aside_is_still_a_place_to_start_from() -> None:
    ideas = searched()
    kept = ranked(ideas.ideas[0], *ideas.ideas[2:])
    held = ideas.model_copy(update={"ideas": (*kept, put_aside(ideas.ideas[1]))})
    page = ideas_view.ideas(searched_work(ideas=held))
    assert page is not None
    (row,) = [row for group in page.aside for row in group.listed.rows]
    assert (row.ref.number, row.began) == ("I-2", "1 step started from it")
    assert row.start_href == "/openings/widgets/exploration?start=I-2#build"
    plain = ideas_view.ideas(searched_work(ideas=held, explorations=(), told={}))
    assert plain is not None
    (bare,) = [row for group in plain.aside for row in group.listed.rows]
    assert (bare.began, bare.start_href) == ("", "")


def test_how_the_filter_works_is_shown_as_proposed_once_the_ideas_set_aside_are_grouped_by_reason() -> None:
    few = ideas_view.ideas(searched_work())
    assert few is not None and few.how_filtered == ()
    work = gone_on(50)
    record = work.claim_set.ideas
    assert record is not None
    # Thirty ideas are set aside: three that a step started from, and twenty-seven that none did.
    gone = {"I-2", "I-5", "I-10", *(f"I-{n}" for n in range(12, 55) if n % 5 not in (0, 1))}
    assert len(gone) == 30
    kept = ranked(*(one for one in record.ideas if one.id not in gone), below=20)
    aside = tuple(put_aside(one) for one in record.ideas if one.id in gone)
    held = work.claim_set.model_copy(update={"ideas": record.model_copy(update={"ideas": (*kept, *aside)})})
    page = ideas_view.ideas(replace(work, claim_set=held))
    assert page is not None and not page.aside_flat
    assert [name for name, _ in page.how_filtered] == [
        "Who sets an idea aside",
        "What is kept",
        "A known technique is a result",
        "Yours",
        "Still a place to start",
    ]
    assert page.how_filtered[-1][1] == (
        "An idea set aside can start a step. "
        "3 steps of the search started from an idea that is now set aside."
    )


def test_the_page_of_an_idea_leads_to_its_step_in_the_log() -> None:
    page = idea_view.idea(searched_work(), "I-3")
    assert page is not None and page.came.in_log == "step 3 of run 1, in the log"
    assert page.came.href == "/openings/widgets/exploration#step-1-3"


def test_summary_says_how_far_the_search_went_and_offers_what_is_tried_next() -> None:
    work = searched_work()
    page = summary_view.summary(work)
    assert page.stages[2] == Stage(DONE, "Explored", "2 domains, 4 steps")
    mine, after = page.next
    assert (mine.label, mine.whose, mine.head) == (
        "Yours, any time",
        "you",
        "What is tried next in the search",
    )
    assert mine.href == "/openings/widgets/exploration#tried-next"
    assert mine.subs == ("Nobody is asking now, and nothing runs until you choose.", "")
    assert (after.label, after.after) == ("Next", "Nothing is running on them now.")
    # An opening whose run has no record says its run as before, and offers no question on it.
    bare = summary_view.summary(searched_work(explorations=(), told={}))
    assert bare.stages[2] == Stage(DONE, "Explored", "run 1")
    assert [one.label for one in bare.next] == ["Next"] and bare.next[0].href == ""
    assert not summary_view.summary(some_work(ideas=None, texts=())).next


def test_summary_says_when_a_run_is_going_and_how_many_steps_the_owner_chose() -> None:
    desk = ADesk()
    work = searched_work(run=going(IN_HAND), sheet=desk.shown)
    keep(desk, view.add_step(work, Building(chain=(TURN,))))
    page = summary_view.summary(searched_work(run=going(IN_HAND), sheet=desk.shown))
    assert page.stages[2] == Stage(NOW, "Explored", "2 domains, 5 steps")
    mine, after = page.next
    assert mine.subs == (summary_view.A_RUN_GOES, "You chose 1 step of your own.")
    assert summary_view.A_RUN_GOES == "A run is going: it can be paused or stopped on that page."
    assert after.after == "Run 1 of the search is going."
