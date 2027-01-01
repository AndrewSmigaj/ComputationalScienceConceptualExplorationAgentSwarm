"""Guards: keeping a run's steps. Begun, written, at rest; the owner's pause or stop holds the next step."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from suite.domain import explorations as rules
from suite.domain.desk import EMPTY, Kind, Named
from suite.domain.explorations import OPENING, Exploration, NotDone
from suite.domain.ideas import MadeBy
from suite.services.desk import OwnersDesk
from suite.services.searching import Searching
from suite.store.manual import FileManual
from tests import search
from tests.opening import on_disk
from tests.project import SET, Project, a_project
from tests.search import COLLIDE, DRIFT, TURN, going
from tests.support import Clock, MemoryDesk, a_press, an_idea

TODAY = date(2026, 1, 3)
RUN_1 = Named(id="run:widgets/1", words="Run 1 of the search")


@pytest.fixture
def project(tmp_path: Path) -> Project:
    made = a_project(tmp_path)
    on_disk(made)
    search.on_disk(made)
    return made


@pytest.fixture
def desk() -> MemoryDesk:
    return MemoryDesk(EMPTY)


@pytest.fixture
def searching(project: Project, desk: MemoryDesk) -> Searching:
    manual = FileManual(project.root / "docs" / "conceptual_exploration_field_manual.md")
    return Searching(project.store, desk, manual, lambda: TODAY)


def last(project: Project) -> Exploration:
    return project.store.load(SET).explorations[-1]


def hold(desk: MemoryDesk, what: str, note: str = "") -> str:
    """The owner pauses or stops run 1 on its page, which holds back none of the three; the entry's name."""
    press = a_press(
        Kind.STOP, about=RUN_1, what=Named(id=what, words=f"the owner's {what}"), note=note, guards=None
    )
    return OwnersDesk(desk, Clock()).keep(press).id


def test_the_runs_are_told_with_whether_each_may_go_on(searching: Searching, project: Project) -> None:
    (rests,) = searching.runs(SET)
    assert rests.run == last(project) and rests.held is None and not rests.may_go_on
    project.store.write_exploration(SET, going())
    (goes,) = searching.runs(SET)
    assert goes.may_go_on


def test_a_step_is_begun_written_and_the_run_rests_each_written_to_its_record(
    searching: Searching, project: Project
) -> None:
    project.store.write_exploration(SET, going())
    begun = searching.begin(SET, "I-4", [COLLIDE, DRIFT], ["weather"])
    assert begun == last(project) and begun.steps[-1].in_hand and begun.steps[-1].start == "I-4"
    with pytest.raises(NotDone, match="I-5: not in the record of ideas yet; write the idea there first"):
        searching.made(SET, ["I-5"])
    written = searching.made(SET, [])
    assert written == last(project) and not written.steps[-1].in_hand and written.steps[-1].made == ()
    rested = searching.rest(SET)
    assert rested == last(project) and not rested.going and len(rested.steps) == 5
    with pytest.raises(NotDone, match="no run is going"):
        searching.made(SET, [])
    with pytest.raises(NotDone, match="no run is going"):
        searching.rest(SET)


def test_a_step_that_made_an_idea_is_written_once_the_idea_stands_in_the_record(
    searching: Searching, project: Project
) -> None:
    project.store.write_exploration(SET, going())
    searching.begin(SET, OPENING, [TURN])
    # The idea borrowed no picture from a domain, as its step collided none.
    fifth = an_idea(
        id="I-5",
        title="One more",
        made_by=MadeBy(run=1, step=5),
        operators=(f"{TURN} Turn It Over",),
        frames=(),
    )
    project.store.write_ideas(SET, search.searched(fifth))
    assert searching.made(SET, ["I-5"]).steps[-1].made == ("I-5",)
    # Run and record of ideas agree again: the search has nothing to report.
    held = project.store.load(SET)
    assert held.ideas is not None and not rules.problems(held.explorations, held.ideas)


def test_a_new_run_begins_with_its_first_step_when_no_run_is_going(
    searching: Searching, project: Project
) -> None:
    with pytest.raises(NotDone, match="no run is going; a new one is begun with --new-run"):
        searching.begin(SET, OPENING, [TURN])
    second = searching.begin(SET, "I-4", [DRIFT], new_run=True)
    assert (second.run, second.on, second.going, len(second.steps)) == (2, TODAY, True, 1)
    assert [run.run for run in project.store.load(SET).explorations] == [1, 2]
    with pytest.raises(NotDone, match="run 2 is still going; it rests before another begins"):
        searching.begin(SET, OPENING, [TURN], new_run=True)


@pytest.mark.parametrize(
    ("start", "chain", "domains", "says"),
    [
        ("I-9", [TURN], [], "I-9 is no idea of this opening"),
        (OPENING, ["CEO-L9-99"], [], "the manual names no technique CEO-L9-99"),
        (OPENING, [COLLIDE], ["tides"], "tides: not a domain of this opening's record"),
        (OPENING, [TURN], ["weather"], "A domain comes in with a frame collision"),
        (OPENING, [], [], "A step needs at least one technique."),
    ],
)
def test_a_step_the_records_do_not_allow_is_not_begun(
    searching: Searching, project: Project, start: str, chain: list[str], domains: list[str], says: str
) -> None:
    project.store.write_exploration(SET, going())
    with pytest.raises(NotDone, match=says):
        searching.begin(SET, start, chain, domains)
    assert last(project) == going()


def test_the_owners_pause_or_stop_holds_the_next_step_from_the_press_until_it_is_lifted(
    searching: Searching, project: Project, desk: MemoryDesk
) -> None:
    project.store.write_exploration(SET, going())
    entry = hold(desk, "pause")
    (held,) = searching.runs(SET)
    assert held.held is not None and held.held.id == entry and not held.may_go_on
    with pytest.raises(NotDone, match="the owner holds run 1 .*; no step begins until they lift it"):
        searching.begin(SET, OPENING, [TURN])
    assert last(project) == going()
    # The hold is on beginning a step. The step in hand is written, and the run can be put to rest.
    OwnersDesk(desk, Clock()).take_back(entry)
    assert searching.runs(SET)[0].may_go_on
    searching.begin(SET, OPENING, [TURN])
    hold(desk, "stop", "Enough for today.")
    assert searching.made(SET, []).steps[-1].made == ()
    assert not searching.rest(SET).going


def test_a_hold_on_another_run_or_another_opening_holds_nothing_here(
    searching: Searching, project: Project, desk: MemoryDesk
) -> None:
    project.store.write_exploration(SET, going())
    for other in ("run:widgets/2", "run:gadgets/1", "idea:widgets/I-1"):
        press = a_press(Kind.STOP, about=Named(id=other, words="something else"), guards=None)
        OwnersDesk(desk, Clock()).keep(press)
    assert searching.runs(SET)[0].may_go_on
    assert searching.begin(SET, OPENING, [TURN]).steps[-1].in_hand
