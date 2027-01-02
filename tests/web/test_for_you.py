"""Guards: For you, served. Each press is a plain form with the token; it is kept, and the page shows it."""

from __future__ import annotations

from pathlib import Path
from urllib.parse import urlencode

import httpx2
import pytest
from starlette.testclient import TestClient

from suite.domain.desk import Kind
from suite.views import pages as refusals
from suite.views import site
from suite.web import forms
from tests.project import Project, a_project
from tests.support import Clock, MemoryDesk, SomeLooks, a_look
from tests.texts import on_disk, the_pages
from tests.waiting import HELPER, LOOK, SomeQuestions, an_ask, some_questions
from tests.web.conftest import FORM, ORIGIN, TOKEN, Browser, Markup

HOSTILE = '<script>alert(1)</script> "><img src=x onerror=alert(2)> {{ 7 * 191 }}'
PRESSES = {
    site.ANSWER: {"question": "colour", "choice": "red"},
    site.NOTE: {"place": "page:key", "note": "A note."},
    site.TAKE_BACK: {"entry": "d-1"},
    site.SEND: {},
    site.PICKS: {},
    site.CLEAR: {},
}


@pytest.fixture
def project(tmp_path: Path) -> Project:
    made = a_project(tmp_path)
    on_disk(made)
    return made


@pytest.fixture
def desk() -> MemoryDesk:
    return MemoryDesk()


@pytest.fixture
def client(project: Project, desk: MemoryDesk, browser: Browser) -> TestClient:
    questions = SomeQuestions(some_questions(an_ask(), LOOK, HELPER))
    return browser(the_pages(project, desk, SomeLooks(a_look(7)), Clock(), questions))


def press(client: TestClient, address: str, **fields: str) -> httpx2.Response:
    """A form of the page as a browser sends it."""
    sent = urlencode({"token": TOKEN} | fields)
    return client.post(address, content=sent, headers=FORM | {"origin": ORIGIN})


def led(answer: httpx2.Response) -> tuple[int, str]:
    return answer.status_code, answer.headers.get("location", "")


def forms_of(made: Markup) -> list[str]:
    return [one["action"] for one in made.named("form")]


def test_the_programs_own_address_leads_to_for_you(client: TestClient) -> None:
    assert led(client.get("/")) == (303, "/for-you")


def test_the_page_shows_each_question_as_a_plain_form_with_a_button_for_each_choice(
    client: TestClient,
) -> None:
    answer = client.get("/for-you")
    made = Markup(answer.text)
    assert answer.status_code == 200 and "For you · Research suite" in made.text
    assert "Which colour is the widget?" in made.text and "Blue hides the scratches." in made.text
    assert "Asked for now · 1" in made.text and "When you like · 2" in made.text
    assert "For you: 1 now · 2 when you like" in made.text
    # One form a question; with nothing kept, the page and each thing Claude decided have a note's form.
    assert forms_of(made) == [site.NOTE, *[site.ANSWER] * 3, site.NOTE, site.PICKS]
    assert all(one["method"] == "post" for one in made.named("form"))
    choices = [(one["name"], one["value"]) for one in made.named("button") if one.get("name") == "choice"]
    assert choices == [
        ("choice", "blue"),
        ("choice", "red"),
        ("choice", "not-now"),
        ("choice", "one-look"),
        ("choice", "read"),
        ("choice", "leave"),
    ]
    assert [one["value"] for one in made.named("button") if one.get("name") == "keep"] == [
        forms.KEEP_NOTE
    ] * 3
    tokens = [one["value"] for one in made.named("input") if one.get("name") == "token"]
    assert tokens == [TOKEN] * len(made.named("form"))
    # A yes to one of the three says on its choice from when it counts; nothing on the page is a script.
    assert made.text.count("so it can never arrive while Claude works alone") == 2
    assert "Claude’s pick is left out of that press for 1 question" in made.text
    assert not made.named("script") and not [one for _, one in made.elements if "style" in one]
    assert "Send to Claude" in made.text and site.SEND not in forms_of(made)  # nothing to send yet


def test_a_choice_a_note_and_send_go_through_the_forms_and_the_page_follows(
    client: TestClient, desk: MemoryDesk
) -> None:
    assert led(press(client, site.ANSWER, question="colour", choice="red", note="Not blue.")) == (
        303,
        "/for-you#ask-colour",
    )
    assert led(press(client, site.ANSWER, question="look", keep="note", note="In spring.")) == (
        303,
        "/for-you#ask-look",
    )
    assert led(press(client, site.NOTE, place="decided:rounded", note="Why down?")) == (
        303,
        "/for-you#decided-rounded",
    )
    assert [(entry.kind, entry.sent) for entry in desk.desk.entries] == [
        (Kind.ANSWER, None),
        (Kind.NOTE, None),
        (Kind.NOTE, None),
    ]
    made = Markup(client.get("/for-you").text)
    assert "answered · not sent" in made.text and "a note only · not sent" in made.text
    assert "Not sent: 1 answer, 2 notes · send" in made.text
    assert [one.get("aria-pressed") for one in made.named("button") if one.get("name") == "choice"][:2] == [
        None,
        "true",
    ]
    # The question with a note on it is drawn open, so the note is not hidden in a fold.
    assert [one.get("open") for one in made.named("details") if one.get("id", "").startswith("ask-")] == [
        "",
        None,
    ]
    assert (
        forms_of(made).count(site.TAKE_BACK) == 4
    )  # "Remove" on each of the three, and on the note in place
    assert {site.SEND, site.CLEAR, site.PICKS} <= set(forms_of(made))

    assert led(press(client, site.SEND)) == (303, "/for-you#sent")
    assert all(entry.sent is not None for entry in desk.desk.entries)
    made = Markup(client.get("/for-you").text)
    assert "Sent to Claude · 3" in made.text and "Nothing chosen or noted yet." in made.text
    assert "Not sent:" not in made.text and "For you: 2 when you like" in made.text
    assert forms_of(made).count(site.TAKE_BACK) == 3  # "Take it back" on each

    assert led(press(client, site.TAKE_BACK, entry="d-2")) == (303, "/for-you#sent")
    assert [entry.id for entry in desk.desk.entries] == ["d-1", "d-3"]


def test_claudes_pick_for_the_rest_and_clear_all_are_one_press_each(
    client: TestClient, desk: MemoryDesk
) -> None:
    assert led(press(client, site.PICKS)) == (303, "/for-you#yours")
    assert [(entry.about.id, entry.what.id if entry.what else "") for entry in desk.desk.entries] == [
        ("question:colour", "blue"),
        ("question:look", "not-now"),
    ]
    assert led(press(client, site.CLEAR)) == (303, "/for-you#yours")
    assert desk.desk.entries == ()


@pytest.mark.parametrize(
    ("address", "fields", "says"),
    [
        (site.ANSWER, {"question": "size", "choice": "red"}, refusals.NO_SUCH_QUESTION),
        (site.ANSWER, {"question": "colour", "choice": "green"}, refusals.NOT_A_CHOICE),
        (site.ANSWER, {"question": "colour"}, forms.NOT_THIS_FORM),
        (site.ANSWER, {"question": "colour", "choice": "red", "keep": "note"}, forms.NOT_THIS_FORM),
        (site.NOTE, {"place": "page:today", "note": "A note."}, refusals.NO_SUCH_PLACE),
        (site.NOTE, {"place": "https://elsewhere.example/", "note": "A note."}, refusals.NO_SUCH_PLACE),
        (site.NOTE, {"place": "page:key", "note": "  "}, refusals.EMPTY_NOTE),
        (site.NOTE, {"place": "page:key", "note": "x" * 2001}, refusals.NOTE_TOO_LONG),
        (site.NOTE, {"place": "page:key", "note": "A note.", "back": "/elsewhere"}, forms.NOT_THIS_FORM),
        (site.TAKE_BACK, {"entry": "d-7"}, refusals.NO_SUCH_ENTRY),
        (site.TAKE_BACK, {"entry": "d-7", "back": "https://elsewhere.example/"}, forms.NOT_THIS_FORM),
        (site.SEND, {"entry": "d-1"}, forms.NOT_THIS_FORM),
        (site.PICKS, {"question": "colour"}, forms.NOT_THIS_FORM),
        (site.CLEAR, {"all": "yes"}, forms.NOT_THIS_FORM),
    ],
)
def test_a_press_that_does_not_fit_is_refused_in_words_and_keeps_nothing(
    client: TestClient, desk: MemoryDesk, address: str, fields: dict[str, str], says: str
) -> None:
    answer = press(client, address, **fields)
    assert answer.status_code == 409 and says in Markup(answer.text).text
    assert "location" not in answer.headers and desk.desk.entries == ()


@pytest.mark.parametrize("address", list(PRESSES))
def test_no_press_gets_in_without_the_token_from_another_site_or_as_a_link(
    client: TestClient, desk: MemoryDesk, address: str
) -> None:
    fields = PRESSES[address]
    without = client.post(address, content=urlencode(fields), headers=FORM | {"origin": ORIGIN})
    wrong = client.post(address, content=urlencode({"token": "a-guess"} | fields), headers=FORM)
    elsewhere = client.post(
        address,
        content=urlencode({"token": TOKEN} | fields),
        headers=FORM | {"origin": "https://evil.example"},
    )
    assert [without.status_code, wrong.status_code, elsewhere.status_code] == [403, 403, 403]
    # A link, a picture or a script of another page can only ask for an address: that presses nothing.
    assert client.get(f"{address}?{urlencode({'token': TOKEN} | fields)}").status_code == 405
    assert desk.desk.entries == ()


def test_a_press_never_leads_anywhere_but_to_a_page_of_this_program(
    client: TestClient, desk: MemoryDesk
) -> None:
    sent = [
        press(client, site.NOTE, place="page:key", note="One."),
        press(client, site.NOTE, place="line:widgets/answer/2", note="Two."),
        press(client, site.ANSWER, question="colour", choice="red"),
        press(client, site.TAKE_BACK, entry="d-1", back="place"),
        press(client, site.TAKE_BACK, entry="d-2"),
        press(client, site.SEND),
        press(client, site.PICKS),
        press(client, site.CLEAR),
    ]
    assert [led(answer) for answer in sent] == [
        (303, "/key"),
        (303, "/openings/widgets/text#line-2"),
        (303, "/for-you#ask-colour"),
        (303, "/key"),
        (303, "/for-you#yours"),
        (303, "/for-you#sent"),
        (303, "/for-you#yours"),
        (303, "/for-you#yours"),
    ]


def test_a_note_shows_where_it_was_left_on_every_kind_of_page(client: TestClient) -> None:
    press(client, site.NOTE, place="page:key", note="On the key.")
    press(client, site.NOTE, place="line:widgets/answer/2", note="On line two.")
    key = Markup(client.get("/key").text)
    assert "On the key." in key.text and "Your note · not sent" in key.text
    assert {"class": "pagenote has", "id": "page-note"} in key.named("div")
    assert "On line two." not in key.text and "Not sent: 2 notes · send" in key.text
    text = Markup(client.get("/openings/widgets/text").text)
    assert "On line two." in text.text and "On the key." not in text.text
    assert {"class": "pagenote", "id": "page-note"} in text.named("div")  # folded: no note on this page
    mine = Markup(client.get("/for-you").text)
    assert "Note on The page “Key: marks and words”" in mine.text
    assert "Note on “The answer on gears”, line 2" in mine.text


def test_the_owners_words_and_the_records_words_stay_words(
    project: Project, desk: MemoryDesk, browser: Browser
) -> None:
    hostile = an_ask(question=HOSTILE, about=HOSTILE, why=HOSTILE, topic=HOSTILE)
    client = browser(the_pages(project, desk, questions=SomeQuestions(some_questions(hostile))))
    press(client, site.ANSWER, question="colour", choice="red", note=HOSTILE)
    press(client, site.NOTE, place="page:for-you", note=HOSTILE)
    for address in ("/for-you", "/key", "/openings/widgets/text"):
        answer = client.get(address)
        made = Markup(answer.text)
        assert answer.status_code == 200 and not made.named("script") and not made.named("img")
        assert "1337" not in answer.text and "onerror" not in {
            name for _, one in made.elements for name in one
        }
    assert Markup(client.get("/for-you").text).text.count("<script>alert(1)</script>") >= 5
    press(client, site.SEND)
    assert "<script>alert(1)</script>" in Markup(client.get("/for-you").text).text
