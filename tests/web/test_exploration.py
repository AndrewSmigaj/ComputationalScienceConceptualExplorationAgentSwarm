"""Guards: the Exploration page, served. A built step reaches the desk; a pause holds; nothing is started."""

from __future__ import annotations

from pathlib import Path
from urllib.parse import urlencode

import httpx2
import pytest
from starlette.testclient import TestClient

from suite.domain.desk import Kind
from suite.store.manual import FileManual
from suite.views import site
from tests import search
from tests.opening import on_disk, the_pages
from tests.project import SET, Project, a_project
from tests.search import COLLIDE, IN_HAND, SECTION, TURN, going
from tests.support import MemoryDesk
from tests.web.conftest import FORM, ORIGIN, TOKEN, Browser, Markup

AT = "/openings/widgets"
HERE = f"{AT}/exploration"
BUILT = f"{HERE}?start=I-2&technique={COLLIDE}&technique={TURN}&domain=weather"
QUESTION = "question:tried-next-widgets"
WEATHER_ALONE = "From the opening: Two Pictures (weather)"
THE_STEP = [("opening", "widgets"), ("start", "I-2"), ("technique", COLLIDE), ("technique", TURN)]


@pytest.fixture
def project(tmp_path: Path) -> Project:
    made = a_project(tmp_path)
    on_disk(made)
    search.on_disk(made)
    return made


@pytest.fixture
def desk() -> MemoryDesk:
    return MemoryDesk()


@pytest.fixture
def client(project: Project, desk: MemoryDesk, browser: Browser) -> TestClient:
    manual = FileManual(project.root / "docs" / "conceptual_exploration_field_manual.md")
    return browser(the_pages(project, desk, manual=manual))


def press(client: TestClient, address: str, *fields: tuple[str, str]) -> httpx2.Response:
    """A press as the page sends it: a step names each of its techniques in a field of its own."""
    sent = urlencode([("token", TOKEN), *fields])
    return client.post(address, content=sent, headers=FORM | {"origin": ORIGIN})


def run_goes(project: Project) -> None:
    run = going(IN_HAND).model_copy(update={"log": "log.md", "log_section": SECTION})
    project.store.write_exploration(SET, run)


@pytest.mark.parametrize("address", [HERE, BUILT, f"{HERE}?technique=CEO-L9-99&start=I-9&domain=tides"])
def test_the_page_answers_inside_the_frame_with_no_style_or_script_of_its_own(
    client: TestClient, address: str
) -> None:
    answer = client.get(address)
    made = Markup(answer.text)
    assert answer.status_code == 200 and "Exploration" in made.words
    assert "Gears · Research suite" in made.text and "cannot be read" not in made.text
    assert not [
        one for _, one in made.elements if "style" in one or any(name.startswith("on") for name in one)
    ]
    assert not made.named("style") and all(one.get("src") for one in made.named("script"))
    # Every form is a press the program knows, a note, or the builder's own start; a press has the token.
    known = {site.ANSWER, site.STEP, site.STEP_OUT, site.NOTE, f"{HERE}#build"}
    forms = made.named("form")
    assert {one["action"] for one in forms} <= known
    posts = [one for one in forms if one.get("method") == "post"]
    tokens = [one for one in made.named("input") if one.get("name") == "token"]
    assert len(tokens) == len(posts) and all(one["value"] == TOKEN for one in tokens)


def test_the_page_shows_the_search_as_the_records_have_it(client: TestClient) -> None:
    made = Markup(client.get(HERE).text)
    for said in (
        "3 deep",
        "the opening → I-2 → I-3 → I-4",
        "2 of 3",
        "not tried: weather",
        "4 of 5",
        "4 steps: 2 from the opening, 2 from an idea already found",
        "What is tried next on this opening?",
        "Set weather against the opening itself",
        "Claude would pick this",
        "No step chosen.",
        "not used yet: Slow Drift",
        "1 of them not written in the log †",
        "Run 1, step by step",
        search.TOLD[3],
    ):
        assert said in made.text, said
    anchors = {one.get("id") for _, one in made.elements}
    assert {"tried-next", "build", "tree", "collisions", "techniques", "tree-1-4", "step-1-4"} <= anchors
    # No run is going, so nothing offers to pause or stop one.
    assert "going" not in anchors and "Pause after this step" not in made.text
    # Summary and the tab lead here, and Summary to the question itself.
    summary = Markup(client.get(f"{AT}/summary").text)
    links = [one.get("href", "") for one in summary.named("a")]
    assert HERE in links and f"{HERE}#tried-next" in links
    assert "2 domains, 4 steps" in summary.text and "Nothing is running on them now." in summary.text


def test_the_step_being_built_is_in_the_address_and_every_chip_is_a_link_to_the_next_address(
    client: TestClient,
) -> None:
    made = Markup(client.get(BUILT).text)
    chips = {
        " ".join(one.get("class", "").split()): one["href"]
        for one in made.named("a")
        if "pickchip" in one.get("class", "")
    }
    assert len([one for one in made.named("a") if "pickchip" in one.get("class", "")]) == 7
    on = [one for one in made.named("a") if "pickchip on" in one.get("class", "")]
    assert [one.get("data-order", "") for one in on] == ["2", "1", ""]  # Turn It Over, Two Pictures, weather
    assert all(href.startswith(f"{HERE}?") and href.endswith("#build") for href in chips.values())
    assert "This step: From I-2" in made.text and "Two Pictures (weather), then Turn It Over" in made.text
    hidden = [
        (one["name"], one["value"])
        for one in made.named("input")
        if one.get("type") == "hidden" and one["name"] in ("opening", "start", "technique", "domain")
    ]
    step = [*THE_STEP, ("domain", "weather")]
    # The press that adds it carries the step whole: each technique and each domain a field of its own.
    assert any(hidden[at : at + len(step)] == step for at in range(len(hidden)))
    # An address that names what the records do not hold builds nothing, and is not refused.
    empty = Markup(client.get(f"{HERE}?technique=CEO-L9-99&start=I-9&domain=tides").text)
    assert "Nothing chosen yet. A step needs at least one technique." in empty.text


def test_a_built_step_reaches_the_desk_as_a_line_of_the_answer_and_nothing_is_started(
    client: TestClient, desk: MemoryDesk, project: Project
) -> None:
    before = (project.folder / "exploration" / "run-1.json").read_text(encoding="utf-8")
    answer = press(client, site.STEP, *THE_STEP, ("domain", "weather"))
    assert (answer.status_code, answer.headers["location"]) == (303, f"{HERE}#tried-next")
    (entry,) = desk.read().entries
    assert (entry.kind, entry.about.id, entry.sent) == (Kind.ANSWER, QUESTION, None)
    assert entry.what is not None and entry.what.id == "my-steps"
    (line,) = entry.items
    assert line.startswith("From I-2 ") and line.endswith(": Two Pictures (weather), then Turn It Over")
    # The + of a collision not tried adds a second line to the same answer.
    cell = [("opening", "widgets"), ("start", ""), ("technique", COLLIDE), ("domain", "weather")]
    assert press(client, site.STEP, *cell).status_code == 303
    (entry,) = desk.read().entries
    assert entry.items == (line, WEATHER_ALONE)
    made = Markup(client.get(BUILT).text)
    assert "Chosen:" in made.text and WEATHER_ALONE in made.text and "✓ chosen" in made.text
    assert "✓ Added. Take it out" in made.text and "not sent" in made.text
    # It waits on For you with everything else that is kept, and the run's record is as it was.
    yours = Markup(client.get(site.FOR_YOU.path).text)
    assert f"Steps of my choice: {line}; {WEATHER_ALONE}" in yours.text
    assert (project.folder / "exploration" / "run-1.json").read_text(encoding="utf-8") == before


def test_a_chosen_step_is_taken_out_again_and_with_the_last_one_the_answer_goes(
    client: TestClient, desk: MemoryDesk
) -> None:
    press(client, site.STEP, ("opening", "widgets"), ("technique", COLLIDE), ("domain", "weather"))
    press(client, site.STEP, ("opening", "widgets"), ("technique", TURN))
    out = press(client, site.STEP_OUT, ("opening", "widgets"), ("line", WEATHER_ALONE))
    assert (out.status_code, out.headers["location"]) == (303, f"{HERE}#tried-next")
    (entry,) = desk.read().entries
    assert entry.items == ("From the opening: Turn It Over",)
    again = press(client, site.STEP_OUT, ("opening", "widgets"), ("line", WEATHER_ALONE))
    assert again.status_code == 409 and "not among those you chose" in Markup(again.text).text
    press(client, site.STEP_OUT, ("opening", "widgets"), ("line", "From the opening: Turn It Over"))
    assert desk.read().entries == ()


@pytest.mark.parametrize(
    ("fields", "status", "says"),
    [
        (
            [("opening", "widgets"), ("technique", TURN), ("domain", "weather")],
            409,
            "A domain comes in with a frame collision, and this step's chain has none. Nothing was changed.",
        ),
        ([("opening", "widgets")], 409, "A step needs at least one technique."),
        ([("opening", "widgets"), ("technique", "CEO-L9-99")], 409, "This is not a step the page offers."),
        ([("opening", "widgets"), ("start", "I-9"), ("technique", TURN)], 409, "not a step the page offers"),
        ([("opening", "nobody"), ("technique", TURN)], 409, "There is no such opening."),
        # A form that is not the page's own: no opening, the opening twice, a field the form has not.
        ([("technique", TURN)], 409, ""),
        ([("opening", "widgets"), ("opening", "widgets"), ("technique", TURN)], 409, ""),
        ([("opening", "widgets"), ("technique", TURN), ("surprise", "1")], 409, ""),
    ],
)
def test_a_step_the_records_do_not_allow_is_refused_and_the_desk_is_as_it_was(
    client: TestClient, desk: MemoryDesk, fields: list[tuple[str, str]], status: int, says: str
) -> None:
    answer = press(client, site.STEP, *fields)
    assert answer.status_code == status and says in Markup(answer.text).text
    assert desk.read().entries == ()


def test_a_choice_of_the_question_is_kept_from_this_page_and_leads_back_to_it(
    client: TestClient, desk: MemoryDesk
) -> None:
    answer = press(
        client, site.ANSWER, ("question", "tried-next-widgets"), ("choice", "untried"), ("note", "")
    )
    assert (answer.status_code, answer.headers["location"]) == (303, f"{HERE}#tried-next")
    (entry,) = desk.read().entries
    assert entry.about.id == QUESTION and entry.what is not None
    assert (entry.what.id, entry.what.words, entry.items) == (
        "untried",
        "Set weather against the opening itself",
        (),
    )
    # "Steps of my choice" is no answer while no step is chosen; a question no opening has is refused.
    empty = press(
        client, site.ANSWER, ("question", "tried-next-widgets"), ("choice", "my-steps"), ("note", "")
    )
    assert empty.status_code == 409 and "Build a step below" in Markup(empty.text).text
    other = press(client, site.ANSWER, ("question", "tried-next-nobody"), ("choice", "untried"), ("note", ""))
    assert other.status_code == 409
    (entry,) = desk.read().entries
    assert entry.what is not None and entry.what.id == "untried"
    # Another choice drops the steps that were chosen: the answer is one thing.
    press(client, site.STEP, ("opening", "widgets"), ("technique", TURN))
    (entry,) = desk.read().entries
    assert entry.what is not None and (entry.what.id, len(entry.items)) == ("my-steps", 1)
    press(client, site.ANSWER, ("question", "tried-next-widgets"), ("choice", "nothing"), ("note", ""))
    (entry,) = desk.read().entries
    assert entry.what is not None and (entry.what.id, entry.items) == ("nothing", ())


def test_a_run_that_is_going_is_paused_or_stopped_from_the_press_and_the_hold_is_lifted_at_once(
    client: TestClient, desk: MemoryDesk, project: Project
) -> None:
    run_goes(project)
    made = Markup(client.get(HERE).text)
    assert "While run 1 is going" in made.text and "Step 5 is in hand: From I-4" in made.text
    assert {site.STOP, site.NOTE} <= {one["action"] for one in made.named("form")}
    before = (project.folder / "exploration" / "run-1.json").read_text(encoding="utf-8")
    about = ("about", "run:widgets/1")
    paused = press(client, site.STOP, about, ("what", "pause"))
    assert (paused.status_code, paused.headers["location"]) == (303, f"{HERE}#going")
    (entry,) = desk.read().entries
    assert (entry.kind, entry.about.id, entry.sent is not None) == (Kind.STOP, "run:widgets/1", True)
    assert entry.what is not None and entry.what.id == "pause"
    held = Markup(client.get(HERE).text)
    assert "Paused by you" in held.text and "Go on" in held.text
    assert site.LIFT in {one["action"] for one in held.named("form")}
    twice = press(client, site.STOP, about, ("what", "pause"))
    assert twice.status_code == 409 and "You have done this already" in Markup(twice.text).text
    # A stop takes the pause's place, with the owner's reason.
    assert press(client, site.STOP, about, ("what", "stop"), ("note", "Enough for today.")).status_code == 303
    (entry,) = [one for one in desk.read().entries if one.taken_back is None]
    assert entry.what is not None and (entry.what.id, entry.note) == ("stop", "Enough for today.")
    assert "Stopped by you" in Markup(client.get(HERE).text).text
    lifted = press(client, site.LIFT, about)
    assert (lifted.status_code, lifted.headers["location"]) == (303, f"{HERE}#going")
    free = Markup(client.get(HERE).text)
    assert "Stopped by you" not in free.text and "Paused by you" not in free.text
    assert press(client, site.LIFT, about).status_code == 409
    # The page wrote nothing into the run's record: what a hold does to the run is Claude's to carry out.
    assert (project.folder / "exploration" / "run-1.json").read_text(encoding="utf-8") == before


@pytest.mark.parametrize(
    ("fields", "says"),
    [
        ([("about", "run:widgets/1"), ("what", "pause")], "This run is not going"),
        ([("about", "run:widgets/7"), ("what", "pause")], "This opening has no such run."),
        ([("about", "run:nobody/1"), ("what", "pause")], "This opening has no such run."),
        ([("about", "run:widgets/one"), ("what", "stop")], "This opening has no such run."),
    ],
)
def test_a_hold_on_a_run_that_is_not_going_or_not_there_is_refused(
    client: TestClient, desk: MemoryDesk, fields: list[tuple[str, str]], says: str
) -> None:
    answer = press(client, site.STOP, *fields)
    assert answer.status_code == 409 and says in Markup(answer.text).text
    assert desk.read().entries == ()


def test_a_hold_on_a_run_says_which_of_the_two_it_is(
    client: TestClient, desk: MemoryDesk, project: Project
) -> None:
    run_goes(project)
    for fields in ([("about", "run:widgets/1")], [("about", "run:widgets/1"), ("what", "rest")]):
        assert press(client, site.STOP, *fields).status_code == 409
    assert desk.read().entries == ()


def test_a_note_on_a_run_is_kept_at_the_run_and_leads_back_to_the_page(
    client: TestClient, desk: MemoryDesk, project: Project
) -> None:
    run_goes(project)
    kept = press(client, site.NOTE, ("place", "run:widgets/1"), ("note", "Try the tides next."))
    assert (kept.status_code, kept.headers["location"]) == (303, f"{HERE}#going")
    (entry,) = desk.read().entries
    assert (entry.kind, entry.about.id, entry.note) == (Kind.NOTE, "run:widgets/1", "Try the tides next.")
    assert "Run 1 of the search" in entry.about.words


def test_the_pages_of_ideas_say_where_each_idea_started_and_narrow_by_start_and_technique(
    client: TestClient,
) -> None:
    ideas = f"{AT}/ideas"
    made = Markup(client.get(ideas).text)
    selects = [one.get("name") for one in made.named("select")]
    assert selects == ["start", "domain", "technique", "stage"]
    assert "step 3 · from" in made.text and "step 1 · from the opening ·" in made.text
    narrowed = Markup(client.get(f"{ideas}?start=I-2").text)
    assert "1 of 4 ideas" in narrowed.text and "A front of gears" in narrowed.text
    by_technique = Markup(client.get(f"{ideas}?technique={TURN}&start=opening").text)
    assert "1 of 4 ideas" in by_technique.text
    idea = Markup(client.get(f"{ideas}/I-3").text)
    assert {"href": f"{HERE}#step-1-3"} in idea.named("a") and "step 3 of run 1, in the log" in idea.text


def test_a_large_search_is_served_folded_with_every_step_in_it_and_where_to_start_next(
    project: Project, client: TestClient
) -> None:
    small = Markup(client.get(HERE).text)
    assert not small.named("details") or not [
        one for one in small.named("details") if one.get("class") == "branch"
    ]
    assert "Where to start next" not in small.text
    search.gone_on_disk(project, 50)
    page = client.get(HERE)
    made = Markup(page.text)
    assert page.status_code == 200
    branches = [one for one in made.named("details") if one.get("class") == "branch"]
    assert [("open" in one) for one in branches[:2]] == [
        True,
        False,
    ]  # step 2 is open, step 3 under it is not
    assert len([one for one in made.named("details") if one.get("class") == "rest"]) == 2
    words = " ".join(made.text.split())
    assert "54 ideas under it · 5 candidates" in words and "+ 26 more steps from the opening, folded" in words
    assert "Where to start next" in words and "42 ideas never started a step" in words
    drawn = [one["id"] for name, one in made.elements if one.get("class") == "node" and "id" in one]
    assert sorted(drawn) == sorted(f"tree-1-{n}" for n in range(1, 55))
    # Every place to start is a link that carries the start into the builder; nothing here is a form.
    starts = [one["href"] for one in made.named("a") if one.get("class") == "startbtn"]
    assert f"{HERE}?start=I-6#build" in starts


def test_an_opening_with_no_run_says_so_on_its_exploration_page(tmp_path: Path, browser: Browser) -> None:
    made = a_project(tmp_path)
    on_disk(made)
    page = browser(the_pages(made, MemoryDesk())).get(HERE)
    assert page.status_code == 200
    assert "No run of the exploration is recorded for this opening yet." in Markup(page.text).text
