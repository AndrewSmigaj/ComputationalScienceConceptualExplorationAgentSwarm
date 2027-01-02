"""Guards: the pages of ideas, served. A move is a request, a stop holds at once, no record is written."""

from __future__ import annotations

from pathlib import Path
from urllib.parse import urlencode

import httpx2
import pytest
from starlette.testclient import TestClient

from suite.domain.desk import Kind
from suite.views import site
from tests.opening import on_disk, the_pages
from tests.project import SET, Project, a_project
from tests.support import MemoryDesk
from tests.views.test_ideas import hundreds, wider
from tests.web.conftest import FORM, ORIGIN, TOKEN, Browser, Markup

AT = "/openings/widgets"
IDEAS = f"{AT}/ideas"
PAGES = {
    "ideas": "Ideas",
    "ideas?view=map": "Ideas",
    "ideas?view=attempts": "Ideas",
    "ideas?domain=weather&stage=not+worked+on&q=idea": "Ideas",
    "ideas/I-3": "Idea 3",
    "ideas/I-1": "Count the gears",
}


@pytest.fixture
def project(tmp_path: Path) -> Project:
    made = a_project(tmp_path)
    on_disk(made)
    made.store.write_ideas(SET, wider())
    return made


@pytest.fixture
def desk() -> MemoryDesk:
    return MemoryDesk()


@pytest.fixture
def client(project: Project, desk: MemoryDesk, browser: Browser) -> TestClient:
    return browser(the_pages(project, desk))


def press(client: TestClient, address: str, **fields: str) -> httpx2.Response:
    sent = urlencode({"token": TOKEN} | fields)
    return client.post(address, content=sent, headers=FORM | {"origin": ORIGIN})


def hidden(made: Markup) -> list[tuple[str, str]]:
    return [(one["name"], one["value"]) for one in made.named("input") if one.get("type") == "hidden"]


@pytest.mark.parametrize(("page", "heading"), PAGES.items(), ids=list(PAGES))
def test_each_page_of_ideas_answers_inside_the_frame_with_no_style_or_script_of_its_own(
    client: TestClient, page: str, heading: str
) -> None:
    answer = client.get(f"{AT}/{page}")
    made = Markup(answer.text)
    assert answer.status_code == 200
    assert heading in [" ".join(words.split()) for words in made.words]
    assert "Gears · Research suite" in made.text and "cannot be read" not in made.text
    assert not [
        one for _, one in made.elements if "style" in one or any(name.startswith("on") for name in one)
    ]
    assert not made.named("style") and all(one.get("src") for one in made.named("script"))
    # Every form is a press the program knows, a note, or the page's own filter; a press carries the token.
    known = {site.NOTE, site.REQUEST, site.TAKE_BACK, site.STOP, site.LIFT, IDEAS}
    forms = made.named("form")
    assert {one["action"] for one in forms} <= known
    posts = [one for one in forms if one.get("method") == "post"]
    tokens = [one for one in made.named("input") if one.get("name") == "token"]
    assert len(tokens) == len(posts) and all(one["value"] == TOKEN for one in tokens)


def test_the_opening_leads_to_its_ideas_and_the_ranked_list_to_each_ideas_page(client: TestClient) -> None:
    summary = Markup(client.get(f"{AT}/summary").text)
    links = [one.get("href", "") for one in summary.named("a")]
    assert IDEAS in links and f"{IDEAS}/I-3" in links  # the tab and the tile; the first idea to work on
    assert "To work on next, in order" in summary.text and "the first 3 of 3" in summary.text
    made = Markup(client.get(IDEAS).text)
    for idea in ("I-1", "I-2", "I-3", "I-4", "I-5", "I-6"):
        assert f"{IDEAS}/{idea}" in [one.get("href", "") for one in made.named("a")]
    assert "Candidates to work on · 3" in made.text and "Candidates in a text · 2" in made.text
    assert "Set aside · 1" in made.text and "6 ideas from run 1" in made.text
    assert [one["href"] for one in made.named("a") if one.get("href", "").startswith(f"{IDEAS}?view=")] == [
        f"{IDEAS}?view=map",
        f"{IDEAS}?view=attempts",
    ]
    # A statement names the idea it came from, and leads to it.
    statements = Markup(client.get(f"{AT}/statements").text)
    assert f"{IDEAS}/I-1" in [one.get("href", "") for one in statements.named("a")]


def test_the_map_is_one_drawing_with_every_idea_and_statement_and_no_style_of_its_own(
    client: TestClient,
) -> None:
    made = Markup(client.get(f"{IDEAS}?view=map").text)
    (drawn,) = made.named("svg")
    assert (
        drawn["class"] == "map"
        and drawn["aria-label"] == "From 2 domains to 6 ideas, to 3 statements, to the text"
    )
    classes = [one.get("class", "") for one in made.named("rect")]
    assert (classes.count("idea"), classes.count("claim") + classes.count("claim ringed")) == (6, 3)
    assert classes.count("claim ringed") == 2 and classes.count("thetext") == 1
    assert len(made.named("path")) == 11 and all(
        one["class"].startswith("link ") for one in made.named("path")
    )
    links = [one.get("href", "") for one in made.named("a")]
    assert f"{IDEAS}/I-4" in links and f"{AT}/statements/C3" in links and f"{AT}/text" in links
    assert "BORROWED FROM" in made.text and "from no idea of the run" in made.text


def test_the_attempts_have_a_column_for_every_stage_and_a_card_for_every_idea(client: TestClient) -> None:
    made = Markup(client.get(f"{IDEAS}?view=attempts").text)
    assert (
        "ranked 1 of 3 · 0 looks · not worked on" in made.text
        and "in a text, not ranked · 2 looks" in made.text
    )
    cards = [one["href"] for one in made.named("a") if one.get("class") == "tile"]
    assert sorted(cards) == [f"{IDEAS}/I-{n}" for n in range(1, 7)]
    narrowed = Markup(client.get(f"{IDEAS}?view=attempts&domain=weather").text)
    assert [one["href"] for one in narrowed.named("a") if one.get("class") == "tile"] == [f"{IDEAS}/I-5"]


def test_a_move_is_kept_as_a_request_shown_at_once_and_can_be_put_back(
    client: TestClient, desk: MemoryDesk, project: Project
) -> None:
    before = project.store.load(SET).ideas
    made = Markup(client.get(IDEAS).text)
    assert ("about", "idea:widgets/I-4") in hidden(made) and ("what", "above:I-3") in hidden(made)
    pressed = press(client, site.REQUEST, about="idea:widgets/I-4", what="above:I-3")
    assert (pressed.status_code, pressed.headers["location"]) == (303, f"{IDEAS}#I-4")
    (entry,) = desk.read().entries
    assert (entry.kind, entry.about.id, entry.sent) == (Kind.REQUEST, "idea:widgets/I-4", None)
    assert entry.what is not None and entry.what.id == "above:I-3"
    moved = Markup(client.get(IDEAS).text)
    assert "moved by you · not sent" in moved.text
    assert moved.text.index("Idea 4") < moved.text.index("Idea 3")
    # Another row moved, and moved back: the second move takes the first one's place, and as it puts
    # the row where it stood, nothing is kept for it.
    assert ("what", "beneath:I-5") in hidden(moved)
    press(client, site.REQUEST, about="idea:widgets/I-3", what="beneath:I-5")
    assert [one.about.id for one in desk.read().entries] == ["idea:widgets/I-4", "idea:widgets/I-3"]
    press(client, site.REQUEST, about="idea:widgets/I-3", what="above:I-5")
    assert [one.about.id for one in desk.read().entries] == ["idea:widgets/I-4"]
    back = press(client, site.TAKE_BACK, entry=entry.id, back="place")
    assert (back.status_code, back.headers["location"]) == (303, f"{IDEAS}#I-4")
    assert desk.read().entries == () and "moved by you" not in Markup(client.get(IDEAS).text).text
    # A second move of one idea to another place takes the first one's place: one request says where.
    press(client, site.REQUEST, about="idea:widgets/I-5", what="above:I-4")
    press(client, site.REQUEST, about="idea:widgets/I-5", what="above:I-3")
    (only,) = desk.read().entries
    assert only.what is not None and (only.about.id, only.what.id) == ("idea:widgets/I-5", "above:I-3")
    assert project.store.load(SET).ideas == before  # no press writes the record of ideas


@pytest.mark.parametrize(
    ("address", "fields", "code", "says"),
    [
        (
            site.REQUEST,
            {"about": "idea:widgets/I-3", "what": "above:I-5"},
            409,
            "This page offers no such request.",
        ),
        (
            site.REQUEST,
            {"about": "idea:widgets/I-1", "what": "beneath:I-2"},
            409,
            "This page offers no such request.",
        ),
        (
            site.REQUEST,
            {"about": "idea:widgets/I-9", "what": "candidate"},
            409,
            "This opening holds no such idea.",
        ),
        (
            site.REQUEST,
            {"about": "idea:nobody/I-3", "what": "candidate"},
            409,
            "This opening holds no such idea.",
        ),
        (
            site.REQUEST,
            {"about": "idea:widgets/I-3", "what": "delete"},
            409,
            "This page offers no such request.",
        ),
        (site.STOP, {"about": "idea:widgets/I-9", "note": "x"}, 409, "This opening holds no such idea."),
        (site.STOP, {"about": "idea:widgets/I-6", "note": "x"}, 409, "This idea is set aside already"),
        (site.STOP, {"about": "checks:widgets", "note": "x"}, 409, "This opening holds no such idea."),
        (site.STOP, {"about": "idea:widgets/I-3", "note": "x" * 2001}, 409, "A reason holds at most 2,000"),
        (site.STOP, {"note": "x"}, 409, "This is not the form this page sends."),
        (site.LIFT, {"about": "idea:widgets/I-3"}, 409, "There is no stop of yours to lift here."),
        (site.LIFT, {"about": "idea:widgets/I-3", "note": "x"}, 409, "This is not the form this page sends."),
        (site.STOP, {"about": "idea:widgets/I-3", "note": "x", "token": "another"}, 403, ""),
        (site.LIFT, {"about": "idea:widgets/I-3", "token": "another"}, 403, ""),
    ],
)
def test_a_press_the_pages_do_not_offer_is_refused_and_nothing_is_kept(
    client: TestClient, desk: MemoryDesk, address: str, fields: dict[str, str], code: int, says: str
) -> None:
    refused = press(client, address, **fields)
    assert refused.status_code == code and says in Markup(refused.text).text
    assert desk.read().entries == ()
    elsewhere = client.post(
        address,
        content=urlencode({"token": TOKEN} | fields),
        headers=FORM | {"origin": "http://elsewhere.example"},
    )
    assert elsewhere.status_code == 403 and desk.read().entries == ()


def test_the_text_page_says_when_an_idea_it_rests_on_was_stopped_and_stops_saying_so_when_it_is_undone(
    client: TestClient,
) -> None:
    text = "/openings/widgets/text"
    assert not [one for one in Markup(client.get(text).text).named("p") if "stopped-" in one.get("id", "")]
    press(client, site.STOP, about="idea:widgets/I-1", note="")
    told = Markup(client.get(text).text)
    assert [one["id"] for one in told.named("p") if "stopped-" in one.get("id", "")] == ["stopped-I-1"]
    assert "and this text still rests on it" in " ".join(told.text.split())
    assert "The text is not withdrawn by that" in " ".join(told.text.split())
    press(client, site.LIFT, about="idea:widgets/I-1")
    assert not [one for one in Markup(client.get(text).text).named("p") if "stopped-" in one.get("id", "")]


def test_a_stop_is_in_force_from_the_press_and_is_lifted_on_the_ideas_own_page(
    client: TestClient, desk: MemoryDesk, project: Project
) -> None:
    before = project.store.load(SET).ideas
    page = Markup(client.get(f"{IDEAS}/I-3").text)
    assert [one["action"] for one in page.named("form") if one["action"] in (site.STOP, site.LIFT)] == [
        site.STOP
    ]
    pressed = press(client, site.STOP, about="idea:widgets/I-3", note="Not worth the time.")
    assert (pressed.status_code, pressed.headers["location"]) == (303, f"{IDEAS}/I-3#steer")
    (stop,) = desk.read().entries
    assert (stop.kind, stop.about.id, stop.note, stop.guards) == (
        Kind.STOP,
        "idea:widgets/I-3",
        "Not worth the time.",
        None,
    )
    assert stop.sent == stop.kept  # in force from the press: it does not wait to be sent
    stopped = Markup(client.get(f"{IDEAS}/I-3").text)
    assert "stopped by you" in stopped.text and "Your reason: Not worth the time." in stopped.text
    assert [one["action"] for one in stopped.named("form") if one["action"] in (site.STOP, site.LIFT)] == [
        site.LIFT
    ]
    ranked = Markup(client.get(IDEAS).text)
    assert "Candidates to work on · 2" in ranked.text and "Set aside · 2" in ranked.text
    assert "Stopped by you" in ranked.text and f"{IDEAS}/I-3#steer" in [
        one.get("href", "") for one in ranked.named("a")
    ]
    # A second stop is refused; a stop is not taken back like a request, it is lifted on the idea's page.
    again = press(client, site.STOP, about="idea:widgets/I-3", note="Again.")
    assert again.status_code == 409 and "You have stopped this idea already." in Markup(again.text).text
    assert press(client, site.TAKE_BACK, entry=stop.id).status_code == 409
    lifted = press(client, site.LIFT, about="idea:widgets/I-3")
    assert (lifted.status_code, lifted.headers["location"]) == (303, f"{IDEAS}/I-3#steer")
    (entry,) = desk.read().entries
    assert entry.taken_back is not None
    assert "Candidates to work on · 3" in Markup(client.get(IDEAS).text).text
    assert project.store.load(SET).ideas == before  # neither the stop nor the lift wrote the record


def test_a_note_on_an_idea_is_kept_at_the_idea_and_leads_back_to_its_page(
    client: TestClient, desk: MemoryDesk
) -> None:
    kept = press(client, site.NOTE, place="idea:widgets/I-5", note="Is this the same as I-3?")
    assert (kept.status_code, kept.headers["location"]) == (303, f"{IDEAS}/I-5#steer")
    (entry,) = desk.read().entries
    assert (entry.kind, entry.about.id, entry.about.words) == (
        Kind.NOTE,
        "idea:widgets/I-5",
        "I-5 “Idea 5” of “Gears”",
    )
    assert "Is this the same as I-3?" in Markup(client.get(f"{IDEAS}/I-5").text).text
    assert "Is this the same as I-3?" not in Markup(client.get(f"{IDEAS}/I-3").text).text


def test_what_a_record_or_the_owner_wrote_is_shown_as_words_and_never_as_markup(
    client: TestClient, project: Project
) -> None:
    hostile = '<script>alert(1)</script> "><img src=x onerror=alert(2)> {{ 7 * 191 }}'
    held = wider()
    changed = held.model_copy(
        update={
            "ideas": tuple(
                one.model_copy(
                    update={"title": hostile, "result": hostile, "next_check": hostile, "known": hostile}
                )
                if one.id == "I-3"
                else one
                for one in held.ideas
            )
        }
    )
    project.store.write_ideas(SET, changed)
    press(client, site.STOP, about="idea:widgets/I-4", note=hostile)
    for address in (
        IDEAS,
        f"{IDEAS}?view=map",
        f"{IDEAS}?view=attempts",
        f"{IDEAS}/I-3",
        f"{IDEAS}/I-4",
        f"{AT}/summary",
    ):
        answer = client.get(address)
        made = Markup(answer.text)
        assert answer.status_code == 200 and not made.named("script") and not made.named("img")
        assert "1337" not in answer.text and hostile in made.text


def test_hundreds_of_ideas_are_shown_a_part_at_a_time_and_more_on_request(
    client: TestClient, project: Project
) -> None:
    project.store.write_ideas(SET, hundreds())
    made = Markup(client.get(IDEAS).text)
    assert "Candidates to work on · 10" in made.text and "Kept, below the line · 55" in made.text
    assert "Set aside · 233" in made.text and "30 more below the line" in made.text
    rows = [one for one in made.named("tr") if one.get("id", "").startswith("I-")]
    assert len(rows) == 10 + 2 + 25 + 3 * 25
    more = next(one["href"] for one in made.named("a") if one.get("href", "").startswith(f"{IDEAS}?below="))
    assert more == f"{IDEAS}?below=50#below"
    further = Markup(client.get(more).text)
    assert (
        len([one for one in further.named("tr") if one.get("id", "").startswith("I-")])
        == 10 + 2 + 50 + 3 * 25
    )
    assert client.get(f"{IDEAS}?view=map").status_code == 200
    assert client.get(f"{IDEAS}?view=attempts").status_code == 200
