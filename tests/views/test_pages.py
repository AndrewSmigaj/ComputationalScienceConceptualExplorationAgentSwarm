"""Guards: what the web face asks. One opening that cannot be read does not take the pages down."""

from __future__ import annotations

import pytest

from suite.domain.claimsets import ClaimSet
from suite.views import site
from suite.views.frame import Link
from suite.views.pages import NoSuchPage, Pages
from tests.support import SomeLooks, SomeOpenings, a_look, an_opening


def lines(pages: Pages) -> dict[str, Link]:
    openings = next(group for group in pages.frame(site.KEY).side if group.tall)
    return {link.label: link for link in openings.links}


def test_an_opening_is_called_what_its_folder_says_and_by_its_folders_name_otherwise() -> None:
    openings = SomeOpenings(
        an_opening("widgets", "How many gears has a widget?", "Gears"),
        an_opening("sprockets", "Sprockets"),
        ClaimSet(id="tasks/unnamed"),
    )
    assert list(lines(Pages(openings, SomeLooks()))) == ["Sprockets", "unnamed", "Gears"]


def test_an_opening_that_cannot_be_read_says_so_and_the_other_pages_still_answer() -> None:
    openings = SomeOpenings(an_opening("widgets", "Gears"), broken=("tasks/torn",))
    pages = Pages(openings, SomeLooks(a_look()))
    drawn = lines(pages)
    assert drawn["torn"] == Link("torn", small="its records cannot be read", wrong=True)
    assert not drawn["Gears"].wrong
    assert pages.key().words


def test_a_record_of_looks_that_cannot_be_read_shows_in_the_bar_as_something_wrong() -> None:
    pages = Pages(SomeOpenings(), SomeLooks(broken="hub/looks.json: looks.0.at: not a time"))
    pill = pages.frame(site.KEY).hub
    assert pill.wrong and not pill.dashed
    assert pill.says == "hub/looks.json: looks.0.at: not a time"
    assert pages.nowhere().hub == pill


def test_the_hubs_state_comes_from_the_looks() -> None:
    assert Pages(SomeOpenings(), SomeLooks()).frame(site.KEY).hub.words == "The hub has not been looked at"
    assert Pages(SomeOpenings(), SomeLooks(a_look())).frame(site.KEY).hub.words == "The hub is switched off"


@pytest.mark.parametrize(
    ("name", "tab"),
    [
        ("nobody", "text"),
        ("widgets", "no-such-tab"),
        ("torn", "text"),
        *(("widgets", tab.key) for tab in site.TABS),
    ],
)
def test_no_page_of_an_opening_answers_before_it_is_built(name: str, tab: str) -> None:
    built = {one.key for one in site.TABS if one.built}
    pages = Pages(SomeOpenings(an_opening("widgets"), broken=("tasks/torn",)), SomeLooks())
    if name == "widgets" and tab in built:
        assert pages.opening_frame(name, tab).opening is not None
    else:
        with pytest.raises(NoSuchPage):
            pages.opening_frame(name, tab)


def test_the_frame_is_given_each_opening_once() -> None:
    openings = SomeOpenings(an_opening("widgets"), an_opening("sprockets"))
    Pages(openings, SomeLooks()).frame(site.KEY)
    assert openings.loads == 2
