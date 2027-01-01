"""The pages, served: each address answers with what the views say, laid out by a template.

A template lays out and never decides: every word that depends on the records comes from a view. Every
value a template writes is escaped, whatever it holds, so words from a record, from the hub or from another
model stay words.
"""

from __future__ import annotations

import secrets
from collections.abc import Collection
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined
from starlette.applications import Starlette
from starlette.concurrency import run_in_threadpool
from starlette.middleware import Middleware
from starlette.requests import Request
from starlette.responses import HTMLResponse, RedirectResponse, Response
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles

from suite.views import site
from suite.views.pages import NoSuchPage, Pages, PressRefused
from suite.web import forms
from suite.web.security import TOKEN, Guard, Refusal

HERE = Path(__file__).resolve().parent
TEMPLATES, STATIC = HERE / "templates", HERE / "static"


def templates(token: str) -> Environment:
    """The templates, with escaping on for every one of them and a mistyped name an error, not a blank."""
    made = Environment(
        loader=FileSystemLoader(TEMPLATES),
        autoescape=True,
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    made.globals.update(static=site.STATIC, token_name=TOKEN, token=token)
    return made


def build(pages: Pages, origins: Collection[str], token: str = "") -> Starlette:
    """The program that serves the pages. `origins` are the addresses it will be opened under; a request
    under any other is refused. `token` is the token of this run, made here unless a test gives one."""
    token = token or secrets.token_urlsafe(32)
    made = templates(token)
    text_at = site.opening_path("{name}", site.TEXT.key)

    def page(template: str, status: int = 200, **said: object) -> Response:
        return HTMLResponse(made.get_template(template).render(**said), status_code=status)

    def nowhere(request: Request, error: Exception) -> Response:
        return page("nowhere.html", 404, frame=pages.nowhere())

    def refused(refusal: Refusal) -> Response:
        return page("refused.html", refusal.status, words=refusal.words)

    def home(request: Request) -> Response:
        first = site.first_built()
        return RedirectResponse(first.path, status_code=303) if first else nowhere(request, NoSuchPage())

    def key(request: Request) -> Response:
        return page("key.html", frame=pages.frame(site.KEY), key=pages.key())

    def text(request: Request) -> Response:
        frame, said = pages.text(request.path_params["name"])
        return page("text.html", frame=frame, page=said, action=request.url.path)

    async def press_text(request: Request) -> Response:
        """The owner's word on a text. The press is kept, and the page is shown again as it then stands."""
        name = request.path_params["name"]
        try:
            press = forms.yes_press(await request.body())
            await run_in_threadpool(pages.press_text, name, press.text, press.mark, press.choice, press.note)
        except (forms.NotAForm, PressRefused) as wrong:
            return page("refused.html", 409, words=str(wrong))
        return RedirectResponse(f"{request.url.path}#your-word", status_code=303)

    return Starlette(
        routes=[
            Route(site.HOME, home),
            Route(site.KEY.path, key),
            Route(text_at, text, methods=["GET"]),
            Route(text_at, press_text, methods=["POST"]),
            Mount(site.STATIC, StaticFiles(directory=STATIC), name="static"),
        ],
        middleware=[Middleware(Guard, origins=origins, token=token, refused=refused)],
        exception_handlers={404: nowhere, NoSuchPage: nowhere},
    )
