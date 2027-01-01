"""Guards: no page can act. The pages are served with everything that could act taken away, and answer."""

from __future__ import annotations

from functools import cached_property
from pathlib import Path
from typing import NoReturn
from urllib.parse import urlencode

import pytest
from starlette.testclient import TestClient

from suite.app import Suite
from suite.views import site
from suite.web.app import build
from tests.project import Project, a_project
from tests.texts import MARK, NAME, on_disk
from tests.web.conftest import FORM, ORIGIN, TOKEN, Markup


class Reached(AssertionError):
    """A page reached for something that can act."""


def _reached(what: str) -> NoReturn:
    raise Reached(f"a page reached for {what}")


class NothingThatActs(Suite):
    """The suite as the pages are given it, with each part that can post, ask a model, start an agent,
    run a check, write a record of an opening or speak for Claude on the desk replaced by a trap. Serving
    the pages, and keeping what the owner presses on them, must make none of them."""

    @cached_property
    def door(self) -> NoReturn:
        _reached("the door to other models")

    @cached_property
    def checking(self) -> NoReturn:
        _reached("what runs a check")

    @cached_property
    def critique(self) -> NoReturn:
        _reached("what asks a critic")

    @cached_property
    def rounds(self) -> NoReturn:
        _reached("what asks a colleague")

    @cached_property
    def lab(self) -> NoReturn:
        _reached("the critic lab")

    @cached_property
    def tracing(self) -> NoReturn:
        _reached("what traces the numbers of a finding, with the checks behind it")

    @cached_property
    def claudes_desk(self) -> NoReturn:
        _reached("Claude's side of the desk")

    @cached_property
    def text_keeper(self) -> NoReturn:
        _reached("what writes down that a text was posted")


TRAPS = ("door", "checking", "critique", "rounds", "lab", "tracing", "claudes_desk", "text_keeper")


@pytest.fixture
def project(tmp_path: Path) -> Project:
    return a_project(tmp_path)


@pytest.fixture
def suite(project: Project) -> NothingThatActs:
    return NothingThatActs(project.root, project.home)


def test_the_traps_are_set(suite: NothingThatActs) -> None:
    for part in TRAPS:
        with pytest.raises(Reached):
            getattr(suite, part)


def test_every_page_is_served_without_anything_that_acts_being_made(suite: NothingThatActs) -> None:
    client = TestClient(build(suite.pages, (ORIGIN,), TOKEN), base_url=ORIGIN)
    addresses = [site.HOME, *(page.path for page in site.PAGES if page.built), "/static/app.css"]
    assert [client.get(address).status_code for address in addresses] == [200] * len(addresses)
    assert client.get("/openings/widgets/text").status_code == 200  # an opening with no text yet
    assert "widgets" in client.get(site.KEY.path).text  # the made-up opening, read from its folder
    press = client.post(site.KEY.path, content=f"token={TOKEN}", headers={"content-type": "text/plain"})
    assert press.status_code == 415


def test_a_text_is_shown_and_the_owners_stop_is_kept_without_anything_that_acts(
    project: Project, suite: NothingThatActs
) -> None:
    text = on_disk(project)
    client = TestClient(build(suite.pages, (ORIGIN,), TOKEN), base_url=ORIGIN, follow_redirects=False)
    page = client.get("/openings/widgets/text")
    # Its counted sentence rests on a check nobody ran, and the page did not run it.
    assert page.status_code == 200 and "Ready when 8 of 10" in Markup(page.text).text
    assert not (project.folder / "gears.json").exists()

    fields = {"token": TOKEN, "text": NAME, "mark": MARK, "choice": "take-back", "note": ""}
    pressed = client.post("/openings/widgets/text", content=urlencode(fields), headers=FORM)
    assert pressed.status_code == 303
    assert "Your yes is taken back: nothing will be posted" in client.get("/openings/widgets/text").text
    # The stop is on the owner's desk, and the text's own record is as it was.
    (stop,) = Suite(project.root, project.home).desk_store.read().entries
    assert stop.about.id == "text:tasks/widgets/answer" and stop.taken_back is None
    assert project.store.load("tasks/widgets").text(NAME) == text
