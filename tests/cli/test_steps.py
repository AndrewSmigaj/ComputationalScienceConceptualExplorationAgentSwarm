"""Guards: `suite steps`. It lists a run's steps, writes one change at a time, honours the owner's hold."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import pytest

from suite.app import Suite
from suite.domain.desk import Kind, Named
from tests import search
from tests.opening import on_disk
from tests.project import SET, Project
from tests.search import COLLIDE, DRIFT, TURN, going
from tests.support import a_press

Run = Callable[..., Any]


@pytest.fixture
def held(project: Project) -> Project:
    """The made-up project with its search: four ideas, and the run of four steps that made them."""
    on_disk(project)
    search.on_disk(project)
    return project


def record(project: Project) -> str:
    return (project.folder / "exploration" / "run-1.json").read_text(encoding="utf-8")


def test_the_steps_of_each_run_are_listed_and_nothing_is_written(held: Project, run: Run) -> None:
    before = record(held)
    ran = run("steps", SET)
    assert ran.code == 0 and ran.out.splitlines()[:3] == [
        "run 1: 4 steps, at rest",
        "run 1, step by step:",
        f"  - 1. from the opening: {COLLIDE}, {TURN} · clockwork → I-1",
    ]
    assert (
        f"  - 2. from the opening: {COLLIDE} (Claude's reading), CEO-L2-01 · clockwork × weather → I-2"
        in ran.out
    )
    assert "  - 4. from I-3: CEO-L1-02 · our earlier work → I-4" in ran.out and "may go on" not in ran.out
    whole = run("steps", SET, "--json")
    assert whole.code == 0 and [(one["run"], one["held"]) for one in whole.json] == [(1, None)]
    assert record(held) == before


def test_an_opening_with_no_run_says_so(project: Project, run: Run) -> None:
    ran = run("steps", SET)
    assert (ran.code, ran.out.strip()) == (0, "runs: none recorded")


def test_a_step_is_begun_written_and_the_run_put_to_rest_from_the_command_line(
    held: Project, run: Run
) -> None:
    held.store.write_exploration(SET, going())
    begun = run("steps", SET, "--begin", "--start", "I-4", "--technique", COLLIDE, "--technique", DRIFT,
                "--domain", "weather")  # fmt: skip
    assert begun.code == 0 and "run 1: 5 steps, going" in begun.out
    assert f"  - 5. from I-4: {COLLIDE}, {DRIFT} · weather → in hand" in begun.out
    assert "run 1 may go on: yes" in begun.out
    missing = run("steps", SET, "--made", "I-5")
    assert missing.code == 2 and "I-5: not in the record of ideas yet" in missing.err
    written = run("steps", SET, "--made-nothing")
    assert written.code == 0 and f"  - 5. from I-4: {COLLIDE}, {DRIFT} · weather → no idea" in written.out
    rested = run("steps", SET, "--rest")
    assert rested.code == 0 and "run 1: 5 steps, at rest" in rested.out
    new = run("steps", SET, "--begin", "--technique", TURN, "--new-run")
    assert new.code == 0 and "run 2: 1 steps, going" in new.out
    assert [one.run for one in held.store.load(SET).explorations] == [1, 2]


@pytest.mark.parametrize(
    "asked",
    [
        ("--begin", "--technique", TURN, "--rest"),
        ("--made", "I-1", "--made-nothing"),
        ("--technique", TURN),
        ("--start", "I-2"),
        ("--new-run",),
    ],
)
def test_one_change_at_a_time_and_the_parts_of_a_step_only_with_begin(
    held: Project, run: Run, asked: tuple[str, ...]
) -> None:
    before = record(held)
    ran = run("steps", SET, *asked)
    assert ran.code == 2 and "one change at a time" in ran.err
    assert record(held) == before


def test_a_step_the_records_do_not_allow_is_refused_with_the_reason(held: Project, run: Run) -> None:
    held.store.write_exploration(SET, going())
    before = record(held)
    for asked, says in (
        (("--technique", TURN, "--domain", "weather"), "A domain comes in with a frame collision"),
        (("--technique", COLLIDE, "--domain", "tides"), "tides: not a domain of this opening's record"),
        (("--technique", "CEO-L9-99"), "the manual names no technique CEO-L9-99"),
        (("--start", "I-9", "--technique", TURN), "I-9 is no idea of this opening"),
    ):
        ran = run("steps", SET, "--begin", *asked)
        assert ran.code == 2 and says in ran.err, asked
    assert record(held) == before


def test_the_owners_pause_is_shown_ends_the_command_with_1_and_no_step_is_begun(
    held: Project, run: Run
) -> None:
    held.store.write_exploration(SET, going())
    owner = Suite(held.root, held.home).owners_desk
    about = Named(id="run:widgets/1", words="Run 1 of the search")
    # As the run's page makes it: a pause holds back none of the three, so lifting it counts at once.
    what = Named(id="pause", words="Pause after this step")
    entry = owner.keep(a_press(Kind.STOP, about=about, what=what, note="Wait.", guards=None))
    listed = run("steps", SET)
    assert listed.code == 1
    assert "run 1 may go on: no, the owner holds it (Pause after this step: Wait.)" in listed.out
    assert run("steps", SET, "--json").json[0]["held"] == entry.id
    before = record(held)
    ran = run("steps", SET, "--begin", "--technique", TURN)
    assert ran.code == 2 and "the owner holds run 1 (Pause after this step)" in ran.err
    assert record(held) == before
    # Looking at the runs marks nothing on the desk as read: that is `suite desk`.
    assert all(one.entry.picked_up is None for one in owner.sheet().shown)
    owner.take_back(entry.id)
    assert run("steps", SET, "--begin", "--technique", TURN).code == 0
