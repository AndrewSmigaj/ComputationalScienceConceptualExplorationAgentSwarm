"""Guards: the frame round a page. What is not built is grey and leads nowhere; the hub's state says when."""

from __future__ import annotations

from datetime import datetime

import pytest

from suite.domain import hub
from suite.domain.hub import Found, Look
from suite.views import frame, notes, site
from suite.views.frame import Link, OpeningLine, Pill, Yours
from suite.views.site import NOT_BUILT, Tab
from tests.support import a_look

WIDGETS = OpeningLine(
    name="widgets", title="How many gears has a widget of size n?", brief="Gears of a widget"
)
SPROCKETS = OpeningLine(name="sprockets", title="Sprockets", brief="Sprockets")
TORN = OpeningLine(name="torn", title="torn", brief="torn", trouble=frame.CANNOT_BE_READ)
HUB = Pill(words="The hub is on", says="")
# Tabs as they will stand once some pages of an opening are built.
SOME_BUILT = (Tab("summary", "Summary"), Tab("ideas", "Ideas", built=True), Tab("text", "Text", built=True))


def links(groups: tuple[frame.Group, ...]) -> dict[str, Link]:
    return {link.label: link for group in groups for link in group.links}


def test_the_side_bar_lists_every_page_of_the_map_under_its_heading() -> None:
    side = frame.side_bar((WIDGETS,))
    assert [group.heading for group in side] == ["", "Openings", "The hub", "The method", "The record"]
    assert [link.label for group in side for link in group.links if not group.tall] == [
        page.label for page in site.PAGES
    ]
    assert [group.tall for group in side] == [False, True, False, False, False]


def test_a_page_that_is_not_built_is_grey_and_says_so() -> None:
    drawn = links(frame.side_bar((WIDGETS,)))
    for page in site.PAGES:
        link = drawn[page.label]
        assert (link.href, link.says) == ((page.path, "") if page.built else ("", NOT_BUILT))
    assert drawn[site.KEY.label].href == "/key"


def test_the_page_being_shown_is_marked_and_no_other() -> None:
    marked = [link.label for link in links(frame.side_bar((WIDGETS,), page=site.KEY.key)).values() if link.on]
    assert marked == [site.KEY.label]
    assert not [link for link in links(frame.side_bar((WIDGETS,))).values() if link.on]


def test_an_opening_leads_to_its_first_built_page_and_nowhere_while_none_is_built() -> None:
    built = links(frame.side_bar((WIDGETS, SPROCKETS), opening="widgets", tabs=SOME_BUILT))
    assert built["Gears of a widget"] == Link("Gears of a widget", href="/openings/widgets/ideas", on=True)
    assert built["Sprockets"] == Link("Sprockets", href="/openings/sprockets/ideas")
    none_built = links(frame.side_bar((WIDGETS,), opening="widgets", tabs=(Tab("summary", "Summary"),)))
    assert none_built["Gears of a widget"] == Link("Gears of a widget", on=True, says=NOT_BUILT)


def test_an_opening_whose_records_cannot_be_read_says_so_on_its_row() -> None:
    torn = links(frame.side_bar((WIDGETS, TORN), tabs=SOME_BUILT))["torn"]
    assert torn == Link("torn", small="its records cannot be read", wrong=True)


def at(day: int, hour: int, minute: int = 0) -> datetime:
    return a_look(hour, day=day).at.replace(minute=minute)


@pytest.mark.parametrize(
    ("looks", "words", "says", "dashed"),
    [
        (
            (),
            "The hub has not been looked at",
            "Claude looks at the hub once, at the start of a working session. A page never looks.",
            True,
        ),
        (
            (a_look(22, day=1), Look(at=at(2, 7, 9), found=Found.OFF)),
            "The hub is switched off",
            "Found switched off at each look since 1 Jan. Last looked: 2 Jan, 07:09.",
            True,
        ),
        (
            (a_look(22, day=1), a_look(7, Found.ON)),
            "The hub is on",
            "Found on at each look since 2 Jan. Last looked: 2 Jan, 07:00.",
            False,
        ),
    ],
)
def test_the_hubs_state_is_the_last_look_with_its_time(
    looks: tuple[Look, ...], words: str, says: str, dashed: bool
) -> None:
    assert frame.hub_pill(hub.standing(looks)) == Pill(words=words, says=says, dashed=dashed)


def test_a_page_of_the_side_bar_says_where_it_is() -> None:
    drawn = frame.of_page(site.KEY, (WIDGETS,), HUB)
    assert drawn.title == "Key: marks and words"
    assert drawn.crumbs == (Link("The method"), Link("Key: marks and words", on=True))
    assert drawn.opening is None
    assert (drawn.hub, drawn.key) == (HUB, Link("Key", href="/key"))
    assert drawn.for_you == Link("For you", href="/for-you")
    assert drawn.unsent is None and drawn.note is None


def test_an_address_with_nothing_behind_it_still_has_the_frame() -> None:
    drawn = frame.of_nowhere("Nothing is at this address", (WIDGETS,), HUB)
    assert drawn.crumbs == (Link("Nothing is at this address", on=True),)
    assert not [link for link in links(drawn.side).values() if link.on]


def test_a_page_of_an_opening_carries_the_openings_line_and_its_tabs() -> None:
    drawn = frame.of_opening(WIDGETS, SOME_BUILT[2], (WIDGETS, SPROCKETS), HUB, tabs=SOME_BUILT)
    assert drawn.title == "Text · Gears of a widget"
    assert drawn.opening is not None
    assert drawn.opening.title == "How many gears has a widget of size n?"
    assert drawn.opening.tabs == (
        Link("Summary", says=NOT_BUILT),
        Link("Ideas", href="/openings/widgets/ideas"),
        Link("Text", href="/openings/widgets/text", on=True),
    )
    assert drawn.crumbs == (
        Link("Gears of a widget", href="/openings/widgets/ideas"),
        Link("Text", on=True),
    )
    side = links(drawn.side)
    assert side["Gears of a widget"].on and not side["Sprockets"].on


def test_an_opening_made_up_as_an_example_says_so_on_each_of_its_pages_and_a_real_one_does_not() -> None:
    made_up = OpeningLine(
        name="first-day", title="A first day", brief="A first day", example="None of this has happened."
    )
    for tab in SOME_BUILT[1:]:
        drawn = frame.of_opening(made_up, tab, (WIDGETS, made_up), HUB, tabs=SOME_BUILT)
        assert drawn.opening is not None and drawn.opening.example == "None of this has happened."
    real = frame.of_opening(WIDGETS, SOME_BUILT[1], (WIDGETS, made_up), HUB, tabs=SOME_BUILT)
    assert real.opening is not None and real.opening.example == ""


def test_the_page_of_one_thing_under_a_tab_leads_back_to_the_tabs_list() -> None:
    drawn = frame.of_opening(
        WIDGETS, SOME_BUILT[1], (WIDGETS,), HUB, tabs=SOME_BUILT, leaf="I-3 Count the gears"
    )
    assert drawn.title == "I-3 Count the gears · Gears of a widget"
    assert drawn.crumbs == (
        Link("Gears of a widget", href="/openings/widgets/ideas"),
        Link("Ideas", href="/openings/widgets/ideas"),
        Link("I-3 Count the gears", on=True),
    )
    assert drawn.opening is not None and [tab.label for tab in drawn.opening.tabs if tab.on] == ["Ideas"]


def test_a_page_with_its_own_place_for_notes_gets_a_way_there_and_no_strip() -> None:
    place = notes.place(notes.of_tab("widgets", "Gears", "text", "Text"), notes.ON_THIS_PAGE, ())
    plain = frame.of_opening(
        WIDGETS, SOME_BUILT[2], (WIDGETS,), HUB, tabs=SOME_BUILT, yours=Yours(note=place)
    )
    assert plain.note == place and plain.note_link is None
    own = Yours(note=place, note_at="#yours")
    drawn = frame.of_opening(WIDGETS, SOME_BUILT[2], (WIDGETS,), HUB, tabs=SOME_BUILT, yours=own)
    assert drawn.note is None and drawn.note_link == Link(notes.ON_THIS_PAGE, href="#yours")


def test_an_opening_without_a_text_on_its_way_says_how_much_it_holds() -> None:
    assert [frame.no_text_words(number) for number in (0, 1, 4)] == [
        "No statement yet",
        "1 statement · no text on its way out",
        "4 statements · no text on its way out",
    ]
    quiet = OpeningLine(name="quiet", title="Quiet", brief="Quiet", small=frame.no_text_words(4))
    going = OpeningLine(name="going", title="Going", brief="Going", stands="text approved", small="unused")
    side = links(frame.of_nowhere("x", (quiet, going), HUB).side)
    assert (side["Quiet"].small, side["Going"].small) == (
        "4 statements · no text on its way out",
        "Text approved",
    )
