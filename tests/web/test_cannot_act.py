"""Guards: no page can act. The pages are served with everything that could act taken away, and answer."""

from __future__ import annotations

from functools import cached_property
from pathlib import Path
from typing import NoReturn
from urllib.parse import urlencode

import pytest
from starlette.testclient import TestClient

from suite.app import Suite
from suite.domain.desk import Kind
from suite.domain.shapes import written
from suite.views import site
from suite.web.app import build
from tests import opening, search
from tests.project import SET, Project, a_project
from tests.texts import MARK, NAME, on_disk
from tests.waiting import some_questions
from tests.web.conftest import FORM, ORIGIN, TOKEN, Markup

# Words nobody would write by chance, to look for in every file afterwards.
OWN_WORDS = "zanzibar-quokka-17"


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

    @cached_property
    def searching(self) -> NoReturn:
        _reached("what writes the steps of a run")


TRAPS = (
    "door",
    "checking",
    "critique",
    "rounds",
    "lab",
    "tracing",
    "claudes_desk",
    "text_keeper",
    "searching",
)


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
    # Every built page of an opening, and the page of one statement: an opening with no text yet, whose
    # one check nobody has run.
    of_opening = [site.opening_path("widgets", tab.key) for tab in site.TABS if tab.built]
    of_opening.append(site.statement_path("widgets", "C2"))
    of_opening += [
        f"{site.opening_path('widgets', site.IDEAS.key)}?view={view}" for view in ("map", "attempts")
    ]
    of_opening.append(site.idea_path("widgets", "I-2"))
    assert len(of_opening) == 11
    assert [client.get(address).status_code for address in of_opening] == [200] * len(of_opening)
    assert "never run" in Markup(client.get("/openings/widgets/evidence").text).text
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


def test_asking_for_the_checks_to_be_run_keeps_a_request_and_runs_none(
    project: Project, suite: NothingThatActs
) -> None:
    client = TestClient(build(suite.pages, (ORIGIN,), TOKEN), base_url=ORIGIN, follow_redirects=False)
    for what in ("run-stale", "run-all"):
        sent = urlencode({"token": TOKEN, "about": "checks:widgets", "what": what})
        pressed = client.post(site.REQUEST, content=sent, headers=FORM | {"origin": ORIGIN})
        assert (pressed.status_code, pressed.headers["location"]) == (
            303,
            "/openings/widgets/evidence#you-can",
        )
    # Two requests lie on the owner's desk, not sent. No check ran: its table was not written, no result
    # was added, and the page still says so.
    kept = Suite(project.root, project.home).desk_store.read().entries
    assert [(one.kind, one.what and one.what.id, one.sent, one.guards) for one in kept] == [
        (Kind.REQUEST, "run-stale", None, None),
        (Kind.REQUEST, "run-all", None, None),
    ]
    assert not (project.folder / "gears.json").exists()
    assert not (project.folder / "checks" / "results.jsonl").exists()
    page = Markup(client.get("/openings/widgets/evidence").text).text
    assert page.count("asked · not sent") == 2 and "never run" in page


def test_answers_and_notes_are_kept_and_sent_without_anything_that_acts_and_stay_out_of_the_project(
    project: Project, suite: NothingThatActs
) -> None:
    """The whole round of the owner's side: choose, note, take Claude's pick, send, take back. Nothing that
    can act is made, a yes to a question to another model asks none, and the owner's own words are written
    on their desk and nowhere in the project's folder, which is a public repository."""
    on_disk(project)
    questions = project.root / "desk" / "questions.json"
    questions.parent.mkdir()
    questions.write_text(written(some_questions()), encoding="utf-8")
    before = {path: path.read_bytes() for path in project.root.rglob("*") if path.is_file()}
    client = TestClient(build(suite.pages, (ORIGIN,), TOKEN), base_url=ORIGIN, follow_redirects=False)

    def press(address: str, **fields: str) -> int:
        sent = urlencode({"token": TOKEN} | fields)
        return client.post(address, content=sent, headers=FORM | {"origin": ORIGIN}).status_code

    assert press(site.ANSWER, question="look", choice="one-look", note=f"Yes. {OWN_WORDS}") == 303
    assert press(site.NOTE, place="line:widgets/answer/2", note=f"Plainer. {OWN_WORDS}") == 303
    assert press(site.NOTE, place="decided:rounded", note=f"Why down? {OWN_WORDS}") == 303
    assert press(site.PICKS) == 303
    assert press(site.SEND) == 303
    assert press(site.TAKE_BACK, entry="d-2") == 303
    assert press(site.ANSWER, question="colour", choice="red", note=OWN_WORDS) == 303
    assert press(site.CLEAR) == 303
    for address in (site.FOR_YOU.path, site.KEY.path, "/openings/widgets/text"):
        assert client.get(address).status_code == 200

    on_desk = Suite(project.root, project.home).desk_store.read().entries
    assert [(entry.id, entry.guards is not None) for entry in on_desk] == [
        ("d-1", True),
        ("d-3", False),
        ("d-4", False),
    ]
    assert OWN_WORDS in (project.home / "desk" / "desk.json").read_text(encoding="utf-8")
    after = {path: path.read_bytes() for path in project.root.rglob("*") if path.is_file()}
    assert after == before  # not one file of the project was written, added or removed
    assert not [path for path, held in after.items() if OWN_WORDS.encode() in held]


def test_moving_and_stopping_an_idea_is_kept_on_the_desk_and_the_record_of_ideas_is_not_written(
    project: Project, suite: NothingThatActs
) -> None:
    before = {path: path.read_bytes() for path in project.root.rglob("*") if path.is_file()}
    client = TestClient(build(suite.pages, (ORIGIN,), TOKEN), base_url=ORIGIN, follow_redirects=False)
    # The made-up opening's two ideas are in its text, so a stop is what the owner can press on them.
    stop = urlencode({"token": TOKEN, "about": "idea:widgets/I-1", "note": OWN_WORDS})
    pressed = client.post(site.STOP, content=stop, headers=FORM | {"origin": ORIGIN})
    assert (pressed.status_code, pressed.headers["location"]) == (303, "/openings/widgets/ideas/I-1#steer")
    (kept,) = Suite(project.root, project.home).desk_store.read().entries
    assert (kept.kind, kept.about.id, kept.note, kept.guards) == (
        Kind.STOP,
        "idea:widgets/I-1",
        OWN_WORDS,
        None,
    )
    assert kept.sent == kept.kept  # in force from the press
    page = Markup(client.get("/openings/widgets/ideas").text).text
    assert "Stopped by you" in page and OWN_WORDS in page
    lift = urlencode({"token": TOKEN, "about": "idea:widgets/I-1"})
    assert client.post(site.LIFT, content=lift, headers=FORM | {"origin": ORIGIN}).status_code == 303
    assert "Stopped by you" not in Markup(client.get("/openings/widgets/ideas").text).text
    # The owner's reason is on their desk and nowhere in the project: not one file of it was written,
    # the record of ideas included.
    assert OWN_WORDS in (project.home / "desk" / "desk.json").read_text(encoding="utf-8")
    after = {path: path.read_bytes() for path in project.root.rglob("*") if path.is_file()}
    assert after == before
    assert not [path for path, held in after.items() if OWN_WORDS.encode() in held]


def test_a_step_is_chosen_and_a_run_held_on_the_desk_and_no_record_of_the_search_is_written(
    project: Project, suite: NothingThatActs
) -> None:
    opening.on_disk(project)
    search.on_disk(project)
    run = search.going(search.IN_HAND).model_copy(update={"log": "log.md", "log_section": search.SECTION})
    project.store.write_exploration(SET, run)
    before = {path: path.read_bytes() for path in project.root.rglob("*") if path.is_file()}
    client = TestClient(build(suite.pages, (ORIGIN,), TOKEN), base_url=ORIGIN, follow_redirects=False)

    def press(address: str, *fields: tuple[str, str]) -> int:
        sent = urlencode([("token", TOKEN), *fields])
        return client.post(address, content=sent, headers=FORM | {"origin": ORIGIN}).status_code

    here = "/openings/widgets/exploration"
    assert client.get(f"{here}?technique={search.COLLIDE}&domain=weather").status_code == 200
    assert (
        press(site.STEP, ("opening", "widgets"), ("technique", search.COLLIDE), ("domain", "weather")) == 303
    )
    assert press(site.STOP, ("about", "run:widgets/1"), ("what", "pause")) == 303
    assert press(site.STOP, ("about", "run:widgets/1"), ("what", "stop"), ("note", OWN_WORDS)) == 303
    assert press(site.NOTE, ("place", "run:widgets/1"), ("note", OWN_WORDS)) == 303
    page = Markup(client.get(here).text).text
    assert (
        "Stopped by you" in page and OWN_WORDS in page and "From the opening: Two Pictures (weather)" in page
    )
    assert press(site.LIFT, ("about", "run:widgets/1")) == 303
    assert (
        press(site.STEP_OUT, ("opening", "widgets"), ("line", "From the opening: Two Pictures (weather)"))
        == 303
    )
    # The step in hand is still in hand and the run still going: holding a run and choosing a step are the
    # owner's words on their desk, and what they do to the run is Claude's to carry out.
    assert OWN_WORDS in (project.home / "desk" / "desk.json").read_text(encoding="utf-8")
    after = {path: path.read_bytes() for path in project.root.rglob("*") if path.is_file()}
    assert after == before
    assert not [path for path, held in after.items() if OWN_WORDS.encode() in held]
