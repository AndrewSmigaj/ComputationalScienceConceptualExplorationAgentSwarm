"""The one thing the web face asks: what a page says, read from the records as they are now."""

from __future__ import annotations

from suite.domain import hub
from suite.domain.shapes import Broken
from suite.ports import ClaimSets, HubLooks
from suite.views import frame, key, site
from suite.views.frame import Frame, OpeningLine, Pill
from suite.views.key import Key
from suite.views.site import Page

NOTHING_HERE = "Nothing is at this address"


class NoSuchPage(Exception):
    """An address that names no opening, or a page that is not built."""


class Pages:
    """What each page says. It is given only what reads: it can ask no model, run no check and post
    nothing, whatever a page is made to ask of it."""

    def __init__(self, openings: ClaimSets, hub_looks: HubLooks) -> None:
        self._openings, self._hub_looks = openings, hub_looks

    def frame(self, page: Page) -> Frame:
        return frame.of_page(page, self._lines(), self._hub())

    def nowhere(self) -> Frame:
        return frame.of_nowhere(NOTHING_HERE, self._lines(), self._hub())

    def opening_frame(self, name: str, tab_key: str) -> Frame:
        lines = self._lines()
        opening = next((one for one in lines if one.name == name and not one.trouble), None)
        tab = next((one for one in site.TABS if one.key == tab_key and one.built), None)
        if opening is None or tab is None:
            raise NoSuchPage(f"{name}/{tab_key}")
        return frame.of_opening(opening, tab, lines, self._hub())

    def key(self) -> Key:
        return key.key()

    def _lines(self) -> tuple[OpeningLine, ...]:
        return tuple(self._line(claim_set_id) for claim_set_id in self._openings.ids())

    def _line(self, claim_set_id: str) -> OpeningLine:
        name = site.name_of(claim_set_id)
        try:
            opening = self._openings.load(claim_set_id).opening
        except Broken:
            # One opening that cannot be read must not take every page down with it: it says so on its row.
            return OpeningLine(name=name, title=name, brief=name, trouble=frame.CANNOT_BE_READ)
        if opening is None:
            return OpeningLine(name=name, title=name, brief=name)
        return OpeningLine(name=name, title=opening.title, brief=opening.brief)

    def _hub(self) -> Pill:
        try:
            return frame.hub_pill(hub.standing(self._hub_looks.looks()))
        except Broken as wrong:
            return Pill(words="The record of looks at the hub cannot be read", says=str(wrong), wrong=True)
