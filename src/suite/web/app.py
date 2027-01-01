"""The pages, served: each address answers with what the views say, laid out by a template.

A template lays out and never decides: every word that depends on the records comes from a view. Every
value a template writes is escaped, whatever it holds, so words from a record, from the hub or from another
model stay words.
"""

from __future__ import annotations

import secrets
from collections.abc import Awaitable, Callable, Collection
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined
from starlette.applications import Starlette
from starlette.concurrency import run_in_threadpool
from starlette.middleware import Middleware
from starlette.requests import Request
from starlette.responses import HTMLResponse, RedirectResponse, Response
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles

from suite.views import exploration as exploration_view
from suite.views import ideas as ideas_view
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
    made.globals.update(static=site.STATIC, token_name=TOKEN, token=token, site=site)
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

    def for_you(request: Request) -> Response:
        frame, said = pages.for_you()
        return page("for_you.html", frame=frame, page=said)

    def pressed(press: Callable[[bytes], str]) -> Callable[[Request], Awaitable[Response]]:
        """An address a form of the owner's is sent to. `press` reads the form, hands the press to the
        pages and says which page shows what it did; the browser is sent there. A press that does not fit
        changes nothing, and the page says why."""

        async def taken(request: Request) -> Response:
            body = await request.body()
            try:
                back = await run_in_threadpool(press, body)
            except (forms.NotAForm, PressRefused) as wrong:
                return page("refused.html", 409, words=str(wrong))
            return RedirectResponse(back, status_code=303)

        return taken

    def answer(body: bytes) -> str:
        press = forms.answer_press(body)
        return pages.press_answer(press.question, press.choice, press.note)

    def note(body: bytes) -> str:
        press = forms.note_press(body)
        return pages.press_note(press.place, press.note)

    def take_back(body: bytes) -> str:
        press = forms.take_back_press(body)
        return pages.press_take_back(press.entry, press.to_place)

    def ask(body: bytes) -> str:
        press = forms.request_press(body)
        return pages.press_request(press.about, press.what)

    def bare(press: Callable[[], str]) -> Callable[[bytes], str]:
        def taken(body: bytes) -> str:
            forms.bare_press(body)
            return press()

        return taken

    def text(request: Request) -> Response:
        frame, said = pages.text(request.path_params["name"])
        return page("text.html", frame=frame, page=said, action=request.url.path)

    def summary(request: Request) -> Response:
        frame, said = pages.summary(request.path_params["name"])
        return page("summary.html", frame=frame, page=said)

    def statements(request: Request) -> Response:
        narrowed = forms.statements_filter(request.url.query)
        frame, said = pages.statements(
            request.path_params["name"], narrowed.trusted, narrowed.idea, narrowed.search
        )
        return page("statements.html", frame=frame, page=said)

    def statement(request: Request) -> Response:
        frame, said = pages.statement(request.path_params["name"], request.path_params["claim"])
        return page("statement.html", frame=frame, page=said)

    def ideas(request: Request) -> Response:
        """The ideas of an opening, in the view its address names: ranked, the map, or the attempts."""
        name = request.path_params["name"]
        asked = forms.ideas_asked(request.url.query)
        said: object
        if asked.view == ideas_view.MAP:
            frame, said = pages.ideas_map(name)
            template = "ideas_map.html"
        elif asked.view == ideas_view.ATTEMPTS:
            frame, said = pages.attempts(name, asked.domain)
            template = "ideas_board.html"
        else:
            query = ideas_view.Query(
                start=asked.start,
                domain=asked.domain,
                technique=asked.technique,
                stage=asked.stage,
                search=asked.search,
                shown=asked.shown,
            )
            frame, said = pages.ideas(name, query)
            template = "ideas.html"
        return page(template if said is not None else "ideas_none.html", frame=frame, page=said)

    def idea(request: Request) -> Response:
        frame, said = pages.idea(request.path_params["name"], request.path_params["idea"])
        return page("idea.html", frame=frame, page=said)

    def stop(body: bytes) -> str:
        press = forms.stop_press(body)
        return pages.press_stop(press.about, press.reason, press.what)

    def _building(asked: forms.StepAsked) -> exploration_view.Building:
        return exploration_view.Building(start=asked.start, chain=asked.chain, domains=asked.domains)

    def exploration(request: Request) -> Response:
        """How the search on an opening has gone, with the step its address says is being built."""
        asked = _building(forms.step_asked(request.url.query))
        frame, said = pages.exploration(request.path_params["name"], asked)
        template = "exploration.html" if said is not None else "exploration_none.html"
        return page(template, frame=frame, page=said)

    def step(body: bytes) -> str:
        press = forms.step_press(body)
        return pages.press_step(press.opening, _building(press.step))

    def step_out(body: bytes) -> str:
        press = forms.step_out_press(body)
        return pages.press_step_out(press.opening, press.line)

    def lift(body: bytes) -> str:
        return pages.press_lift(forms.lift_press(body).about)

    def evidence(request: Request) -> Response:
        frame, said = pages.evidence(request.path_params["name"])
        return page("evidence.html", frame=frame, page=said)

    def feedback(request: Request) -> Response:
        frame, said = pages.feedback(request.path_params["name"])
        return page("feedback.html", frame=frame, page=said)

    async def press_text(request: Request) -> Response:
        """The owner's word on a text. The press is kept, and the page is shown again as it then stands."""
        name = request.path_params["name"]

        def yes(body: bytes) -> str:
            press = forms.yes_press(body)
            return pages.press_text(name, press.text, press.mark, press.choice, press.note)

        return await pressed(yes)(request)

    def post(path: str, press: Callable[[bytes], str]) -> Route:
        return Route(path, pressed(press), methods=["POST"])

    def tab(one: site.Tab, shows: Callable[[Request], Response]) -> Route:
        return Route(site.opening_path("{name}", one.key), shows, methods=["GET"])

    return Starlette(
        routes=[
            Route(site.HOME, home),
            Route(site.KEY.path, key),
            Route(site.FOR_YOU.path, for_you),
            post(site.ANSWER, answer),
            post(site.SEND, bare(pages.press_send)),
            post(site.PICKS, bare(pages.press_picks)),
            post(site.CLEAR, bare(pages.press_clear)),
            post(site.TAKE_BACK, take_back),
            post(site.NOTE, note),
            post(site.REQUEST, ask),
            post(site.STOP, stop),
            post(site.LIFT, lift),
            post(site.STEP, step),
            post(site.STEP_OUT, step_out),
            tab(site.SUMMARY, summary),
            tab(site.STATEMENTS, statements),
            Route(site.statement_path("{name}", "{claim}"), statement, methods=["GET"]),
            tab(site.EXPLORATION, exploration),
            tab(site.IDEAS, ideas),
            Route(site.IDEA, idea, methods=["GET"]),
            tab(site.EVIDENCE, evidence),
            tab(site.FEEDBACK, feedback),
            Route(text_at, text, methods=["GET"]),
            Route(text_at, press_text, methods=["POST"]),
            Mount(site.STATIC, StaticFiles(directory=STATIC), name="static"),
        ],
        middleware=[Middleware(Guard, origins=origins, token=token, refused=refused)],
        exception_handlers={404: nowhere, NoSuchPage: nowhere},
    )
