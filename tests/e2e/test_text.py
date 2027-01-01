"""Guards: the owner's word on a text, pressed in the real browser. The page and Claude's command agree."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

from browser import EDGE, Browser
from tests.e2e.test_command_line import Ended, start
from tests.e2e.test_pages import served
from tests.project import SET, Project, a_project
from tests.texts import on_disk

PROGRAM = Path(sys.executable).with_name("suite")
YES = "#your-word"  # the card of the owner's word: the page has other fields for notes


def asked(project: Project) -> Ended:
    """Claude's own question, whether the text may go, put to the same records and the same desk."""
    return start([str(PROGRAM), "text", SET], SUITE_ROOT=str(project.root), SUITE_HOME=str(project.home))


@pytest.mark.skipif(not EDGE.exists(), reason="the Windows browser is not on this computer")
def test_a_yes_taken_back_in_the_browser_stops_the_text_and_my_yes_stands_undoes_it(tmp_path: Path) -> None:
    project = a_project(tmp_path)
    on_disk(project)
    assert "how it stands: approved, and not ready" in asked(project).out

    with served(project.root, project.home) as (port, _), Browser() as page:
        at = f"http://localhost:{port}/openings/widgets/text"
        page.open(at)
        assert "Your yes stands" in page.words()
        assert page.shows("button.opt.on") and "My yes stands" in page.shows("button.opt.on")[0]

        page.fill("note", "Not yet: one question first.", YES)
        page.press("Take my yes back")
        assert page.address() == f"{at}#your-word"
        stopped = page.words()
        assert "Your yes is taken back: nothing will be posted" in stopped
        assert "your yes does not stand · not posted" in stopped.lower()  # the opening's line
        assert "Take my yes back" in page.shows("button.opt.on")[0]
        assert page.holds("note", YES) == "Not yet: one question first."  # their note, kept in the field
        claude = asked(project)
        assert claude.code == 1 and "how it stands: the yes is taken back" in claude.out
        assert "Not yet" not in claude.out  # the owner's words are read on the desk, not here

        page.press("My yes stands")
        again = page.words()
        assert page.holds("note", YES) == ""
        assert "Your yes stands again: it counts from your next message to Claude" in again
        assert "My yes stands" in page.shows("button.opt.on")[0]
        lifted = asked(project)
        assert lifted.code == 1
        assert "the yes stands again, and counts from the owner's next message" in lifted.out
