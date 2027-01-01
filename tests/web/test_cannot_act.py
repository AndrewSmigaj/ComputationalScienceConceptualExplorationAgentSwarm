"""Guards: no page can act. The pages are served with everything that could act taken away, and answer."""

from __future__ import annotations

from functools import cached_property
from pathlib import Path
from typing import NoReturn

import pytest
from starlette.testclient import TestClient

from suite.app import Suite
from suite.views import site
from suite.web.app import build
from tests.project import a_project
from tests.web.conftest import ORIGIN, TOKEN


class Reached(AssertionError):
    """A page reached for something that can act."""


def _reached(what: str) -> NoReturn:
    raise Reached(f"a page reached for {what}")


class NothingThatActs(Suite):
    """The suite as the pages are given it, with each part that can post, ask a model, start an agent or
    run a check replaced by a trap. Serving the pages must make none of them."""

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


@pytest.fixture
def suite(tmp_path: Path) -> NothingThatActs:
    project = a_project(tmp_path)
    return NothingThatActs(project.root, project.home)


def test_the_traps_are_set(suite: NothingThatActs) -> None:
    for part in ("door", "checking", "critique", "rounds", "lab"):
        with pytest.raises(Reached):
            getattr(suite, part)


def test_every_page_is_served_without_anything_that_acts_being_made(suite: NothingThatActs) -> None:
    client = TestClient(build(suite.pages, (ORIGIN,), TOKEN), base_url=ORIGIN)
    addresses = [site.HOME, *(page.path for page in site.PAGES if page.built), "/static/app.css"]
    assert [client.get(address).status_code for address in addresses] == [200] * len(addresses)
    assert client.get("/openings/widgets/text").status_code == 404
    assert "widgets" in client.get(site.KEY.path).text  # the made-up opening, read from its folder
    press = client.post(site.KEY.path, content=f"token={TOKEN}", headers={"content-type": "text/plain"})
    assert press.status_code == 415
