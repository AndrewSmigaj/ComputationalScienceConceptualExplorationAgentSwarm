"""Guards: the Text page, served. A press is a plain form; it is kept, and the page shows how things stand."""

from __future__ import annotations

from datetime import timedelta
from pathlib import Path
from urllib.parse import urlencode

import httpx2
import pytest
from starlette.testclient import TestClient

from suite.domain.texts import mark_of
from suite.views import site
from tests.project import Project, a_project
from tests.support import MemoryDesk, SomeLooks, a_look
from tests.texts import MARK, NAME, NOW, QUESTION_FILE, WORDS, a_text, on_disk, the_pages
from tests.web.conftest import FORM, ORIGIN, TOKEN, Browser, Markup

AT = "/openings/widgets/text"
HOSTILE = '<script>alert(1)</script> "><img src=x onerror=alert(2)> {{ 7 * 191 }}'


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
    return browser(the_pages(project, desk, SomeLooks(a_look(7))))


def press(client: TestClient, choice: str, note: str = "", **changed: str) -> httpx2.Response:
    """The form of the page as a browser sends it, with these fields in the place of the page's own."""
    fields = {"token": TOKEN, "text": NAME, "mark": MARK, "choice": choice, "note": note} | changed
    return client.post(AT, content=urlencode(fields), headers=FORM | {"origin": ORIGIN})


def sent(client: TestClient, fields: dict[str, str], origin: str = ORIGIN) -> httpx2.Response:
    return client.post(AT, content=urlencode(fields), headers=FORM | {"origin": origin})


def test_the_page_shows_the_text_its_conditions_and_the_owners_word(client: TestClient) -> None:
    answer = client.get(AT)
    made = Markup(answer.text)
    assert answer.status_code == 200
    assert "The answer on gears" in made.text and "Text · widgets · Research suite" in made.text
    assert "Ready when 9 of 10" in made.text and "when the hub is back" in made.text
    assert (
        "Your yes stands" in made.text and "Every widget of size n has at most n gears. [argued]" in made.text
    )
    assert "From the hub: another account’s words, shown as text only" in made.text
    # The exact text, in one block, as its file has it.
    assert WORDS in answer.text.replace("&#39;", "'")
    # The three choices are buttons of one plain form that names the text and the wording it showed.
    (form,) = [one for one in made.named("form") if one["action"] == AT]
    assert form["method"] == "post"
    hidden = {(one["name"], one["value"]) for one in made.named("input") if one.get("type") == "hidden"}
    assert {("token", TOKEN), ("text", NAME), ("mark", MARK)} <= hidden
    # Every other form of the page is the field of a note: on the page, or on one of the text's lines.
    assert {one["action"] for one in made.named("form")} == {AT, site.NOTE}
    buttons = [one for one in made.named("button") if one.get("name") == "choice"]
    assert [one["value"] for one in buttons] == ["stand", "take-back", "hold"]
    assert ["on" in one["class"].split() for one in buttons] == [True, False, False]
    assert {"class": "pill dashed", "href": AT} in [
        {"class": one.get("class", ""), "href": one.get("href", "")} for one in made.named("a")
    ]
    assert not made.named("script") and not [one for _, one in made.elements if "style" in one]


def test_taking_the_yes_back_is_kept_and_the_page_the_bar_and_the_list_say_so(
    client: TestClient, desk: MemoryDesk
) -> None:
    answer = press(client, "take-back", "Not yet.")
    assert (answer.status_code, answer.headers["location"]) == (303, f"{AT}#your-word")
    (entry,) = desk.desk.entries
    assert entry.what is not None and (entry.what.id, entry.note) == ("take-back", "Not yet.")
    made = Markup(client.get(AT).text)
    assert "Your yes is taken back: nothing will be posted" in made.text
    assert "Ready when 8 of 10" in made.text and "waits for you" in made.text
    assert made.text.count("your yes does not stand · not posted") == 2  # the opening's line, and the list
    assert "1 text waits" not in made.text
    choices = [one for one in made.named("button") if one.get("name") == "choice"]
    assert [one.get("aria-pressed") for one in choices] == [None, "true", None]
    assert "Not yet." in made.text  # their note, in the field


def test_my_yes_stands_undoes_a_stop_and_says_from_when_it_counts(
    client: TestClient, desk: MemoryDesk
) -> None:
    press(client, "hold", "Why 3?")
    assert (
        "Your yes is on hold: nothing is posted until you say yes again" in Markup(client.get(AT).text).text
    )
    assert press(client, "stand").status_code == 303
    made = Markup(client.get(AT).text)
    assert "Your yes stands again: it counts from your next message to Claude" in made.text
    assert "counts from your next message to Claude" in made.text and "Why 3?" not in made.text
    desk.wrote_at = NOW + timedelta(days=365)  # the owner writes to Claude, after the press
    assert "Ready when 9 of 10" in Markup(client.get(AT).text).text


@pytest.mark.parametrize(
    ("changed", "says"),
    [
        ({"mark": "another-wording"}, "The text has changed since the page you pressed on was made"),
        ({"choice": "post-it-now"}, "This press names none of the page’s choices"),
        ({"note": "x" * 2001}, "A note holds at most 2,000 characters"),
    ],
)
def test_a_press_that_does_not_fit_is_refused_in_words_and_keeps_nothing(
    client: TestClient, desk: MemoryDesk, changed: dict[str, str], says: str
) -> None:
    answer = press(client, **({"choice": "hold"} | changed))
    assert answer.status_code == 409
    assert says in Markup(answer.text).text and "Refused" in answer.text
    assert desk.desk.entries == ()


def test_a_form_the_page_does_not_send_and_a_press_without_the_token_are_refused(
    client: TestClient, desk: MemoryDesk
) -> None:
    fields = {"token": TOKEN, "text": NAME, "mark": MARK, "choice": "hold"}
    extra = sent(client, fields | {"post": "1"})
    assert (extra.status_code, "not the form this page sends" in extra.text) == (409, True)
    assert sent(client, {name: held for name, held in fields.items() if name != "mark"}).status_code == 409
    assert sent(client, {name: held for name, held in fields.items() if name != "token"}).status_code == 403
    assert sent(client, fields, origin="http://elsewhere.example").status_code == 403
    nobody = client.post("/openings/nobody/text", content=urlencode(fields), headers=FORM)
    assert nobody.status_code == 404
    assert desk.desk.entries == ()


def test_words_of_the_text_the_hub_and_a_note_stay_words(project: Project, browser: Browser) -> None:
    (project.folder / QUESTION_FILE).write_text(HOSTILE, encoding="utf-8")
    words = WORDS.replace("Not covered:", f"Not covered: {HOSTILE}")
    on_disk(project, a_text(words, title=HOSTILE), words)
    (project.folder / QUESTION_FILE).write_text(HOSTILE, encoding="utf-8")
    desk = MemoryDesk()
    client = browser(the_pages(project, desk))
    assert press(client, "hold", HOSTILE, mark=mark_of(words)).status_code == 303
    made = Markup(client.get(AT).text)
    assert made.text.count(HOSTILE) >= 4  # the title, the line, the whole text, the question, the note
    assert not made.named("script") and not made.named("img")
    assert not [name for _, attrs in made.elements for name in attrs if name.startswith("on")]
    assert "1337" not in made.text
    assert Markup(client.get(site.KEY.path).text).text.count("1337") == 0
