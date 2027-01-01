"""The one thing the web face asks: what a page says, read from the records as they are now; and the one
thing it hands over: a press of the owner's, for their desk."""

from __future__ import annotations

from collections.abc import Sequence

from suite.domain import hub
from suite.domain.claimsets import ClaimSet
from suite.domain.ready import TextNow
from suite.domain.shapes import Broken
from suite.domain.texts import in_hand, mark_of
from suite.ports import ClaimSets, HubLooks, OwnersSide, TextsShown
from suite.views import frame, key, site
from suite.views import text as text_view
from suite.views.frame import Frame, OpeningLine, Pill
from suite.views.key import Key
from suite.views.site import Page
from suite.views.text import TextPage

NOTHING_HERE = "Nothing is at this address"
CHANGED_SINCE = (
    "The text has changed since the page you pressed on was made, so the press was not taken. Nothing was "
    "changed. Go back, load the page again and read the text as it stands."
)
NO_YES_TO_CHANGE = "There is no yes of yours on this text to take back, hold or confirm. Nothing was changed."
NOT_A_CHOICE = "This press names none of the page’s choices. Nothing was changed."
NOTE_TOO_LONG = f"A note holds at most {text_view.NOTE_MOST:,} characters. Nothing was changed."
NO_DESK = "These pages were started without the owner’s desk, so a press cannot be kept. Nothing was changed."


class NoSuchPage(Exception):
    """An address that names no opening, or a page that is not built."""


class PressRefused(Exception):
    """A press that was not taken. The message says why, in the page's words, and nothing was changed."""


class NoTexts:
    """Stands where the texts would: for pages served over records that hold none."""

    def of(self, claim_set_id: str) -> Sequence[TextNow]:
        return ()


class Pages:
    """What each page says, and where a press goes. It is given only what reads, and the owner's side of
    their desk: it can ask no model, run no check and post nothing, whatever a page is made to ask of it;
    and it can keep a press or take one back, and never read or answer as Claude."""

    def __init__(
        self,
        openings: ClaimSets,
        hub_looks: HubLooks,
        texts: TextsShown | None = None,
        desk: OwnersSide | None = None,
    ) -> None:
        self._openings, self._hub_looks = openings, hub_looks
        self._texts: TextsShown = texts or NoTexts()
        self._desk = desk

    def frame(self, page: Page) -> Frame:
        lines = self._lines()
        return frame.of_page(page, lines, self._hub(lines))

    def nowhere(self) -> Frame:
        lines = self._lines()
        return frame.of_nowhere(NOTHING_HERE, lines, self._hub(lines))

    def opening_frame(self, name: str, tab_key: str) -> Frame:
        lines = self._lines()
        opening = next((one for one in lines if one.name == name and not one.trouble), None)
        tab = next((one for one in site.TABS if one.key == tab_key and one.built), None)
        if opening is None or tab is None:
            raise NoSuchPage(f"{name}/{tab_key}")
        return frame.of_opening(opening, tab, lines, self._hub(lines))

    def key(self) -> Key:
        return key.key()

    def text(self, name: str) -> tuple[Frame, TextPage]:
        """The Text page of one opening: its text on the way out, or that it has none."""
        around = self.opening_frame(name, site.TEXT.key)
        claim_set, shown = self._texts_of(name)
        current = in_hand(tuple(one.text for one in shown))
        if current is None:
            listed = text_view.listing(shown, "")
            return around, TextPage(text_view.NO_TEXT, text_view.NO_TEXT_LEAD, listed, None)
        one = next(one for one in shown if one.text.name == current.name)
        titles = {claim.id: claim.title for claim in claim_set.claims}
        waiting = text_view.waiting(one, titles, mark_of(one.question))
        return around, TextPage(
            current.title, text_view.LEAD, text_view.listing(shown, current.name), waiting
        )

    def press_text(self, name: str, text: str, mark: str, choice: str, note: str) -> None:
        """The owner pressed one of the three choices on a text: their yes stands, is taken back, or is on
        hold. `mark` stands for the exact text the page showed them. A press that does not fit is refused
        and changes nothing."""
        _, shown = self._texts_of(name)
        one = next((one for one in shown if one.text.name == text), None)
        if one is None:
            raise NoSuchPage(f"{name}/{text}")
        if self._desk is None:
            raise PressRefused(NO_DESK)
        if one.ready.mark != mark:
            raise PressRefused(CHANGED_SINCE)
        if text_view.waiting(one, {}, "").yes is None:
            raise PressRefused(NO_YES_TO_CHANGE)
        if len(note) > text_view.NOTE_MOST:
            raise PressRefused(NOTE_TOO_LONG)
        stop = one.ready.held
        if choice == text_view.STAND:
            # Lifting a stop that is in force. With none in force, things stand as the press says already.
            if stop is not None and stop.taken_back is None:
                self._desk.take_back(stop.id)
        elif choice in text_view.STOPS:
            self._desk.keep(text_view.stop_press(one, choice, note))
        else:
            raise PressRefused(NOT_A_CHOICE)

    def _texts_of(self, name: str) -> tuple[ClaimSet, Sequence[TextNow]]:
        claim_set_id = next((one for one in self._openings.ids() if site.name_of(one) == name), None)
        if claim_set_id is None:
            raise NoSuchPage(name)
        return self._openings.load(claim_set_id), self._texts.of(claim_set_id)

    def _lines(self) -> tuple[OpeningLine, ...]:
        return tuple(self._line(claim_set_id) for claim_set_id in self._openings.ids())

    def _line(self, claim_set_id: str) -> OpeningLine:
        name = site.name_of(claim_set_id)
        try:
            opening = self._openings.load(claim_set_id).opening
            shown = self._texts.of(claim_set_id)
        except Broken:
            # One opening that cannot be read must not take every page down with it: it says so on its row.
            return OpeningLine(name=name, title=name, brief=name, trouble=frame.CANNOT_BE_READ)
        current = in_hand(tuple(one.text for one in shown))
        one = next((one for one in shown if current is not None and one.text.name == current.name), None)
        stands, waits = ("", False) if one is None else (text_view.in_short(one), text_view.waits(one))
        if opening is None:
            return OpeningLine(name=name, title=name, brief=name, stands=stands, waits=waits)
        return OpeningLine(name=name, title=opening.title, brief=opening.brief, stands=stands, waits=waits)

    def _hub(self, lines: Sequence[OpeningLine]) -> Pill:
        try:
            return frame.hub_pill(hub.standing(self._hub_looks.looks()), lines)
        except Broken as wrong:
            return Pill(words="The record of looks at the hub cannot be read", says=str(wrong), wrong=True)
