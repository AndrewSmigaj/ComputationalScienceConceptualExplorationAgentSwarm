"""The one thing the web face asks: what a page says, read from the records as they are now; and the one
thing it hands over: a press of the owner's, for their desk."""

from __future__ import annotations

from collections.abc import Sequence

from suite.domain import desk as desk_rules
from suite.domain import hub, waiting
from suite.domain.claimsets import ClaimSet
from suite.domain.desk import Kind, Named, Shown
from suite.domain.ready import TextNow
from suite.domain.shapes import Broken
from suite.domain.texts import in_hand, mark_of
from suite.domain.waiting import Waiting
from suite.ports import ClaimSets, HubLooks, OwnersSide, TextsShown, WaitingRead
from suite.views import for_you as for_you_view
from suite.views import frame, key, notes, site
from suite.views import text as text_view
from suite.views.for_you import ApprovedRow, ForYou
from suite.views.frame import Frame, OpeningLine, Pill, Yours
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
NOTE_TOO_LONG = f"A note holds at most {notes.NOTE_MOST:,} characters. Nothing was changed."
NO_DESK = "These pages were started without the owner’s desk, so a press cannot be kept. Nothing was changed."
NO_SUCH_QUESTION = "This question is no longer on your list. Nothing was changed."
NO_SUCH_PLACE = "This page has no such place for a note. Nothing was changed."
EMPTY_NOTE = "The note is empty, so there is nothing to keep. Nothing was changed."
NO_SUCH_ENTRY = "This is no longer on your desk. Nothing was changed."
ALREADY_BACK = "You have taken this back already. Nothing was changed."
ANSWERED_ALREADY = "Claude has answered this, so it cannot be taken back. Nothing was changed."
STOP_ELSEWHERE = (
    "A stop is lifted on the page of what it stops, where you see what lifting it means. Nothing was changed."
)


class NoSuchPage(Exception):
    """An address that names no opening, or a page that is not built."""


class PressRefused(Exception):
    """A press that was not taken. The message says why, in the page's words, and nothing was changed."""


class NoTexts:
    """Stands where the texts would: for pages served over records that hold none."""

    def of(self, claim_set_id: str) -> Sequence[TextNow]:
        return ()


class NothingWaits:
    """Stands where the questions for the owner would: for pages served over records that hold none."""

    def read(self) -> Waiting:
        return waiting.NOTHING


class Pages:
    """What each page says, and where a press goes. It is given only what reads, and the owner's side of
    their desk: it can ask no model, run no check and post nothing, whatever a page is made to ask of it;
    and it can keep a press, send what is kept or take one back, and never read or answer as Claude.

    A press is answered with the address of the page that shows what it did."""

    def __init__(
        self,
        openings: ClaimSets,
        hub_looks: HubLooks,
        texts: TextsShown | None = None,
        desk: OwnersSide | None = None,
        questions: WaitingRead | None = None,
    ) -> None:
        self._openings, self._hub_looks = openings, hub_looks
        self._texts: TextsShown = texts or NoTexts()
        self._desk = desk
        self._questions: WaitingRead = questions or NothingWaits()

    def frame(self, page: Page) -> Frame:
        lines = self._lines()
        yours = self._yours(self._sheet(), notes.of_page(page.key, page.label))
        return frame.of_page(page, lines, self._hub(lines), yours)

    def nowhere(self) -> Frame:
        lines = self._lines()
        return frame.of_nowhere(NOTHING_HERE, lines, self._hub(lines), self._yours(self._sheet()))

    def opening_frame(self, name: str, tab_key: str) -> Frame:
        return self._opening_frame(name, tab_key, self._sheet())

    def _opening_frame(self, name: str, tab_key: str, sheet: Sequence[Shown] | None) -> Frame:
        lines = self._lines()
        opening = next((one for one in lines if one.name == name and not one.trouble), None)
        tab = next((one for one in site.TABS if one.key == tab_key and one.built), None)
        if opening is None or tab is None:
            raise NoSuchPage(f"{name}/{tab_key}")
        yours = self._yours(sheet, notes.of_tab(name, opening.brief, tab.key, tab.label))
        return frame.of_opening(opening, tab, lines, self._hub(lines), yours=yours)

    def key(self) -> Key:
        return key.key()

    def for_you(self) -> tuple[Frame, ForYou]:
        """Everything that waits for the owner's word, what they keep, and what they sent."""
        sheet = self._sheet()
        record, trouble = self._record()
        approved = [row for claim_set_id in self._openings.ids() for row in self._approved(claim_set_id)]
        lines = self._lines()
        yours = self._yours(sheet, notes.of_page(site.FOR_YOU.key, site.FOR_YOU.label))
        around = frame.of_page(site.FOR_YOU, lines, self._hub(lines), yours)
        return around, for_you_view.for_you(record, sheet or (), approved, sheet is not None, trouble)

    def text(self, name: str) -> tuple[Frame, TextPage]:
        """The Text page of one opening: its text on the way out, or that it has none."""
        sheet = self._sheet()
        around = self._opening_frame(name, site.TEXT.key, sheet)
        claim_set, shown = self._texts_of(name)
        current = in_hand(tuple(one.text for one in shown))
        if current is None:
            listed = text_view.listing(shown, "")
            return around, TextPage(text_view.NO_TEXT, text_view.NO_TEXT_LEAD, listed, None)
        one = next(one for one in shown if one.text.name == current.name)
        titles = {claim.id: claim.title for claim in claim_set.claims}
        said = text_view.waiting(one, titles, mark_of(one.question), sheet)
        return around, TextPage(current.title, text_view.LEAD, text_view.listing(shown, current.name), said)

    def press_text(self, name: str, text: str, mark: str, choice: str, note: str) -> str:
        """The owner pressed one of the three choices on a text: their yes stands, is taken back, or is on
        hold. `mark` stands for the exact text the page showed them. A press that does not fit is refused
        and changes nothing."""
        _, shown = self._texts_of(name)
        one = next((one for one in shown if one.text.name == text), None)
        if one is None:
            raise NoSuchPage(f"{name}/{text}")
        desk = self._needs_desk()
        if one.ready.mark != mark:
            raise PressRefused(CHANGED_SINCE)
        if text_view.waiting(one, {}, "").yes is None:
            raise PressRefused(NO_YES_TO_CHANGE)
        if len(note) > notes.NOTE_MOST:
            raise PressRefused(NOTE_TOO_LONG)
        stop = one.ready.held
        if choice == text_view.STAND:
            # Lifting a stop that is in force. With none in force, things stand as the press says already.
            if stop is not None and stop.taken_back is None:
                desk.take_back(stop.id)
        elif choice in text_view.STOPS:
            desk.keep(text_view.stop_press(one, choice, note))
        else:
            raise PressRefused(NOT_A_CHOICE)
        return f"{site.opening_path(name, site.TEXT.key)}#your-word"

    def press_answer(self, question: str, choice: str, note: str) -> str:
        """The owner pressed on a question's card: a choice, which is kept with the note beside it, or
        "Keep note", which keeps the note with the choice that stands, or alone. Nothing is sent."""
        desk = self._needs_desk()
        ask = self._record()[0].ask(question)
        if ask is None:
            raise PressRefused(NO_SUCH_QUESTION)
        if choice and ask.option(choice) is None:
            raise PressRefused(NOT_A_CHOICE)
        if len(note) > notes.NOTE_MOST:
            raise PressRefused(NOTE_TOO_LONG)
        self._keep(desk, *for_you_view.pressed(ask, for_you_view.held(ask, desk.sheet().shown), choice, note))
        return f"{site.FOR_YOU.path}#ask-{ask.id}"

    def press_picks(self) -> str:
        """Claude's pick is kept for every question the owner has no choice on. Nothing is sent. A pick
        that is a yes to a post, to an agent or to a question to another model is left out."""
        desk = self._needs_desk()
        sheet = desk.sheet().shown
        for ask in for_you_view.rest(self._record()[0], sheet)[0]:
            has = for_you_view.held(ask, sheet)
            note = has.note.entry.note if has.note else ""
            self._keep(desk, *for_you_view.pressed(ask, has, ask.pick, note))
        return site.YOURS

    def press_send(self) -> str:
        """Everything the owner keeps is sent: it lies on the desk for Claude, which is told as its next
        turn begins. Sending does nothing else."""
        self._needs_desk().send()
        return site.SENT

    def press_clear(self) -> str:
        """Everything kept and not sent goes, as if it had not been written."""
        desk = self._needs_desk()
        for one in desk.sheet().shown:
            if one.entry.sent is None:
                desk.take_back(one.entry.id)
        return site.YOURS

    def press_take_back(self, entry_id: str, to_place: bool = False) -> str:
        """One answer, note or request is taken back: not yet sent it goes, sent it shows as taken back
        and Claude is told. `to_place` leads back to the place a note was left at."""
        desk = self._needs_desk()
        one = next((one for one in desk.sheet().shown if one.entry.id == entry_id), None)
        if one is None:
            raise PressRefused(NO_SUCH_ENTRY)
        if one.entry.kind is Kind.STOP:
            raise PressRefused(STOP_ELSEWHERE)
        if one.entry.taken_back is not None:
            raise PressRefused(ALREADY_BACK)
        if one.entry.reply is not None:
            raise PressRefused(ANSWERED_ALREADY)
        try:
            desk.take_back(entry_id)
        except desk_rules.NotDone:
            raise PressRefused(NO_SUCH_ENTRY) from None
        if to_place and one.entry.kind is Kind.NOTE:
            return self._place(one.entry.about.id)[1]
        return site.YOURS if one.entry.sent is None else site.SENT

    def press_note(self, place: str, note: str) -> str:
        """The owner left a note at a place: a page, a line of a text, or something Claude decided. It is
        kept, and waits to be sent with their answers."""
        desk = self._needs_desk()
        named, back = self._place(place)
        if not note.strip():
            raise PressRefused(EMPTY_NOTE)
        if len(note) > notes.NOTE_MOST:
            raise PressRefused(NOTE_TOO_LONG)
        desk.keep(notes.press(named, note))
        return back

    def _needs_desk(self) -> OwnersSide:
        if self._desk is None:
            raise PressRefused(NO_DESK)
        return self._desk

    @staticmethod
    def _keep(desk: OwnersSide, gone: Sequence[str], press: desk_rules.Press | None) -> None:
        for entry_id in gone:
            desk.take_back(entry_id)
        if press is not None:
            desk.keep(press)

    def _place(self, place: str) -> tuple[Named, str]:
        """A place a note can be left at, by its name on the desk: how it is said, and the address of the
        page that shows it. A name that fits no place of the pages as they stand is refused."""
        if place.startswith(notes.PAGE):
            rest = place.removeprefix(notes.PAGE)
            page = next((one for one in site.PAGES if one.key == rest and one.built), None)
            if page is not None:
                return notes.of_page(page.key, page.label), page.path
            name, _, tab_key = rest.partition("/")
            tab = next((one for one in site.TABS if one.key == tab_key and one.built), None)
            opening = next((one for one in self._lines() if one.name == name and not one.trouble), None)
            if tab is not None and opening is not None:
                named = notes.of_tab(name, opening.brief, tab.key, tab.label)
                return named, site.opening_path(name, tab.key)
        elif place.startswith(notes.LINE):
            name, _, rest = place.removeprefix(notes.LINE).partition("/")
            text, _, number = rest.rpartition("/")
            one = self._text_named(name, text)
            if one is not None and number in {str(line.n) for line in one.lines}:
                named = notes.of_line(name, text, one.text.title, int(number))
                return named, f"{site.opening_path(name, site.TEXT.key)}#line-{number}"
        elif place.startswith(waiting.DECIDED):
            decided_id = place.removeprefix(waiting.DECIDED)
            decided = next((one for one in self._record()[0].decided if one.id == decided_id), None)
            if decided is not None:
                return for_you_view.decided_place(decided), f"{site.FOR_YOU.path}#decided-{decided.id}"
        raise PressRefused(NO_SUCH_PLACE)

    def _text_named(self, name: str, text: str) -> TextNow | None:
        try:
            _, shown = self._texts_of(name)
        except (NoSuchPage, Broken):
            return None
        return next((one for one in shown if one.text.name == text), None)

    def _sheet(self) -> Sequence[Shown] | None:
        """The owner's desk as it stands; None when the pages were started without one."""
        return None if self._desk is None else self._desk.sheet().shown

    def _record(self) -> tuple[Waiting, str]:
        """What waits for the owner, and what is wrong with its record when it cannot be read: one file
        that cannot be read must not take every page down with it."""
        try:
            return self._questions.read(), ""
        except Broken as wrong:
            return waiting.NOTHING, str(wrong)

    def _yours(self, sheet: Sequence[Shown] | None, named: Named | None = None) -> Yours:
        now, later = for_you_view.open_counts(self._record()[0], sheet or ())
        if sheet is None:
            return Yours(now=now, later=later)
        return Yours(
            now=now,
            later=later,
            unsent=notes.unsent_words(sheet),
            note=None if named is None else notes.place(named, notes.ON_THIS_PAGE, sheet),
        )

    def _approved(self, claim_set_id: str) -> Sequence[ApprovedRow]:
        try:
            shown = self._texts.of(claim_set_id)
        except Broken:
            return ()
        current = in_hand(tuple(one.text for one in shown))
        rows = (text_view.approved(one) for one in shown if current is not None and one.text is current)
        return tuple(row for row in rows if row is not None)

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
