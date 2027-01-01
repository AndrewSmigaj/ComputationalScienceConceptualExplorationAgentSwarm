"""Guards: For you in the real browser. A choice and a note are kept by a press and reach Claude when sent."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

from browser import EDGE, Browser
from suite.domain.shapes import written
from tests.e2e.test_command_line import Ended, start
from tests.e2e.test_pages import served
from tests.project import Project, a_project
from tests.texts import on_disk
from tests.waiting import some_questions

PROGRAM = Path(sys.executable).with_name("suite")
COLOUR, LOOK, ROUNDED, LINE_2 = "#ask-colour", "#ask-look", "#decided-rounded", "tr:has(#line-2)"


def claude(project: Project, *argv: str) -> Ended:
    """Claude's own command on the same desk."""
    return start([str(PROGRAM), "desk", *argv], SUITE_ROOT=str(project.root), SUITE_HOME=str(project.home))


@pytest.mark.skipif(not EDGE.exists(), reason="the Windows browser is not on this computer")
def test_answers_and_notes_pressed_in_the_browser_reach_claude_only_when_sent(tmp_path: Path) -> None:
    project = a_project(tmp_path)
    on_disk(project)
    questions = project.root / "desk" / "questions.json"
    questions.parent.mkdir()
    questions.write_text(written(some_questions()), encoding="utf-8")

    with served(project.root, project.home) as (port, _), Browser() as page:
        home = f"http://localhost:{port}"
        page.open(home)
        assert page.address() == f"{home}/for-you"  # the program opens on what waits for the owner
        assert "For you: 1 now · 1 when you like" in page.words()

        # A choice is one press: it is kept, with the note written beside it.
        page.fill("note", "Not blue, please.", COLOUR)
        page.press("Red", COLOUR)
        assert page.address() == f"{home}/for-you#ask-colour"
        assert "Red" in page.shows(f"{COLOUR} button.opt.on")[0]
        assert page.holds("note", COLOUR) == "Not blue, please."
        assert page.shows(f"{COLOUR} .askstate") == ["answered · not sent"]

        # A folded question opens at a press; its yes to a question to another model says when it counts.
        page.press("Should another model look at the gear count?", LOOK)
        page.press("Yes, one look", LOOK)
        assert "Yes, one look" in page.shows(f"{LOOK} button.opt.on")[0]

        # A note on something Claude decided, and one on a line of the text, each opened in place.
        page.press("Disagree, or add a note", ROUNDED)
        page.fill("note", "Why rounded down?", ROUNDED)
        page.press("Keep note", ROUNDED)
        assert page.address() == f"{home}/for-you#decided-rounded"
        page.open(f"{home}/openings/widgets/text")
        page.press("Note on this line", LINE_2)
        page.fill("note", "Say this plainer.", LINE_2)
        page.press("Keep note", LINE_2)
        assert page.address() == f"{home}/openings/widgets/text#line-2"
        assert "Say this plainer." in page.shows(f"{LINE_2} .mynote")[0]
        assert "Not sent: 2 answers, 2 notes · send" in page.words()

        # Kept is not sent: Claude is shown a number and nothing else.
        before = claude(project)
        assert "kept by the owner and not sent: 4 (not shown to you)" in before.out
        assert "Not blue" not in before.out and "plainer" not in before.out

        page.press("Not sent: 2 answers, 2 notes · send")  # the bar's pill leads to what is kept
        assert page.address() == f"{home}/for-you#yours"
        assert len(page.shows("#yours ol.mine li")) == 4
        page.press("Send to Claude")
        assert page.address() == f"{home}/for-you#sent"
        assert page.shows("#yours ol.mine li") == [] and "Sent to Claude · 4" in page.words()
        assert "For you: 1 now" not in page.words()

        # Claude reads the desk: the plain answer and the notes are there to act on; the yes waits.
        read = claude(project)
        assert read.code == 0
        assert (
            "Which colour is the widget?: Red" in read.out and 'their words: "Not blue, please."' in read.out
        )
        assert '“The answer on gears”, line 2 · their words: "Say this plainer."' in read.out
        waiting = read.out.split("waiting for the owner's own message:")[1].split("answered:")[0]
        assert "Should another model look at the gear count?: Yes, one look" in waiting
        assert "a yes to a question to another model waits for their own message to you" in waiting
        assert claude(project, "--answer", "d-1", "--says", "Red it is.").code == 0

        # The page follows: read, answered, and what Claude has not answered can still be taken back.
        page.open(f"{home}/for-you")
        shown = page.words()
        assert "Claude answered: Red it is." in shown and "counts from your next message to Claude" in shown
        page.press("Take it back", "#sent li:has(.mywords)")  # the newest with words of the owner's
        assert page.address() == f"{home}/for-you#sent"
        assert "taken back" in page.shows("#sent")[0]
        assert "taken back:" in claude(project).out
