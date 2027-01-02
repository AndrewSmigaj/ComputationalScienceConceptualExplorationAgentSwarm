"""Guards: an opening's pages in the real browser. Each press does what its page says, and can be undone."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

from browser import EDGE, Browser
from tests import search
from tests.e2e.test_command_line import Ended, start
from tests.e2e.test_pages import served
from tests.opening import on_disk
from tests.project import SET, Project, a_project
from tests.search import COLLIDE, IN_HAND, PUSH, SECTION, TURN, going

PROGRAM = Path(sys.executable).with_name("suite")
AT = "/openings/widgets"
BUILT = f"{AT}/exploration?start=I-2&technique={COLLIDE}&technique={TURN}&domain=weather"
THE_STEP = "Two Pictures (weather), then Turn It Over"


def claude(project: Project) -> Ended:
    """Claude's own look at the same desk."""
    return start([str(PROGRAM), "desk"], SUITE_ROOT=str(project.root), SUITE_HOME=str(project.home))


@pytest.fixture
def project(tmp_path: Path) -> Project:
    """The made-up opening with its search, and a run of it going with a step in hand."""
    made = a_project(tmp_path)
    on_disk(made)
    search.on_disk(made, going(IN_HAND).model_copy(update={"log": "log.md", "log_section": SECTION}))
    return made


@pytest.mark.skipif(not EDGE.exists(), reason="the Windows browser is not on this computer")
def test_a_run_is_held_and_let_go_and_a_step_is_built_added_and_taken_out(project: Project) -> None:
    record = project.folder / "exploration" / "run-1.json"
    before = record.read_text(encoding="utf-8")
    with served(project.root, project.home) as (port, _), Browser() as page:
        here = f"http://localhost:{port}{AT}/exploration"
        page.open(here)
        assert "While run 1 is going" in page.words() and "Step 5 is in hand" in page.words()

        # A pause is in force from the press, and "Go on" ends it at once.
        page.press("Pause after this step", "#going")
        assert page.address() == f"{here}#going"
        assert "Paused by you" in page.shows("#going")[0]
        page.press("Go on", "#going")
        assert "Paused by you" not in page.words()

        # A stop carries the owner's reason to Claude without being sent, and is undone here.
        page.press("Stop the run", "#going")
        page.fill("note", "Enough for today.", "#going details.stopit")
        page.press("Do it", "#going details.stopit")
        assert "Stopped by you" in page.shows("#going")[0]
        assert "Enough for today." in claude(project).out
        page.press("Undo the stop", "#going")
        assert "Stopped by you" not in page.words()

        # A step is built by pressing chips: each press leads to the address of the step so far.
        page.open(f"{here}?start=I-2&technique={COLLIDE}&domain=weather#build")
        page.press("Turn It Over", "#build")
        assert f"technique={COLLIDE}&technique={TURN}" in page.address()
        assert THE_STEP in page.shows("#build")[0]
        page.press("Small Push", "#build")
        assert page.address().count("technique=") == 3 and f"technique={PUSH}" in page.address()
        page.press("Small Push", "#build")  # pressed again, it is taken out
        assert f"technique={PUSH}" not in page.address()

        # Added, it is a line of the owner's answer to what is tried next; taken out, the answer is gone.
        page.press("Add this step", "#build")
        assert page.address() == f"{here}#tried-next"
        assert "Chosen:" in page.words() and THE_STEP in page.shows("#tried-next")[0]
        assert "kept by the owner and not sent: 1 (not shown to you)" in claude(project).out
        page.open(f"http://localhost:{port}{BUILT}#build")
        page.press("✓ Added. Take it out", "#build")
        assert "Chosen:" not in page.words()
        assert "kept by the owner and not sent: 0 (not shown to you)" in claude(project).out
    assert record.read_text(encoding="utf-8") == before  # no press on the page starts or changes a run


@pytest.mark.skipif(not EDGE.exists(), reason="the Windows browser is not on this computer")
def test_an_idea_is_moved_and_stopped_a_step_is_noted_and_the_checks_are_asked_for(project: Project) -> None:
    ideas = project.store.load(SET).ideas
    with served(project.root, project.home) as (port, _), Browser() as page:
        at = f"http://localhost:{port}{AT}"

        # A move is shown at once, waits to be sent, and is put back in place.
        page.open(f"{at}/ideas")
        page.press("▲", "#I-4")
        assert page.address() == f"{at}/ideas#I-4"
        assert "moved by you · not sent" in page.shows("#I-4")[0]
        page.press("Put it back", "#I-4")
        assert "moved by you" not in page.words()

        # The list is narrowed by its own form, and the address says how.
        page.fill("q", "gears")
        page.press("Show")
        assert "q=gears" in page.address()

        # A stop on an idea is in force from the press; its text is flagged and not withdrawn.
        page.open(f"{at}/ideas/I-1")
        page.press("Stop it", "#steer")
        page.fill("note", "Not worth the time.", "details.stopit")
        page.press("Do it", "details.stopit")
        assert page.address() == f"{at}/ideas/I-1#steer"
        assert "stopped by you" in page.words() and "Your reason: Not worth the time." in page.words()
        page.open(f"{at}/text")
        assert "and this text still rests on it" in page.words()
        assert "Your yes stands" in page.words()
        page.open(f"{at}/ideas/I-1")
        page.press("Undo the stop", "#steer")
        assert "stopped by you" not in page.words()
        page.open(f"{at}/text")
        assert "and this text still rests on it" not in page.words()

        # A note is written at the step of the proof it is about.
        page.open(f"{at}/statements/C2")
        page.press("✎ Note", "#step-2")
        page.fill("note", "Why does it add one?", "#step-2")
        page.press("Keep note", "#step-2")
        assert page.address() == f"{at}/statements/C2#step-2"
        assert "Why does it add one?" in page.shows("#step-2")[0]

        # Asking for the checks is kept until sent, and taken back with one press.
        page.open(f"{at}/evidence")
        page.press("Run all again", "#you-can")
        assert "asked · not sent" in page.shows("#you-can")[0]
        assert "kept by the owner and not sent: 2 (not shown to you)" in claude(project).out
        page.press("Take it back", "#you-can")
        assert "asked · not sent" not in page.words()

        # A note on the page itself, from the bar every page has.
        page.press("✎ Note on this page")
        page.fill("note", "What does “out of date” cost me?", "#page-note")
        page.press("Keep note", "#page-note")
        assert "Not sent: 2 notes · send" in page.words()
    assert project.store.load(SET).ideas == ideas  # the ranking on record is Claude's to change
