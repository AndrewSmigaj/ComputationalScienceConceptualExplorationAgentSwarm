"""Guards: the map of the pages. One key and one address a page; the program's own address leads somewhere."""

from __future__ import annotations

from suite.views import site
from suite.views.site import Page


def test_every_page_has_its_own_key_and_every_built_page_its_own_address() -> None:
    keys = [page.key for page in site.PAGES]
    paths = [page.path for page in site.PAGES if page.built]
    assert len(set(keys)) == len(keys)
    assert len(set(paths)) == len(paths)
    assert all(path.startswith("/") and path != site.HOME for path in paths)
    assert len({tab.key for tab in site.TABS}) == len(site.TABS)


def test_a_page_stands_under_one_heading_of_the_side_bar() -> None:
    assert site.group_of(site.KEY) == "The method"
    assert site.group_of(site.FOR_YOU) == ""


def test_the_programs_own_address_leads_to_for_you_once_it_is_built() -> None:
    key, later = Page("key", "Marks and words", "/key"), Page("for-you", "For you", "/for-you")
    assert site.first_built((Page("today", "Today"), key)) == key
    assert site.first_built((Page("today", "Today", "/today"), key, later)) == later
    assert site.first_built((Page("today", "Today"),)) is None
    assert site.first_built() is not None


def test_an_opening_is_named_in_an_address_by_its_folder() -> None:
    assert site.name_of("tasks/475edf736ec8") == "475edf736ec8"
    assert site.opening_path("475edf736ec8", "text") == "/openings/475edf736ec8/text"
