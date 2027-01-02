"""Guards: the Exploration page. The tree against the run, what is untried, the question, a built step."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import replace

import pytest

from suite.domain import desk as desk_rules
from suite.domain.desk import Kind
from suite.domain.explorations import NO_COLLISION, OPENING, Link, Step
from suite.domain.ideas import Domain, Where
from suite.views import exploration as view
from suite.views import for_you, untried
from suite.views.exploration import Building, ExplorationPage, Node
from suite.views.opening import Work
from suite.views.search import OUR_OWN
from tests.opening import some_work
from tests.search import (
    COLLIDE,
    DRIFT,
    IN_HAND,
    PUSH,
    STEPS,
    SWAP,
    TOLD,
    TURN,
    a_run,
    going,
    gone_on,
    searched,
    searched_work,
)
from tests.support import ADesk, put_aside

TIDES = Domain(name="tides", short="Tide", given_as="the tides")
WEATHER_ALONE = "From the opening: Two Pictures (weather)"


def shown(work: Work, asked: Building | None = None) -> ExplorationPage:
    page = view.exploration(work, asked)
    assert page is not None
    return page


def flat(nodes: Sequence[Node]) -> list[Node]:
    return [each for node in nodes for each in (node, *flat(node.under))]


def keep(desk: ADesk, change: tuple[Sequence[str], desk_rules.Press | None]) -> None:
    """Do to the desk what a press on the page does: what gives way is taken back, what is new is kept."""
    gone, press = change
    for entry in gone:
        desk.take_back(entry)
    if press is not None:
        desk.keep(press)


def test_an_opening_with_no_run_recorded_has_no_exploration_to_show() -> None:
    assert view.exploration(some_work()) is None


# ---------- the tree ----------


def test_the_tree_holds_every_step_of_the_run_once_under_the_place_it_started_from() -> None:
    tree = shown(searched_work()).tree
    assert [node.label for node in tree.nodes] == ["step 1", "step 2"]
    second = tree.nodes[1]
    assert [node.label for node in second.under] == ["step 3"]
    assert [node.label for node in second.under[0].under] == ["step 4"] and not tree.nodes[0].under
    assert [node.anchor for node in flat(tree.nodes)] == [f"tree-1-{n}" for n in (1, 2, 3, 4)]
    assert [made.ref.number for node in flat(tree.nodes) for made in node.made] == [
        "I-1",
        "I-2",
        "I-3",
        "I-4",
    ]
    assert tree.aside == "4 steps: 2 from the opening, 2 from an idea already found"
    assert tree.began == "2 steps started here"
    assert [node.made[0].began for node in flat(tree.nodes)] == [
        "",
        "1 step started here",
        "1 step started here",
        "",
    ]


def test_a_search_small_enough_to_read_whole_is_not_folded_and_names_no_place_to_start_next() -> None:
    page = shown(searched_work())
    assert not page.tree.folded and not page.tree.more and page.tree.holds == "" and page.where is None
    assert all(node.open and node.holds == "" and not node.more for node in flat(page.tree.nodes))
    assert not page.untried.more_starts


def test_a_large_search_is_drawn_folded_with_the_branches_that_lead_to_candidates_first() -> None:
    page = shown(gone_on(50))
    tree = page.tree
    assert tree.folded and tree.aside == view.FOLDED
    # The figure of the furthest line names its first three ideas and counts the rest.
    assert (page.figures[0].big, page.figures[0].small) == (
        "4 deep",
        "the opening → I-2 → I-3 → I-5 → 1 idea more",
    )
    assert tree.holds == "54 ideas under it · 5 candidates"
    # From the opening: the branch with most candidates under it, then the one that made a candidate,
    # then the others in the order of their steps; six are drawn and the rest fold together.
    assert [node.label for node in tree.nodes] == [f"step {n}" for n in (2, 1, 7, 8, 9, 12)]
    assert len(tree.more) == 26 and tree.more_says == "+ 26 more steps from the opening, folded"
    second, third = tree.nodes[0], tree.nodes[0].under[0]
    assert (second.holds, second.open) == ("22 ideas under it · 3 candidates", True)
    assert (third.label, third.holds, third.open) == ("step 3", "21 ideas under it · 2 candidates", False)
    assert [node.label for node in third.under] == [f"step {n}" for n in (5, 4, 10, 15, 20, 25)]
    assert [node.label for node in third.more] == [f"step {n}" for n in (30, 35, 40, 45, 50)]
    assert third.more_says == "+ 5 more steps from here, folded"
    assert third.under[0].holds == "1 idea under it · 1 candidate"
    assert third.under[2].holds == "1 idea under it · no candidate" and tree.nodes[1].holds == ""


def test_no_step_of_a_folded_tree_is_lost_or_drawn_twice() -> None:
    def every(nodes: Sequence[Node]) -> list[str]:
        return [label for node in nodes for label in (node.label, *every(node.under), *every(node.more))]

    tree = shown(gone_on(50)).tree
    assert sorted(every((*tree.nodes, *tree.more))) == sorted(f"step {n}" for n in range(1, 55))


def test_a_large_search_names_the_candidates_no_step_started_from_best_first() -> None:
    where = shown(gone_on(50)).where
    assert where is not None
    assert [(row.place, row.ref.number) for row in where.rows] == [(1, "I-1"), (2, "I-4"), (3, "I-6")]
    assert where.rows[2].came.words == "step 6" and dict(where.rows[2].start)["start"] == "I-6"
    assert where.says.endswith("42 ideas never started a step, and an idea set aside can still start one.")


def test_a_candidate_the_owner_moved_below_the_line_is_no_place_to_start_next() -> None:
    work = gone_on(50)
    ideas = work.claim_set.ideas
    assert ideas is not None
    first = ideas.ideas[0]
    lowered = first.model_copy(update={"stands": first.stands.model_copy(update={"where": Where.BELOW})})
    held = work.claim_set.model_copy(
        update={"ideas": ideas.model_copy(update={"ideas": (lowered, *ideas.ideas[1:])})}
    )
    where = shown(replace(work, claim_set=held)).where
    assert where is not None and [row.ref.number for row in where.rows] == ["I-4", "I-6"]


def test_a_collision_many_steps_tried_names_the_first_four_and_folds_the_rest() -> None:
    steps = tuple(
        Step(n=n, chain=(Link(technique=COLLIDE),), domains=("weather",), made=()) for n in range(5, 11)
    )
    cell = shown(searched_work(run=a_run(steps=(*STEPS, *steps)))).untried.rows[1].cells[1]
    assert [tried.anchor for tried in cell.tried] == [f"tree-1-{n}" for n in (5, 6, 7, 8)]
    assert [tried.anchor for tried in cell.more] == ["tree-1-9", "tree-1-10"]
    assert cell.more_says == "+ 2 more steps tried it"
    alone = shown(searched_work()).untried.rows[0].cells[0]
    assert len(alone.tried) == 1 and not alone.more and alone.more_says == ""


def test_many_starting_points_show_the_first_dozen_and_fold_the_rest() -> None:
    few, many = shown(gone_on(50)).untried, shown(gone_on(60)).untried
    assert len(few.starts) == 12 and not few.more_starts
    assert (len(many.starts), len(many.more_starts)) == (12, 2)
    assert many.more_starts_says == "+ 2 more starting points, folded"


def test_a_step_is_drawn_as_its_chain_with_the_domains_inside_the_frame_collision() -> None:
    first, second, third, fourth = flat(shown(searched_work()).tree.nodes)
    assert [(link.name, link.collide, link.unwritten) for link in first.chain.links] == [
        ("Two Pictures", True, False),
        ("Turn It Over", False, False),
    ]
    assert [tag.name for tag in first.chain.links[0].tags] == ["Clockwork"] and not first.chain.on
    # The frame collision of step 2 is one the log does not write: it is marked, and the tree explains it.
    assert second.chain.links[0].unwritten and shown(searched_work()).tree.unwritten
    assert [tag.name for tag in second.chain.links[0].tags] == ["Clockwork", "Weather"]
    assert [tag.name for tag in third.chain.links[0].tags] == ["Weather"]
    # Step 4 borrowed from our own earlier work without a frame collision: it stands beside the chain.
    assert [link.name for link in fourth.chain.links] == ["Small Push"] and fourth.chain.on == (OUR_OWN,)
    written = a_run(steps=(STEPS[0],))
    assert not shown(searched_work(run=written)).tree.unwritten


def test_a_start_in_the_tree_leads_to_the_builder_and_keeps_what_is_built() -> None:
    asked = Building(chain=(COLLIDE, TURN), domains=("weather",))
    tree = shown(searched_work(), asked).tree
    carried = (("technique", COLLIDE), ("technique", TURN), ("domain", "weather"))
    assert tree.start == carried
    assert tree.nodes[1].made[0].start == (("start", "I-2"), *carried)


# ---------- the figures ----------


def test_the_four_figures_count_the_run_and_none_is_a_share_of_a_whole() -> None:
    page = shown(searched_work())
    assert [(tile.big, tile.small) for tile in page.figures] == [
        ("3 deep", "the opening → I-2 → I-3 → I-4"),
        ("2 of 4", "2 have never been started from"),
        ("2 of 3", "not tried: weather"),
        ("4 of 5", "the rest are listed under “What is untried”"),
    ]
    assert [(line.label, line.counts) for line in page.runs] == [
        ("Run 1 · 2 Jan", "4 steps · 4 ideas · no other model took part")
    ]
    assert "None of these is a share of the whole search" in page.not_a_share
    assert [box.big for box in page.boxes][:2] == ["4", "4"]


def test_without_the_manual_the_techniques_used_are_counted_and_the_page_says_so() -> None:
    page = shown(replace(searched_work(), techniques=()))
    assert (page.figures[3].big, page.figures[3].small) == ("4", "your manual could not be read")
    assert page.builder.trouble == view.NO_MANUAL
    # The names then come from the record of ideas; a technique it does not name goes by its code.
    assert [pick.label for level in page.builder.levels for pick in level.picks] == [
        "Turn It Over",
        "Small Push",
        "Swap The Roles",
        "Two Pictures",
    ]


# ---------- what is untried ----------


def test_the_collisions_of_the_records_domains_from_the_opening_are_tried_or_offered() -> None:
    page = shown(searched_work())
    rows = page.untried.rows
    assert (
        [row.tag.name for row in rows] == ["Clockwork", "Weather"] == [tag.name for tag in page.untried.tags]
    )
    alone, pair = rows[0].cells
    assert alone.label == untried.ALONE and not pair.label
    assert [(one.ref.number if one.ref else "", one.words) for one in alone.tried] == [
        ("I-1", "step 1 · then Turn It Over")
    ]
    assert [(one.ref.number if one.ref else "", one.words, one.anchor) for one in pair.tried] == [
        ("I-2", "step 2 · then Swap The Roles", "tree-1-2")
    ]
    blank, open_ = rows[1].cells
    assert blank.blank and not open_.tried and not open_.chosen
    assert open_.line == WEATHER_ALONE
    assert open_.step == (
        ("opening", "widgets"),
        ("start", OPENING),
        ("technique", COLLIDE),
        ("domain", "weather"),
    )
    assert page.untried.collisions_aside == "2 of 3 tried; press + to choose one that is not"


def test_a_domain_added_to_the_record_adds_its_collisions_as_untried() -> None:
    ideas = searched()
    wider = ideas.model_copy(update={"domains": (*ideas.domains, TIDES)})
    page = shown(searched_work(ideas=wider))
    cells = [cell for row in page.untried.rows for cell in row.cells if not cell.blank]
    assert len(cells) == 6 and [cell.line for cell in cells if not cell.tried] == [
        "From the opening: Two Pictures (clockwork × tides)",
        WEATHER_ALONE,
        "From the opening: Two Pictures (weather × tides)",
        "From the opening: Two Pictures (tides)",
    ]
    assert page.figures[2].big == "2 of 6"


def test_the_ideas_that_steps_started_from_are_listed_with_what_was_collided_from_each() -> None:
    found = shown(searched_work()).untried
    assert [(row.ref.number, row.tried, row.open) for row in found.starts] == [
        ("I-2", "weather (I-3)", "2 of 3"),
        ("I-3", "none", "3 of 3"),
    ]
    assert found.starts[0].start == (("start", "I-2"),)
    assert (found.never, found.never_open) == ("2 ideas", "all 3, from each")
    # A collision whose step is still in hand has made no idea yet, and says that where the ideas would
    # stand: a critic met "aerodynamics ()" with nothing between the brackets (2027-01-02).
    step = Step(n=5, start="I-3", chain=(Link(technique=COLLIDE),), domains=("weather",), in_hand=True)
    in_hand = shown(searched_work(run=going(step))).untried.starts
    assert [(row.ref.number, row.tried) for row in in_hand] == [
        ("I-2", "weather (I-3)"),
        ("I-3", "weather (step 5, in hand)"),
    ]


def test_the_techniques_stand_by_the_levels_of_the_manual_with_those_not_used_named() -> None:
    found = shown(searched_work()).untried
    assert [(level.level, [row.name for row in level.rows], level.unused) for level in found.levels] == [
        ("L1", ["Turn It Over", "Small Push"], ()),
        ("L2", ["Swap The Roles"], ()),
        ("L3", ["Two Pictures"], ("Slow Drift",)),
    ]
    assert [level.says for level in found.levels] == [
        "The first level",
        "The second level",
        "The third level",
    ]
    collide = found.levels[2].rows[0]
    assert (collide.steps, collide.unwritten) == (3, "1 of them not written in the log †")
    assert collide.chained == "Swap The Roles, Turn It Over"
    assert [ref.number for ref, _ in collide.made] == ["I-1", "I-2", "I-3"]
    push = found.levels[0].rows[1]
    assert (push.steps, push.unwritten, push.chained) == (1, "", "alone")
    assert found.techniques_aside == "4 of 5 used in a chain; the rest are named under each level"


def test_each_run_is_told_step_by_step_in_the_words_of_its_log() -> None:
    (log,) = shown(searched_work()).untried.logs
    assert (log.title, log.aside) == ("Run 1, step by step", "4 steps, as the opening’s log has them")
    assert [(row.n, row.told, row.anchor) for row in log.rows] == [
        (n, TOLD[n], f"step-1-{n}") for n in (1, 2, 3, 4)
    ]
    assert [ref.number for row in log.rows for ref in row.made] == ["I-1", "I-2", "I-3", "I-4"]
    # A step in hand is not in the log yet, and a run may name no log at all.
    (now,) = shown(searched_work(run=going(IN_HAND))).untried.logs
    assert now.rows[4].in_hand and now.rows[4].told.startswith("In hand: Slow Drift.")
    assert now.rows[0].told == TOLD[1] and now.aside == "5 steps, no log is named for this run"
    (bare,) = shown(searched_work(told={})).untried.logs
    assert {row.told for row in bare.rows} == {untried.NOT_TOLD}


# ---------- the question ----------


def test_the_question_offers_the_untried_collision_first_and_gives_each_choice_its_cost_in_steps() -> None:
    work = searched_work()
    ask = view.question(work)
    assert ask.id == "tried-next-widgets" == view.ask_id("widgets")
    assert [(one.id, one.cost) for one in ask.options] == [
        (view.UNTRIED, "1 step"),
        (view.MY_STEPS, "1 step each"),
        (view.DEEPER, "4 steps"),
        (view.NEW_DOMAIN, "3 steps to begin with"),
        (view.NOTHING, "no steps"),
    ]
    assert ask.pick == view.UNTRIED and ask.options[0].label == "Set weather against the opening itself"
    assert "It becomes step 5 of run 1" in ask.options[0].effect
    assert "4 ideas in 4 steps: 2 started from the opening and 2 from an idea already found" in ask.about
    card = shown(work).card
    assert [choice.cost for choice in card.choices] == [one.cost for one in ask.options]
    assert [choice.pick for choice in card.choices] == [True, False, False, False, False]


def test_with_several_collisions_untried_they_are_one_choice_that_names_each() -> None:
    ideas = searched()
    ask = view.question(searched_work(ideas=ideas.model_copy(update={"domains": (*ideas.domains, TIDES)})))
    first = ask.options[0]
    assert (first.id, first.cost) == (view.UNTRIED, "4 steps")
    assert first.label == "The 4 collisions of your domains not tried from the opening"
    # Each domain alone first, then each pair: the order the collisions are counted in.
    assert "weather; tides; clockwork × tides; weather × tides" in first.effect
    pair = view.question(searched_work(run=a_run(steps=(STEPS[0],)))).options[0]
    assert pair.label == "The 2 collisions of your domains not tried from the opening"


def test_with_every_collision_tried_claude_would_go_deeper_and_with_no_idea_left_would_rest() -> None:
    fifth = Step(n=5, chain=(Link(technique=COLLIDE),), domains=("weather",))
    tried = a_run(steps=(*STEPS, fifth))
    ask = view.question(searched_work(run=tried))
    assert [one.id for one in ask.options] == [view.MY_STEPS, view.DEEPER, view.NEW_DOMAIN, view.NOTHING]
    assert ask.pick == view.DEEPER and "every collision of your domains has been tried" in ask.why.lower()
    ideas = searched()
    gone = ideas.model_copy(update={"ideas": tuple(put_aside(one) for one in ideas.ideas)})
    rest = view.question(searched_work(run=tried, ideas=gone))
    assert [one.id for one in rest.options] == [view.MY_STEPS, view.NEW_DOMAIN, view.NOTHING]
    assert rest.pick == view.NOTHING


# ---------- a step as far as it is built ----------


def test_an_address_is_understood_as_far_as_the_records_know_what_it_names() -> None:
    work = searched_work()
    asked = Building(
        start="I-9", chain=(TURN, "CEO-L9-99", TURN, COLLIDE), domains=("tides", "weather", "weather")
    )
    assert view.understood(work, asked) == Building(chain=(TURN, COLLIDE), domains=("weather",))
    # A domain comes in with the frame collision: without it in the chain the address's domains are dropped.
    assert view.understood(work, Building(start="I-2", chain=(TURN,), domains=("weather",))) == Building(
        start="I-2", chain=(TURN,)
    )
    assert view.understood(work, Building(chain=(COLLIDE,), domains=("weather", "clockwork"))).domains == (
        "weather",
        "clockwork",
    )


def test_the_builder_with_nothing_chosen_offers_every_technique_and_no_domain() -> None:
    builder = shown(searched_work()).builder
    assert [(level.name, [pick.label for pick in level.picks]) for level in builder.levels] == [
        ("L1", ["Turn It Over", "Small Push"]),
        ("L2", ["Swap The Roles"]),
        ("L3", ["Two Pictures", "Slow Drift"]),
    ]
    # Each level with what the manual calls it.
    assert [level.says for level in builder.levels] == [
        "The first level",
        "The second level",
        "The third level",
    ]
    assert not builder.full
    assert not builder.whole and builder.line == view.NOTHING_BUILT and not builder.domains
    assert (
        builder.need == "A domain comes in with Two Pictures: choose it under 2 and your domains appear here."
    )
    assert [option.value for option in builder.starts] == [OPENING, "I-1", "I-2", "I-3", "I-4"]
    assert builder.starts[0].on and builder.starts[0].label == "The opening"
    collide = builder.levels[2].picks[0]
    assert collide.collision and not collide.on and collide.query == (("technique", COLLIDE),)


def test_each_press_in_the_builder_is_an_address_that_adds_the_thing_or_takes_it_out() -> None:
    work = searched_work()
    asked = Building(start="I-2", chain=(COLLIDE, TURN), domains=("weather",))
    builder = shown(work, asked).builder
    picks = {pick.label: pick for level in builder.levels for pick in level.picks}
    assert (picks["Two Pictures"].order, picks["Turn It Over"].order, picks["Small Push"].order) == (1, 2, 0)
    start = ("start", "I-2")
    assert picks["Small Push"].query == (
        start,
        ("technique", COLLIDE),
        ("technique", TURN),
        ("technique", PUSH),
        ("domain", "weather"),
    )
    assert picks["Turn It Over"].query == (start, ("technique", COLLIDE), ("domain", "weather"))
    # Taking the frame collision out takes its domains out with it.
    assert picks["Two Pictures"].query == (start, ("technique", TURN))
    clockwork, weather = builder.domains
    assert (weather.on, clockwork.on, weather.off, clockwork.off) == (True, False, False, False)
    assert clockwork.query[-2:] == (("domain", "weather"), ("domain", "clockwork"))
    assert weather.query == (start, ("technique", COLLIDE), ("technique", TURN))
    assert builder.carried == (("technique", COLLIDE), ("technique", TURN), ("domain", "weather"))
    assert [option.value for option in builder.starts if option.on] == ["I-2"]
    name = work.idea_ref("I-2").name
    assert builder.whole and builder.line == f"From I-2 {name}: Two Pictures (weather), then Turn It Over"
    assert builder.step == (
        ("opening", "widgets"),
        ("start", "I-2"),
        ("technique", COLLIDE),
        ("technique", TURN),
        ("domain", "weather"),
    )


def test_a_third_domain_cannot_be_added_to_a_collision_of_two() -> None:
    ideas = searched()
    work = searched_work(ideas=ideas.model_copy(update={"domains": (*ideas.domains, TIDES)}))
    asked = Building(chain=(COLLIDE,), domains=("clockwork", "weather"))
    builder = shown(work, asked).builder
    picks = {pick.label: pick for pick in builder.domains}
    assert picks["Tides"].off and not picks["Clockwork"].off and picks["Clockwork"].on
    # And the page says why in words, not only to a pointer resting on the grey domain.
    assert builder.full == view.TWO_AT_MOST
    assert not shown(work, Building(chain=(COLLIDE,), domains=("clockwork",))).builder.full


def test_a_step_that_was_taken_already_says_which_step_it_was_and_can_still_be_chosen() -> None:
    work = searched_work()
    builder = shown(work, Building(chain=(TURN, COLLIDE), domains=("clockwork",))).builder
    assert builder.whole and builder.was.startswith("This was step 1, which made I-1")
    assert "A step can be tried again" in builder.was
    assert not shown(work, Building(chain=(TURN,))).builder.was


# ---------- a built step reaches the desk ----------


def test_a_built_step_reaches_the_desk_as_a_line_of_the_owners_answer() -> None:
    desk = ADesk()
    asked = Building(start="I-2", chain=(COLLIDE, TURN), domains=("weather",))
    work = searched_work(sheet=desk.shown)
    gone, press = view.add_step(work, asked)
    line = shown(work, asked).builder.line
    assert gone == () and press is not None and press.kind is Kind.ANSWER
    assert press.about.id == "question:tried-next-widgets"
    assert press.what is not None and (press.what.id, press.what.words) == (
        view.MY_STEPS,
        "Steps of my choice",
    )
    assert press.items == (line,)
    keep(desk, (gone, press))
    work = searched_work(sheet=desk.shown)
    page = shown(work, asked)
    assert view.chosen(work) == (line,) == page.choosing.steps and page.builder.added
    assert page.choosing.state == "not sent" and page.unsent == 1
    mine = next(choice for choice in page.card.choices if choice.value == view.MY_STEPS)
    assert mine.on and not mine.off and page.card.items == (line,)
    # It is one answer to one question: a second step joins the first, and nothing else is kept.
    keep(desk, view.add_step(work, Building(chain=(COLLIDE,), domains=("weather",))))
    work = searched_work(sheet=desk.shown)
    assert view.chosen(work) == (line, WEATHER_ALONE)
    kept = [one for one in desk.shown if one.stands is not desk_rules.Stands.TAKEN_BACK]
    assert [one.entry.items for one in kept] == [(line, WEATHER_ALONE)]
    assert shown(work).untried.rows[1].cells[1].chosen


@pytest.mark.parametrize(
    ("asked", "says"),
    [
        (Building(chain=(TURN,), domains=("weather",)), NO_COLLISION),
        (Building(), "A step needs at least one technique."),
        (Building(chain=("CEO-L9-99",)), "This is not a step the page offers."),
        (Building(start="I-9", chain=(TURN,)), "This is not a step the page offers."),
        (Building(chain=(COLLIDE,), domains=("tides",)), "This is not a step the page offers."),
        (Building(chain=(TURN, TURN)), "This is not a step the page offers."),
        (Building(chain=(COLLIDE,), domains=("weather", "weather")), "A step names each domain once."),
    ],
)
def test_a_step_the_records_do_not_allow_is_refused_and_nothing_is_kept(asked: Building, says: str) -> None:
    with pytest.raises(view.NotDone, match=says):
        view.add_step(searched_work(sheet=()), asked)


def test_a_step_is_chosen_once_and_needs_a_desk_and_a_search() -> None:
    desk = ADesk()
    asked = Building(chain=(COLLIDE,), domains=("weather",))
    keep(desk, view.add_step(searched_work(sheet=desk.shown), asked))
    with pytest.raises(view.NotDone, match="This step is chosen already."):
        view.add_step(searched_work(sheet=desk.shown), asked)
    with pytest.raises(view.NotDone, match="no search to add a step to"):
        view.add_step(searched_work(sheet=None), asked)
    with pytest.raises(view.NotDone, match="no search to add a step to"):
        view.add_step(some_work(), asked)


def test_a_step_is_taken_out_again_and_with_the_last_one_the_answer_goes() -> None:
    desk = ADesk()
    first, second = Building(chain=(COLLIDE,), domains=("weather",)), Building(start="I-4", chain=(DRIFT,))
    keep(desk, view.add_step(searched_work(sheet=desk.shown), first))
    keep(desk, view.add_step(searched_work(sheet=desk.shown), second))
    work = searched_work(sheet=desk.shown)
    drift = view.chosen(work)[1]
    keep(desk, view.remove_step(work, WEATHER_ALONE))
    work = searched_work(sheet=desk.shown)
    assert view.chosen(work) == (drift,)
    with pytest.raises(view.NotDone, match="not among those you chose"):
        view.remove_step(work, WEATHER_ALONE)
    keep(desk, view.remove_step(work, drift))
    work = searched_work(sheet=desk.shown)
    assert view.chosen(work) == () and shown(work).choosing.words == view.NO_STEP_CHOSEN
    assert not [one for one in desk.shown if one.stands is not desk_rules.Stands.TAKEN_BACK]


def test_steps_of_my_choice_is_no_answer_without_a_step_and_another_choice_drops_the_steps() -> None:
    desk = ADesk()
    work = searched_work(sheet=desk.shown)
    mine = next(choice for choice in shown(work).card.choices if choice.value == view.MY_STEPS)
    assert mine.off == view.BUILD_FIRST and not mine.on
    keep(desk, view.add_step(work, Building(chain=(COLLIDE,), domains=("weather",))))
    work = searched_work(sheet=desk.shown)
    assert view.DROPS in shown(work).choosing.words
    ask = view.question(work)
    keep(desk, for_you.pressed(ask, for_you.held(ask, desk.shown), view.NOTHING, ""))
    work = searched_work(sheet=desk.shown)
    assert view.chosen(work) == () and shown(work).card.items == ()


def test_the_chosen_steps_stay_in_play_once_sent_until_claude_has_answered() -> None:
    desk = ADesk()
    keep(
        desk, view.add_step(searched_work(sheet=desk.shown), Building(chain=(COLLIDE,), domains=("weather",)))
    )
    desk.send()
    work = searched_work(sheet=desk.shown)
    assert view.chosen(work) == (WEATHER_ALONE,) and shown(work).unsent == 0
    # The last step of an answer that was sent is not taken out here: the answer is taken back on For you.
    with pytest.raises(view.NotDone, match="the last step of an answer you sent"):
        view.remove_step(work, WEATHER_ALONE)
    desk.read()
    (entry,) = [one.entry.id for one in desk.shown]
    desk.answer(entry, "Step 5 is taken: weather alone, from the opening.")
    assert view.chosen(searched_work(sheet=desk.shown)) == ()


# ---------- a run that is going ----------


def test_a_run_at_rest_offers_no_pause_and_a_run_going_says_what_is_in_hand() -> None:
    assert shown(searched_work()).going is None and shown(searched_work()).yours == view.NOTHING_RUNS
    work = searched_work(run=going(IN_HAND))
    page = shown(work)
    assert page.going is not None and page.yours == view.A_RUN_GOES
    name = work.idea_ref("I-4").name
    assert page.going.in_hand == f"Step 5 is in hand: From I-4 {name}: Slow Drift."
    assert (page.going.run, page.going.about, page.going.hold) == (1, "run:widgets/1", None)
    assert page.runs[0].label == "Run 1 · going" and page.runs[0].counts == "4 steps written · 4 ideas so far"
    between = shown(searched_work(run=going())).going
    assert between is not None and between.in_hand == "No step is in hand: the next one has not begun."
    assert page.tree.nodes and flat(page.tree.nodes)[-1].in_hand


def test_a_pause_or_a_stop_of_a_run_holds_from_the_press_and_is_lifted_by_taking_it_back() -> None:
    desk, run = ADesk(), going(IN_HAND)
    work = searched_work(run=run, sheet=desk.shown)
    assert view.held_run(work, 1) is None
    pause = desk.keep(view.stop_press(work, 1, view.PAUSE, ""))
    work = searched_work(run=run, sheet=desk.shown)
    held = view.held_run(work, 1)
    hold = shown(work).going
    assert held is not None and held.entry.id == pause.id and held.holds
    assert hold is not None and hold.hold is not None
    assert (hold.hold.words, hold.hold.lift, hold.hold.reason) == ("Paused by you", "Go on", "")
    # A stop on the same run takes the pause's place: one thing is held one way.
    desk.keep(view.stop_press(work, 1, view.STOP, " Enough for today. "))
    work = searched_work(run=run, sheet=desk.shown)
    stop = shown(work).going
    assert stop is not None and stop.hold is not None
    assert (stop.hold.words, stop.hold.lift, stop.hold.reason) == (
        "Stopped by you",
        "Undo the stop",
        "Enough for today.",
    )
    held = view.held_run(work, 1)
    assert held is not None
    desk.take_back(held.entry.id)
    assert view.held_run(searched_work(run=run, sheet=desk.shown), 1) is None


def test_a_name_on_the_desk_is_a_run_only_when_it_names_an_opening_and_a_number() -> None:
    assert view.run_of("run:widgets/2") == ("widgets", 2)
    assert view.run_of(view.run_named(searched_work(), 1).id) == ("widgets", 1)
    for other in ("run:widgets/two", "run:widgets", "run:/1", "idea:widgets/I-1", "widgets/1"):
        assert view.run_of(other) is None


def test_the_steps_chosen_on_one_opening_are_not_those_of_another() -> None:
    desk = ADesk()
    work = searched_work(sheet=desk.shown)
    keep(desk, view.add_step(work, Building(chain=(SWAP,))))
    other = replace(searched_work(sheet=desk.shown), name="gadgets")
    assert view.chosen(other) == () and view.chosen(searched_work(sheet=desk.shown)) != ()
