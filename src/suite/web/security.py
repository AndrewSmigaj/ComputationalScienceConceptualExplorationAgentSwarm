"""Against a press nobody made, and against a page of another site reaching this program.

Three rules, kept for every request before any page is made:

- The request names this computer as its host, so a page of another site cannot reach the program under a
  name of its own.
- A request that changes something comes from a page of this program: its origin is the program's own, and
  its form carries the token of this run, which only a page of the program can know. A form is the only
  shape such a request may have.
- Every answer says that the page may load nothing from outside, run no script written into it, and sit in
  no frame.
"""

from __future__ import annotations

import hmac
from collections.abc import Callable, Collection
from dataclasses import dataclass
from urllib.parse import parse_qs, urlsplit

from starlette.datastructures import Headers, MutableHeaders
from starlette.responses import Response
from starlette.types import ASGIApp, Message, Receive, Scope, Send

SAFE = frozenset({"GET", "HEAD"})
FORM = "application/x-www-form-urlencoded"
TOKEN = "token"
# More than any form of these pages holds.
MOST = 64 * 1024

HEADERS = (
    (
        "content-security-policy",
        "default-src 'none'; style-src 'self'; script-src 'self'; img-src 'self'; "
        "form-action 'self'; base-uri 'none'; frame-ancestors 'none'",
    ),
    ("x-content-type-options", "nosniff"),
    # Where a request came from is told to this program and to no other site. Told to nobody
    # ("no-referrer"), a browser sends the program's own forms as coming from "null", which is refused.
    ("referrer-policy", "same-origin"),
    ("cross-origin-resource-policy", "same-origin"),
    ("cross-origin-opener-policy", "same-origin"),
    # A page says how things stand now; a browser never shows a kept copy in its place.
    ("cache-control", "no-store"),
)

NOT_THIS_COMPUTER = "This program answers only under this computer’s own address."
ANOTHER_SITE = "This press came from another site, not from a page of this program. Nothing was changed."
NOT_A_FORM = (
    "A press reaches this program as a form of one of its pages, and this was none. Nothing was changed."
)
TOO_MUCH = "This form holds more than a form of these pages can. Nothing was changed."
NO_TOKEN = (
    "This press does not carry the mark of a page made since the program was last started. Nothing was "
    "changed. If the program was started again while the page was open: go back, load the page again, and "
    "press once more."
)


@dataclass(frozen=True)
class Refusal:
    status: int
    words: str


def _again(body: bytes, receive: Receive) -> Receive:
    """The request's body, already read here, handed to the page once more."""
    handed = False

    async def read() -> Message:
        nonlocal handed
        if handed:
            return await receive()
        handed = True
        return {"type": "http.request", "body": body, "more_body": False}

    return read


def _marked(send: Send) -> Send:
    async def marked(message: Message) -> None:
        if message["type"] == "http.response.start":
            headers = MutableHeaders(raw=message.setdefault("headers", []))
            for name, value in HEADERS:
                headers[name] = value
        await send(message)

    return marked


class Guard:
    """Stands in front of every page. `origins` are the addresses the program is opened under, `token` is
    the token of this run, and `refused` makes the answer to a request that is turned away."""

    def __init__(
        self, app: ASGIApp, *, origins: Collection[str], token: str, refused: Callable[[Refusal], Response]
    ) -> None:
        self.app = app
        self.origins = frozenset(origins)
        self.hosts = frozenset(urlsplit(origin).netloc for origin in origins)
        self.token = token.encode()
        self.refused = refused

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        headers = Headers(scope=scope)
        send = _marked(send)
        refusal = self._of_where_it_came_from(scope["method"], headers)
        if refusal is None and scope["method"] not in SAFE:
            body, refusal = await self._of_its_form(receive, headers)
            receive = _again(body, receive)
        if refusal is not None:
            await self.refused(refusal)(scope, receive, send)
            return
        await self.app(scope, receive, send)

    def _of_where_it_came_from(self, method: str, headers: Headers) -> Refusal | None:
        if headers.get("host", "") not in self.hosts:
            return Refusal(400, NOT_THIS_COMPUTER)
        if method in SAFE:
            return None
        origin, fetched = headers.get("origin"), headers.get("sec-fetch-site")
        if origin is not None and origin not in self.origins:
            return Refusal(403, ANOTHER_SITE)
        if fetched is not None and fetched != "same-origin":
            return Refusal(403, ANOTHER_SITE)
        return None

    async def _of_its_form(self, receive: Receive, headers: Headers) -> tuple[bytes, Refusal | None]:
        if headers.get("content-type", "").split(";")[0].strip().lower() != FORM:
            return b"", Refusal(415, NOT_A_FORM)
        body, more = b"", True
        while more:
            message = await receive()
            if message["type"] != "http.request":
                return b"", Refusal(400, NOT_A_FORM)
            body += message.get("body", b"")
            more = message.get("more_body", False)
            if len(body) > MOST:
                return b"", Refusal(413, TOO_MUCH)
        given = parse_qs(body, keep_blank_values=True).get(TOKEN.encode(), [])
        if len(given) != 1 or not hmac.compare_digest(given[0], self.token):
            return body, Refusal(403, NO_TOKEN)
        return body, None
