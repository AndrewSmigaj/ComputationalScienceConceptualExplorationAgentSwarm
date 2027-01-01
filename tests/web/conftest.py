"""What the tests of the web face share: the pages over made-up records, and a browser's place."""

from __future__ import annotations

from collections.abc import Callable
from html.parser import HTMLParser

import pytest
from starlette.testclient import TestClient

from suite.views.pages import Pages
from suite.web.app import build
from tests.support import SomeLooks, SomeOpenings, a_look, an_opening

ORIGIN = "http://localhost:8765"
TOKEN = "the-token-of-this-run"
FORM = {"content-type": "application/x-www-form-urlencoded"}

Browser = Callable[[Pages], TestClient]


@pytest.fixture
def pages() -> Pages:
    openings = SomeOpenings(an_opening("widgets", "How many gears has a widget of size n?", "Gears"))
    return Pages(openings, SomeLooks(a_look()))


@pytest.fixture
def browser() -> Browser:
    """The served pages as a browser on this computer reaches them. A redirect is shown, not followed."""

    def open_(pages: Pages) -> TestClient:
        return TestClient(build(pages, (ORIGIN,), TOKEN), base_url=ORIGIN, follow_redirects=False)

    return open_


@pytest.fixture
def client(pages: Pages, browser: Browser) -> TestClient:
    return browser(pages)


class Markup(HTMLParser):
    """What a page is made of: every element with its attributes, and the words between them."""

    def __init__(self, page: str) -> None:
        super().__init__(convert_charrefs=True)
        self.elements: list[tuple[str, dict[str, str]]] = []
        self.words: list[str] = []
        self.feed(page)
        self.close()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.elements.append((tag, {name: value or "" for name, value in attrs}))

    def handle_data(self, data: str) -> None:
        self.words.append(data)

    def named(self, tag: str) -> list[dict[str, str]]:
        return [attrs for name, attrs in self.elements if name == tag]

    @property
    def text(self) -> str:
        return " ".join(" ".join(self.words).split())
