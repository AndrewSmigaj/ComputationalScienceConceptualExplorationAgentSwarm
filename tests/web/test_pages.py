"""Guards: the served pages. Every address answers; words from a record stay words; nothing from outside."""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from starlette.routing import Mount, Route
from starlette.testclient import TestClient

from suite.views import frame, site
from suite.views.frame import OpeningLine, Pill
from suite.views.pages import Pages
from suite.views.site import Tab
from suite.web import app
from suite.web.security import HEADERS
from tests.support import SomeLooks, SomeOpenings, an_opening
from tests.web.conftest import Browser, Markup

BUILT = [page for page in site.PAGES if page.built]
# Text that would be markup, a script or a way out of an attribute, were it ever written unescaped.
HOSTILE = (
    "<script>alert(1)</script>",
    '"><img src=x onerror=alert(2)>',
    "</title><svg onload=alert(3)>",
    "{{ 1337 * 3 }}{% include 'refused.html' %}",
    "javascript:alert(4)",
)


@pytest.mark.parametrize("page", BUILT, ids=[page.key for page in BUILT])
def test_every_built_page_of_the_map_answers_under_its_own_name(client: TestClient, page: site.Page) -> None:
    answer = client.get(page.path)
    assert answer.status_code == 200
    assert answer.headers["content-type"].startswith("text/html")
    made = Markup(answer.text)
    assert f"{page.label} · Research suite" in made.text
    assert {"class": "on", "href": page.path} in made.named("a")


def test_every_address_the_program_knows_is_a_page_of_the_map(pages: Pages) -> None:
    routes = app.build(pages, ("http://localhost:1",)).routes
    served = [route.path for route in routes if isinstance(route, Route | Mount)]
    assert len(served) == len(routes)
    tabs = {site.opening_path("{name}", tab.key) for tab in site.TABS if tab.built}
    read = {site.HOME, site.STATIC, site.STATEMENT, site.IDEA, *(page.path for page in BUILT), *tabs}
    assert set(served) == read | set(site.PRESSES)
    # A press goes to an address of its own, or to the page it is made on: that one is served twice, once
    # to be read and once for what the owner presses on it. Nothing else takes a form.
    pressed = [route.path for route in routes if isinstance(route, Route) and "POST" in (route.methods or ())]
    twice = [path for path in set(served) if served.count(path) == 2]
    assert sorted(pressed) == sorted([*site.PRESSES, *twice]) and set(twice) <= tabs
    only_read = [route for route in routes if isinstance(route, Route) and route.path not in pressed]
    assert all(route.methods == {"GET", "HEAD"} for route in only_read)


def test_the_programs_own_address_leads_to_the_first_built_page(client: TestClient) -> None:
    answer = client.get("/")
    first = site.first_built()
    assert first is not None
    assert (answer.status_code, answer.headers["location"]) == (303, first.path)


@pytest.mark.parametrize(
    "address",
    [
        "/no-such-page",
        "/openings/widgets/no-such-tab",  # no page of an opening
        "/openings/widgets/ideas/I-9",
        "/openings/nobody/ideas",
        "/openings/nobody/text",
        "/openings/nobody/summary",
        "/openings/widgets/statements/C9",
        "/static/no.css",
    ],
)
def test_an_address_with_nothing_behind_it_says_so_inside_the_frame(client: TestClient, address: str) -> None:
    answer = client.get(address)
    made = Markup(answer.text)
    assert answer.status_code == 404
    assert "Nothing is at this address" in made.text
    assert {"href": "/key"} in made.named("a")


def test_the_frame_shows_the_openings_the_hubs_state_and_what_is_not_built(client: TestClient) -> None:
    made = Markup(client.get(site.KEY.path).text)
    assert "Gears" in made.text and "The hub is switched off" in made.text
    hub = next(one for one in made.named("span") if "dashed" in one.get("class", ""))
    assert hub["title"] == "Found switched off at each look since 2 Jan. Last looked: 2 Jan, 07:00."
    grey = [one for one in made.named("a") if "off" in one.get("class", "").split()]
    assert grey and all("href" not in one and one["title"] == site.NOT_BUILT for one in grey)
    assert len(grey) == len([page for page in site.PAGES if not page.built])
    # The one opening leads to its first built page.
    assert {"class": "op", "href": "/openings/widgets/summary"} in made.named("a")
    # For you, in the bar: the one question for the owner is none of these records'.
    assert {"class": "pill you", "href": "/for-you"} in made.named("a")


def test_the_style_sheet_is_served_from_the_program_itself(client: TestClient) -> None:
    answer = client.get("/static/app.css")
    assert answer.status_code == 200
    assert answer.headers["content-type"].startswith("text/css")
    assert not re.search(r"url\(|@import|https?:", answer.text)


def test_the_key_draws_every_trust_word_and_explains_every_word(client: TestClient, pages: Pages) -> None:
    answer = client.get(site.KEY.path)
    made = Markup(answer.text)
    key = pages.key()
    for one in key.trust:
        assert {"class": f"f-{one.mark.colour}"} in made.named("i")
        assert one.holds in made.text
    for word, means in key.words:
        assert word in made.text and means in made.text
    assert f"{len(key.words)} words" in made.text
    assert not re.search(r"\blens(es)?\b", made.text, flags=re.IGNORECASE)


def hostile_pages(text: str) -> Pages:
    return Pages(SomeOpenings(an_opening("widgets", text)), SomeLooks(broken=text))


@pytest.mark.parametrize("text", HOSTILE)
@pytest.mark.parametrize("address", [site.KEY.path, "/nowhere"])
def test_words_from_a_record_stay_words_whatever_they_hold(browser: Browser, text: str, address: str) -> None:
    answer = browser(hostile_pages(text)).get(address)
    made = Markup(answer.text)
    # The words are on the page as words: in the side bar, and in what the hub's pill says.
    assert text in made.text
    assert any(one.get("title") == text for one in made.named("span"))
    # And they made nothing: no element, no handler, no address, and no template ran on them.
    assert not made.named("script") and not made.named("img") and not made.named("svg")
    assert not [name for _, attrs in made.elements for name in attrs if name.startswith("on")]
    assert not [one for one in made.named("a") if "javascript" in one.get("href", "")]
    assert "4011" not in made.text and "Refused" not in made.text


def test_the_key_has_one_name_in_the_bar_in_the_side_bar_and_on_its_page(client: TestClient) -> None:
    # A critic met "Key" in the bar and "Marks and words" in the side bar and took them for two pages.
    answer = client.get(site.KEY.path).text
    assert site.KEY.label == "Key: marks and words" and f"<h1>{site.KEY.label}</h1>" in answer
    made = Markup(answer)
    assert {"class": "pill", "href": site.KEY.path} in made.named("a")  # the bar's short way to it
    assert {"class": "on", "href": site.KEY.path} in made.named("a")  # its entry of the side bar


def test_the_key_says_what_the_pages_say(client: TestClient, pages: Pages) -> None:
    # A critic found the key saying other than the pages it explains (2027-01-02): levels written out
    # where the pages write L1 to L7; a check's sample that was its own description; Claude running a
    # check again by itself with no word of the press on Evidence; and "waits, for you" under the dashed
    # mark with no word on what then is violet.
    made = Markup(client.get(site.KEY.path).text)
    assert "L1 to L7" in made.text and "Level 1" not in made.text
    assert "what it settles A check" not in made.text  # the sample is a name, as Evidence shows one
    again = dict(pages.key().by_itself)["Runs a check again"]
    assert "Evidence" in again and "out of date" in again
    dashed = made.text[made.text.index("A dashed outline") : made.text.index("A violet chip")]
    assert "for your yes" in dashed and "to be sent" in dashed and "violet" in dashed


def test_an_opening_drawn_through_the_frame_has_its_line_and_its_tabs() -> None:
    tabs = (Tab("summary", "Summary"), Tab("text", "Text", built=True))
    opening = OpeningLine(name="widgets", title="<b>How many gears?</b>", brief="Gears")
    drawn = frame.of_opening(opening, tabs[1], (opening,), Pill("The hub is on", ""), tabs=tabs)
    made = Markup(app.templates("t").get_template("base.html").render(frame=drawn))
    assert "Opening <b>How many gears?</b>" in made.text
    assert {"class": "on", "href": "/openings/widgets/text"} in made.named("a")  # its tab
    assert {"class": "off", "title": site.NOT_BUILT} in made.named("span")  # a tab not built
    assert {"class": "op on", "href": "/openings/widgets/text"} in made.named("a")
    assert "Text · Gears · Research suite" in made.text


def test_every_answer_says_what_the_page_may_load_and_that_it_is_not_to_be_kept(client: TestClient) -> None:
    for address in (site.KEY.path, "/", "/no-such-page", "/static/app.css"):
        answer = client.get(address)
        for name, value in HEADERS:
            assert answer.headers[name] == value, (address, name)
    policy = dict(HEADERS)["content-security-policy"]
    assert "default-src 'none'" in policy and "'unsafe-inline'" not in policy and "http" not in policy


def test_no_template_switches_escaping_off_carries_a_script_or_a_style_or_loads_from_outside() -> None:
    templates = sorted(Path(app.TEMPLATES).glob("*.html"))
    assert templates
    for path in templates:
        text = path.read_text(encoding="utf-8")
        code = re.sub(r"\{#.*?#\}", "", text, flags=re.DOTALL)
        for banned in (
            r"\|\s*safe",
            r"autoescape",
            r"Markup",
            r"<script",
            r"\sstyle\s*=",
            r"\son\w+\s*=",
            r"https?:",
        ):
            assert not re.search(banned, code), f"{path.name}: {banned}"
    made = app.templates("t")
    assert made.autoescape is True
