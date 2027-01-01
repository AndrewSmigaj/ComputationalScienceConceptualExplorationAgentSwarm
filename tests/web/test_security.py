"""Guards: a press nobody made. Without this run's token, or from another site, a request changes nothing."""

from __future__ import annotations

import httpx2
import pytest
from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.requests import Request
from starlette.responses import PlainTextResponse, Response
from starlette.routing import Route
from starlette.testclient import TestClient

from suite.views import site
from suite.web import security
from suite.web.security import Guard, Refusal
from tests.web.conftest import FORM, ORIGIN, TOKEN, Markup

GOOD = f"token={TOKEN}&note=hello"
# An address of the program that answers a browser and takes no press: past the guard, it says so itself.
NO_PRESS_HERE = 405


def press(
    client: TestClient, body: str = GOOD, address: str = site.KEY.path, **headers: str
) -> httpx2.Response:
    return client.post(address, content=body, headers=FORM | headers)


def test_a_press_from_a_page_of_this_run_gets_past_the_guard(client: TestClient) -> None:
    assert press(client).status_code == NO_PRESS_HERE
    assert press(client, origin=ORIGIN, **{"sec-fetch-site": "same-origin"}).status_code == NO_PRESS_HERE


@pytest.mark.parametrize(
    "body",
    [
        "note=hello",  # no token at all
        "token=&note=hello",
        "token=the-token-of-another-run&note=hello",
        f"token={TOKEN}x",
        f"token={TOKEN}&token={TOKEN}",  # said twice: which one would a page mean?
        f"note=token={TOKEN}",  # the token inside another field
        "token=%FF%FE",
    ],
)
def test_a_press_without_the_token_of_this_run_is_refused(client: TestClient, body: str) -> None:
    answer = press(client, body, origin=ORIGIN)
    assert answer.status_code == 403
    assert "does not carry the mark of a page" in Markup(answer.text).text


@pytest.mark.parametrize(
    "headers",
    [
        {"origin": "http://localhost:9999"},  # another program on this computer
        {"origin": "https://example.org"},
        {"origin": "null"},  # a page that hides where it is from
        {"sec-fetch-site": "cross-site"},
        {"sec-fetch-site": "same-site"},
        {"origin": ORIGIN, "sec-fetch-site": "cross-site"},
    ],
)
def test_a_press_from_another_site_is_refused_even_with_the_token(
    client: TestClient, headers: dict[str, str]
) -> None:
    answer = press(client, **headers)
    assert answer.status_code == 403
    assert "came from another site" in Markup(answer.text).text


@pytest.mark.parametrize("host", ["example.org", "localhost:9999", "evil.localhost:8765", ""])
def test_a_request_under_another_name_than_this_computers_is_refused(client: TestClient, host: str) -> None:
    for answer in (client.get(site.KEY.path, headers={"host": host}), press(client, host=host)):
        assert answer.status_code == 400
        assert "only under this computer’s own address" in Markup(answer.text).text


def test_a_press_that_is_not_a_form_or_holds_too_much_is_refused(client: TestClient) -> None:
    as_json = client.post(site.KEY.path, json={"token": TOKEN})
    as_text = client.post(site.KEY.path, content=GOOD, headers={"content-type": "text/plain"})
    assert (as_json.status_code, as_text.status_code) == (415, 415)
    too_much = press(client, GOOD + "&note=" + "x" * security.MOST)
    assert too_much.status_code == 413


def test_other_ways_of_changing_something_are_held_to_the_same_rules(client: TestClient) -> None:
    for method in ("PUT", "PATCH", "DELETE"):
        assert client.request(method, site.KEY.path, content="note=hello", headers=FORM).status_code == 403
        assert client.request(method, site.KEY.path, content=GOOD, headers=FORM).status_code == NO_PRESS_HERE


def test_the_browser_is_told_to_name_this_program_as_the_origin_of_its_own_forms() -> None:
    """Told to say nothing of where a request came from, a browser sends this program's own forms as
    coming from "null", and the guard refuses them: every press failed in a real browser."""
    assert dict(security.HEADERS)["referrer-policy"] == "same-origin"


def test_a_refusal_is_a_page_of_its_own_and_carries_the_same_headers(client: TestClient) -> None:
    answer = press(client, "note=hello")
    made = Markup(answer.text)
    assert "Refused" in made.text and not made.named("nav")
    for name, value in security.HEADERS:
        assert answer.headers[name] == value


def guarded(seen: list[str]) -> TestClient:
    """A page that takes a press, behind the guard: it keeps what the form said."""

    async def take(request: Request) -> Response:
        seen.append((await request.body()).decode())
        return PlainTextResponse("taken")

    def refused(refusal: Refusal) -> Response:
        return PlainTextResponse(refusal.words, status_code=refusal.status)

    guard = Middleware(Guard, origins=(ORIGIN,), token=TOKEN, refused=refused)
    app = Starlette(routes=[Route("/take", take, methods=["POST"])], middleware=[guard])
    return TestClient(app, base_url=ORIGIN)


def test_a_press_that_is_let_through_reaches_its_page_whole_and_a_refused_one_never_does() -> None:
    seen: list[str] = []
    client = guarded(seen)
    assert press(client, GOOD, "/take", origin=ORIGIN).text == "taken"
    assert seen == [GOOD]
    assert press(client, "note=hello", "/take").status_code == 403
    assert press(client, GOOD, "/take", origin="https://example.org").status_code == 403
    assert seen == [GOOD]
