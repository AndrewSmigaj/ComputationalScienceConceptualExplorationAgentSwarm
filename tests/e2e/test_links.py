"""Guards: no link on a built page leads nowhere, over the real records and over the made-up examples."""

from __future__ import annotations

import time
from pathlib import Path

import pytest

import examples
from tests.e2e.test_pages import REAL_PROJECT, get, served
from tests.links import Followed, followed
from tests.web.conftest import Markup

# Every example, with words its pages must show for the state it was made up to show.
SHOWN = {
    "first-day": ("summary", "No statement is written yet, so there is nothing to trust or to doubt."),
    "run-going": ("exploration", "While run 1 is going"),
    "posted": ("summary", "posted 2 Jan"),
    "point-open": ("statements", "a point is open"),
    "check-out-of-date": ("evidence", "out of date"),
    "check-fails": ("evidence", "15 of 16 checks pass"),
    "hundreds": ("exploration", "Where to start next"),
}


def _followed(root: Path, home: Path) -> tuple[Followed, float]:
    examples.a_home(home)
    with served(root, home) as (port, _):
        started = time.monotonic()
        found = followed(lambda address: get(port, address), "/")
        return found, time.monotonic() - started


def _nowhere(found: Followed) -> str:
    return "\n".join((*found.dead, *found.lost, *found.outside))


def test_every_link_of_the_real_pages_leads_to_a_built_page(tmp_path: Path) -> None:
    found, _ = _followed(REAL_PROJECT, tmp_path / "home")
    assert not _nowhere(found), _nowhere(found)
    assert len(found.read) > 40  # the opening's pages, its ideas and its statements were all reached


@pytest.fixture(scope="module")
def made_up(tmp_path_factory: pytest.TempPathFactory) -> Path:
    root = tmp_path_factory.mktemp("examples")
    examples.make(root)
    return root


def test_every_example_is_marked_on_its_pages_and_shows_the_state_it_was_made_up_for(
    made_up: Path, tmp_path: Path
) -> None:
    assert {one.name for one in examples.EXAMPLES} == set(SHOWN)
    examples.a_home(tmp_path / "home")
    with served(made_up, tmp_path / "home") as (port, _):
        for name, (page, words) in SHOWN.items():
            status, text = get(port, f"/openings/{name}/{page}")
            assert status == 200
            assert '<p class="banner sketchy" id="example"><b>Example</b>' in text, name
            assert words in Markup(text).text, name


def test_the_examples_of_trouble_say_it_in_the_words_of_their_pages(made_up: Path, tmp_path: Path) -> None:
    # A critic met a strip that called a check "mk" over a page that calls it by Claude's few words for
    # it, and a Summary that said "every point was tested" while a point on a statement was open: the
    # sentence was about the text's points, and did not say so (2027-01-02).
    examples.a_home(tmp_path / "home")
    with served(made_up, tmp_path / "home") as (port, _):
        for name in ("check-out-of-date", "check-fails"):
            text = Markup(get(port, f"/openings/{name}/evidence")[1]).text
            strip = text[text.index("Example") : text.index("Every check")]
            assert f"“{examples.CHECK}”" not in strip, name
            assert f"“{examples.check_name(made_up / 'tasks' / name)}”" in strip, name
        summary = Markup(get(port, "/openings/point-open/summary")[1]).text
        assert "every point was tested" not in summary
        assert "1 point not answered yet. They looked at the text" in summary
        assert "every one of those was tested" in summary


def test_every_link_of_the_examples_leads_to_a_built_page(made_up: Path, tmp_path: Path) -> None:
    found, _ = _followed(made_up, tmp_path / "home")
    assert not _nowhere(found), _nowhere(found)
    assert len(found.read) > 400  # the search of hundreds was walked, idea by idea
