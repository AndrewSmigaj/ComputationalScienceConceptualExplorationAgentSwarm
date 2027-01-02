"""Guards: the browser tool for a visitor. Controls are numbered, and what a page hides is not pressed."""

from __future__ import annotations

from pathlib import Path

import pytest
from PIL import Image

import browser
from browser import EDGE, HEIGHT, PIECE, WIDTH, Browser, Hidden, NotThere
from tests.e2e.test_pages import served
from tests.opening import on_disk
from tests.project import Project, a_project

AT = "/openings/widgets"
ASKED = "Why does it add one?"


@pytest.fixture
def project(tmp_path: Path) -> Project:
    """The made-up opening with its statements and its ideas."""
    made = a_project(tmp_path)
    on_disk(made)
    return made


@pytest.mark.skipif(not EDGE.exists(), reason="the Windows browser is not on this computer")
def test_a_visitor_presses_by_number_and_only_what_the_page_shows(
    project: Project, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with served(project.root, project.home) as (port, _):
        here = f"http://localhost:{port}{AT}/statements/C2"
        with Browser() as page:
            page.open(here)
            met = page.controls()
            assert [one.number for one in met] == list(range(1, len(met) + 1))
            fold = next(one for one in met if one.kind == "fold" and "✎ Note" in one.shows and not one.frame)
            field = next(one for one in met if one.fold == fold.number and one.kind == "field")
            keep = next(one for one in met if one.fold == fold.number and one.shows == "Keep note")
            assert not fold.open and not fold.hidden and field.hidden and keep.hidden
            assert any(one.frame for one in met)  # the side bar and the bar are told apart from the page

            # What a closed fold hides is not pressed and not written in: the fold is opened first.
            with pytest.raises(Hidden, match=rf"open the fold \[{fold.number}\] first"):
                page.press_number(keep.number)
            with pytest.raises(Hidden):
                page.write(field.number, ASKED)
            with pytest.raises(NotThere):
                page.press_number(len(met) + 1)
            with pytest.raises(NotThere):
                page.press_number(field.number)  # a field is written in, not pressed
            with pytest.raises(NotThere):
                page.write(fold.number, ASKED)

            page.press_number(fold.number)
            page.write(field.number, ASKED)
            now = page.controls()
            assert now[fold.number - 1].open and not now[keep.number - 1].hidden
            assert now[field.number - 1].holds == ASKED

            # The whole page is pictured as it stands, at the width a person works at, in pieces.
            pictures = page.picture(tmp_path / "seen", "statement")
            assert pictures
            for piece in pictures:
                with Image.open(piece) as image:
                    assert image.width == WIDTH and 0 < image.height <= max(PIECE, HEIGHT)

            # A field that is a list takes a choice as the list shows it, and no other word.
            page.open(f"http://localhost:{port}{AT}/ideas")
            chosen = next(one for one in page.controls() if len(one.choices) > 1)
            other = next(choice for choice in chosen.choices if choice != chosen.holds)
            with pytest.raises(NotThere, match="no choice"):
                page.write(chosen.number, "no such choice")
            page.write(chosen.number, other)
            assert page.controls()[chosen.number - 1].holds == other

            # A link that is a shape of a drawing is named by the drawing's words and pressed like any link.
            page.open(f"http://localhost:{port}{AT}/ideas?view=map")
            shape = next(
                one for one in page.controls() if one.kind == "link" and one.shows.startswith("I-1 ")
            )
            page.press_number(shape.number)
            assert page.address() == f"http://localhost:{port}{AT}/ideas/I-1"

        # The same from the command line: a refused step is said and the page is told as it stands.
        kept = tmp_path / "kept"
        assert browser.main([here, "--press", str(keep.number), "--into", str(kept)]) == 1
        told = capsys.readouterr().out
        assert told.startswith("NOT DONE: ") and f"open the fold [{fold.number}] first" in told
        first = kept / "openings-widgets-statements-C2.txt"
        assert f"[{fold.number}] fold “✎ Note”, closed" in first.read_text(encoding="utf-8")

        steps = [
            "--press",
            str(fold.number),
            "--fill",
            f"{field.number}={ASKED}",
            "--press",
            str(keep.number),
        ]
        assert browser.main([here, *steps, "--picture", "--into", str(kept), "--part", "main"]) == 0
        second = (kept / "openings-widgets-statements-C2-2.txt").read_text(encoding="utf-8")
        assert ASKED in second and "The words of the part main:" in second
        assert (kept / "openings-widgets-statements-C2-2.1.png").is_file()
