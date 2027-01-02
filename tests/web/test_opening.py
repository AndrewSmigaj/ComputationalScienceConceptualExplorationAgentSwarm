"""Guards: an opening's pages, served. Inside the frame, no style of their own, what they show escaped."""

from __future__ import annotations

from pathlib import Path
from urllib.parse import urlencode

import httpx2
import pytest
from starlette.testclient import TestClient

from suite.domain.claimsets import ClaimSet
from suite.domain.readings import OfWord
from suite.domain.reviews import Objection
from suite.domain.shapes import written
from suite.views import site
from tests.links import followed
from tests.opening import CLAIMS, LINES, REVIEWS, THE_OPENING, on_disk, the_pages
from tests.project import BOUNDED, COUNT, COUNTED, SET, Project, a_project
from tests.support import MemoryDesk
from tests.web.conftest import FORM, ORIGIN, TOKEN, Browser, Markup

AT = "/openings/widgets"
PAGES = {
    "summary": "Where this opening stands",
    "statements": "Statements",
    "statements/C2": "Never more gears than parts",
    "evidence": "Evidence",
    "feedback": "Feedback",
}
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
    return browser(the_pages(project, desk))


def press(client: TestClient, address: str, **fields: str) -> httpx2.Response:
    sent = urlencode({"token": TOKEN} | fields)
    return client.post(address, content=sent, headers=FORM | {"origin": ORIGIN})


@pytest.mark.parametrize(("page", "heading"), PAGES.items(), ids=list(PAGES))
def test_each_page_answers_inside_the_frame_with_no_style_or_script_of_its_own(
    client: TestClient, page: str, heading: str
) -> None:
    answer = client.get(f"{AT}/{page}")
    made = Markup(answer.text)
    assert answer.status_code == 200
    assert heading in [" ".join(words.split()) for words in made.words]
    assert "Gears · Research suite" in made.text and "cannot be read" not in made.text
    # The page's address rules out a style or a script of its own, so none may be written into it.
    assert not [
        one for _, one in made.elements if "style" in one or any(name.startswith("on") for name in one)
    ]
    assert not made.named("style") and all(one.get("src") for one in made.named("script"))
    # Every form is a press the program knows, a note, or the list's own filter; a press carries the token.
    known = {site.NOTE, site.REQUEST, site.TAKE_BACK, f"{AT}/statements"}
    forms = made.named("form")
    assert {one["action"] for one in forms} <= known
    posts = [one for one in forms if one.get("method") == "post"]
    tokens = [one for one in made.named("input") if one.get("name") == "token"]
    assert len(tokens) == len(posts) and all(one["value"] == TOKEN for one in tokens)


def test_the_opening_leads_to_its_summary_and_its_built_tabs_are_links(client: TestClient) -> None:
    made = Markup(client.get(f"{AT}/summary").text)
    tabs = [one["href"] for one in made.named("a") if one.get("href", "").startswith(f"{AT}/")]
    for tab in ("summary", "exploration", "ideas", "statements", "evidence", "feedback", "text"):
        assert f"{AT}/{tab}" in tabs
    assert "picked with you" in made.text and "1 of 1 check passes" in made.text
    assert "From the hub: another account’s words, shown as text only" in made.text


def test_what_is_not_built_says_so_in_words_and_invites_no_press(client: TestClient) -> None:
    # A critic pressed what looked like a link and did nothing (2027-01-01): a grey entry of the side bar,
    # a decision's number, "the steps behind each stage". A note for a pointer alone is not enough.
    summary = Markup(client.get(f"{AT}/summary").text)
    assert f"Grey: {site.NOT_BUILT}." in summary.text  # the side bar says what its grey means
    assert f"the steps behind each stage · {site.NOT_BUILT}" in summary.text
    evidence = Markup(client.get(f"{AT}/evidence").text)
    assert evidence.text.count("file and its last output") == 1  # once for the table, not in every row
    text = Markup(client.get(f"{AT}/text").text)
    assert f"the page of your decisions is {site.NOT_BUILT}" in text.text
    for made in (summary, evidence, text, Markup(client.get(site.FOR_YOU.path).text)):
        dotted = [one for one in made.named("span") if "off" in one.get("class", "").split()]
        assert not dotted  # nothing in these pages is underlined with dots as if it opened


def test_how_far_the_statements_are_trusted_is_drawn_with_a_piece_for_each_word(client: TestClient) -> None:
    made = Markup(client.get(f"{AT}/statements").text)
    (drawn,) = made.named("svg")
    assert (drawn["viewbox"], drawn["aria-label"]) == ("0 0 3 1", "1 checked, 1 by hand, 1 cited")
    assert [(one["class"], one["x"], one["width"]) for one in made.named("rect")] == [
        ("f-checked", "0", "1"),
        ("f-hand", "1", "1"),
        ("f-cited", "2", "1"),
    ]
    # Each statement is a row that leads to its page; the two the text rests on carry the ring.
    rows = [one["id"] for one in made.named("tr") if "id" in one]
    assert rows == ["C1", "C2", "C3"]
    refs = {one["href"]: one["class"] for one in made.named("a") if "ref" in one.get("class", "").split()}
    assert refs[f"{AT}/statements/C1"] == "ref in-text" and refs[f"{AT}/statements/C3"] == "ref"


def test_the_list_is_narrowed_by_its_own_form_in_the_address(client: TestClient) -> None:
    answer = client.get(f"{AT}/statements", params={"trusted": "by hand", "q": "gears"})
    made = Markup(answer.text)
    assert [one["id"] for one in made.named("tr") if "id" in one] == ["C2"]
    assert "1 of 3 statements" in made.text and "show all" in made.text
    (form,) = [one for one in made.named("form") if one["action"] == f"{AT}/statements"]
    assert form["method"] == "get"
    chosen = [one["value"] for one in made.named("option") if "selected" in one]
    assert chosen == ["by hand", ""]
    assert {"type": "search", "name": "q", "value": "gears"}.items() <= made.named("input")[-1].items()
    # A filter that names nothing, or is no filter at all, shows everything.
    for query in ("?trusted=no-such-word&idea=I-9", "?q=%ff", "?other=1&q="):
        rows = Markup(client.get(f"{AT}/statements{query}").text).named("tr")
        assert [one["id"] for one in rows if "id" in one] == ["C1", "C2", "C3"]
    assert "No statement fits." in Markup(client.get(f"{AT}/statements?q=zebra").text).text


def test_a_line_written_for_an_earlier_wording_says_so_wherever_it_is_shown(
    project: Project, client: TestClient
) -> None:
    for page in ("statements", "statements/C2"):
        assert "written for an earlier wording" not in Markup(client.get(f"{AT}/{page}").text).text
    reworded = BOUNDED.model_copy(update={"statement": "Every widget of size n has at most n + 1 gears."})
    project.store.write(ClaimSet(id=SET, claims=(COUNTED, reworded, CLAIMS[2]), checks=(COUNT,)))
    for page in ("statements", "statements/C2"):
        made = Markup(client.get(f"{AT}/{page}").text)
        assert "Argued by hand. ◌ written for an earlier wording" in made.text
    one = Markup(client.get(f"{AT}/statements/C1").text).text
    assert "Counted by a script." in one and "written for an earlier wording" not in one


def test_one_statement_shows_its_steps_each_with_a_place_for_a_note(
    client: TestClient, desk: MemoryDesk
) -> None:
    made = Markup(client.get(f"{AT}/statements/C2").text)
    assert [one["id"] for one in made.named("li") if one.get("id", "").startswith("step-")] == [
        "step-1",
        "step-2",
    ]
    places = [one["value"] for one in made.named("input") if one.get("name") == "place"]
    assert places == ["statement:widgets/C2", "step:widgets/C2/1", "step:widgets/C2/2"]
    # The colleague looked at an earlier wording of it: the look says so, and the statement's line does not.
    above, looks = made.text.split("Who looked")
    assert "Large 1, as a critic" in looks and "of an earlier wording" in looks
    assert "earlier wording" not in above
    pressed = press(client, site.NOTE, place="step:widgets/C2/2", note="Why does it add one?")
    assert (pressed.status_code, pressed.headers["location"]) == (303, f"{AT}/statements/C2#step-2")
    assert "Why does it add one?" in Markup(client.get(f"{AT}/statements/C2").text).text
    assert [one.about.id for one in desk.read().entries] == ["step:widgets/C2/2"]


def test_asking_for_the_checks_is_a_press_that_is_kept_and_can_be_taken_back(
    client: TestClient, desk: MemoryDesk
) -> None:
    made = Markup(client.get(f"{AT}/evidence").text)
    asks = [one for one in made.named("form") if one["action"] == site.REQUEST]
    hidden = [(one["name"], one["value"]) for one in made.named("input") if one.get("type") == "hidden"]
    # Nothing is out of date, so only "Run all again" can be pressed.
    assert len(asks) == 1 and ("about", "checks:widgets") in hidden and ("what", "run-all") in hidden
    assert "Nothing is out of date, so there is nothing to run." in made.text
    pressed = press(client, site.REQUEST, about="checks:widgets", what="run-all")
    assert (pressed.status_code, pressed.headers["location"]) == (303, f"{AT}/evidence#you-can")
    asked = Markup(client.get(f"{AT}/evidence").text)
    assert "asked · not sent" in asked.text
    assert not [one for one in asked.named("form") if one["action"] == site.REQUEST]
    (entry,) = desk.read().entries
    back = press(client, site.TAKE_BACK, entry=entry.id, back="place")
    assert (back.status_code, back.headers["location"]) == (303, f"{AT}/evidence#you-can")
    assert "asked · not sent" not in Markup(client.get(f"{AT}/evidence").text).text


@pytest.mark.parametrize(
    ("fields", "code", "says"),
    [
        ({"about": "checks:widgets", "what": "run-stale"}, 409, "Nothing is out of date"),
        ({"about": "checks:widgets", "what": "run-everything"}, 409, "This page offers no such request."),
        ({"about": "checks:nobody", "what": "run-all"}, 409, "This page offers no such request."),
        ({"about": "checks:widgets"}, 409, "This is not the form this page sends."),
        (
            {"about": "checks:widgets", "what": "run-all", "note": "x"},
            409,
            "This is not the form this page sends.",
        ),
        ({"about": "checks:widgets", "what": "run-all", "token": "another"}, 403, ""),
    ],
)
def test_a_request_that_is_not_what_the_page_offers_is_refused_and_nothing_is_kept(
    client: TestClient, desk: MemoryDesk, fields: dict[str, str], code: int, says: str
) -> None:
    refused = press(client, site.REQUEST, **fields)
    assert refused.status_code == code and says in Markup(refused.text).text
    assert desk.read().entries == ()
    elsewhere = client.post(
        site.REQUEST,
        content=urlencode({"token": TOKEN, "about": "checks:widgets", "what": "run-all"}),
        headers=FORM | {"origin": "http://example.org"},
    )
    assert elsewhere.status_code == 403 and desk.read().entries == ()


def test_what_the_owner_sent_about_the_opening_is_listed_on_its_summary(client: TestClient) -> None:
    assert "Nothing is sent about this opening yet." in Markup(client.get(f"{AT}/summary").text).text
    assert press(client, site.REQUEST, about="checks:widgets", what="run-all").status_code == 303
    assert press(client, site.NOTE, place="page:widgets/feedback", note="Good so far.").status_code == 303
    kept = Markup(client.get(f"{AT}/summary").text).text
    assert "2 more kept, not sent" in kept and "Nothing is sent about this opening yet." in kept
    assert press(client, site.SEND).status_code == 303
    made = Markup(client.get(f"{AT}/summary").text)
    assert "Run all again" in made.text and "Good so far." in made.text and "2 sent" in made.text
    assert "kept, not sent" not in made.text
    # Each can be taken back from here.
    assert len([one for one in made.named("form") if one["action"] == site.TAKE_BACK]) == 2


def test_the_feedback_page_takes_the_owners_note_in_its_own_card(client: TestClient) -> None:
    made = Markup(client.get(f"{AT}/feedback").text)
    assert [one["value"] for one in made.named("input") if one.get("name") == "place"] == [
        "page:widgets/feedback"
    ]
    assert {"class": "pill", "href": "#yours"} in made.named("a")
    assert "Colleague round “round-1”: what they suggested" in made.text
    assert "The 1 that Claude did not take comes first." in made.text


def test_an_opening_made_up_as_an_example_is_tagged_on_every_page_and_a_real_one_on_none(
    project: Project, client: TestClient
) -> None:
    for page in PAGES:
        assert not [one for one in Markup(client.get(f"{AT}/{page}").text).named("p") if "id" in one]
    made_up = THE_OPENING.model_copy(update={"example": f"None of this has happened. {HOSTILE}"})
    (project.folder / "opening.json").write_text(written(made_up), encoding="utf-8")
    for page in PAGES:
        made = Markup(client.get(f"{AT}/{page}").text)
        assert [one for one in made.named("p") if one.get("id") == "example"] == [
            {"class": "banner sketchy", "id": "example"}
        ]
        assert f"Example None of this has happened. {HOSTILE}" in " ".join(made.text.split())
        assert not [one for one in made.named("script") if not one.get("src")] and not made.named("img")


def test_every_link_on_every_built_page_leads_to_a_built_page_and_to_a_place_that_is_on_it(
    project: Project, client: TestClient
) -> None:
    def get(address: str) -> tuple[int, str]:
        answer = client.get(address)
        return answer.status_code, answer.text

    found = followed(get, site.FOR_YOU.path)
    assert (found.dead, found.lost, found.outside) == ((), (), ())
    # Every page of the opening was reached by a link, its ideas and statements among them.
    reached = {address.split("?")[0] for address in found.read}
    assert {f"{AT}/{page}" for page in PAGES} <= reached
    assert {f"{AT}/ideas/I-1", f"{AT}/statements/C1", site.KEY.path} <= reached
    # A link to a page that is not there is found out: the check does not pass by looking at nothing.
    broken = followed(lambda address: get(address.replace("/ideas/I-2", "/ideas/I-9")), site.FOR_YOU.path)
    assert [line for line in broken.dead if line.endswith("/ideas/I-2: 404")]


def test_the_key_explains_the_words_of_an_openings_mathematics_once_claude_has_written_them(
    project: Project, client: TestClient
) -> None:
    title = "Words of the mathematics on this opening"
    assert title not in Markup(client.get(site.KEY.path).text).text
    words = (OfWord(word="A gear", means="a wheel with teeth"), OfWord(word=HOSTILE, means=HOSTILE))
    (project.folder / "readings.json").write_text(
        written(LINES.model_copy(update={"words": words})), encoding="utf-8"
    )
    made = Markup(client.get(site.KEY.path).text)
    said = " ".join(made.text.split())
    assert title in said and "A gear a wheel with teeth" in said and HOSTILE in said
    assert "written to explain, checked by nobody" in said
    assert {"href": f"{AT}/summary"} in made.named("a")  # the part says which opening the words are of
    assert not [one for one in made.named("script") if not one.get("src")] and not made.named("img")


def test_the_key_says_how_trouble_looks_with_the_marks_the_pages_draw_it_with(client: TestClient) -> None:
    made = Markup(client.get(site.KEY.path).text)
    said = " ".join(made.text.split())
    for words in ("a point is open", "out of date", "fails", "Red is used only where something is wrong"):
        assert words in said
    assert "What Claude does by itself, and what waits for you" in said


def test_what_a_model_or_a_record_says_is_shown_as_words_and_never_as_markup(
    project: Project, client: TestClient
) -> None:
    hostile = REVIEWS[2].model_copy(update={"objections": (Objection(text=HOSTILE),)})
    project.store.write_reviews(SET, (*REVIEWS[:2], hostile))
    named = COUNTED.model_copy(update={"title": HOSTILE, "statement": HOSTILE})
    project.store.write(ClaimSet(id=SET, claims=(named, BOUNDED, CLAIMS[2]), checks=(COUNT,)))
    (project.folder / "readings.json").unlink()
    for page in PAGES:
        answer = client.get(f"{AT}/{page}")
        made = Markup(answer.text)
        assert answer.status_code == 200
        assert not [one for one in made.named("script") if not one.get("src")] and not made.named("img")
        assert "1337" not in answer.text
    assert HOSTILE in Markup(client.get(f"{AT}/feedback").text).text
    assert "alert(1)" in Markup(client.get(f"{AT}/statements/C1").text).text
