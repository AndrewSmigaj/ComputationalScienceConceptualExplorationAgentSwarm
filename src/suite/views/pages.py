"""The one thing the web face asks: what a page says, read from the records as they are now; and the one
thing it hands over: a press of the owner's, for their desk."""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import replace

from suite.domain import desk as desk_rules
from suite.domain import hub, waiting
from suite.domain.checks import Standing
from suite.domain.claimsets import ClaimSet
from suite.domain.desk import Kind, Named, Shown
from suite.domain.readings import name_of
from suite.domain.ready import TextNow
from suite.domain.runs import Run
from suite.domain.shapes import Broken
from suite.domain.texts import in_hand, mark_of
from suite.domain.trust import status
from suite.domain.waiting import Waiting
from suite.ports import ClaimSets, HubLooks, Manual, OwnersSide, RunsRead, TextsShown, WaitingRead
from suite.views import evidence as evidence_view
from suite.views import exploration as exploration_view
from suite.views import feedback as feedback_view
from suite.views import for_you as for_you_view
from suite.views import frame, key, notes, requests, site
from suite.views import idea as idea_view
from suite.views import idea_map as map_view
from suite.views import ideas as ideas_view
from suite.views import statements as statements_view
from suite.views import summary as summary_view
from suite.views import text as text_view
from suite.views.evidence import EvidencePage
from suite.views.exploration import Building, ExplorationPage
from suite.views.feedback import FeedbackPage
from suite.views.for_you import ApprovedRow, ForYou
from suite.views.frame import Frame, OpeningLine, Pill, Yours
from suite.views.idea import IdeaPage
from suite.views.idea_map import MapPage
from suite.views.ideas import BoardPage, IdeasPage
from suite.views.key import Key, Mathematics
from suite.views.opening import Work
from suite.views.site import Page
from suite.views.statements import StatementPage, StatementsPage
from suite.views.summary import SummaryPage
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
NO_SUCH_REQUEST = "This page offers no such request. Nothing was changed."
NO_SUCH_IDEA = "This opening holds no such idea. Nothing was changed."
REASON_TOO_LONG = f"A reason holds at most {notes.NOTE_MOST:,} characters. Nothing was changed."
STOPPED_ALREADY = "You have stopped this idea already. Nothing was changed."
ASIDE_ALREADY = "This idea is set aside already, so there is nothing to stop. Nothing was changed."
NO_SUCH_STOP = "There is no stop of yours to lift here. Nothing was changed."
NO_SUCH_OPENING = "There is no such opening. Nothing was changed."
NO_SUCH_RUN = "This opening has no such run. Nothing was changed."
RUN_NOT_GOING = "This run is not going, so there is nothing to pause or stop. Nothing was changed."
HELD_ALREADY = "You have done this already, and it holds. Nothing was changed."
NOTHING_CHANGED = "Nothing was changed."
NO_STANDINGS = "How the checks stand could not be worked out, so every check shows as never run"
NO_RUNS = "The log of questions to other models cannot be read, so who looked and when is missing"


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


class NoRuns:
    """Stands where the log of questions to other models would: for pages served without one."""

    def runs(self) -> Mapping[str, Run]:
        return {}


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
        standings: Callable[[str], Sequence[Standing]] | None = None,
        runs: RunsRead | None = None,
        titles: Mapping[str, str] | None = None,
        manual: Manual | None = None,
    ) -> None:
        """`standings` says where the declared checks of an opening stand and can run none; `runs` is the
        log of questions to other models, of which only when, whom and in which role is read; `titles`
        are the models' titles by their full names; `manual` is the owner's manual of exploration
        techniques."""
        self._openings, self._hub_looks = openings, hub_looks
        self._texts: TextsShown = texts or NoTexts()
        self._desk = desk
        self._questions: WaitingRead = questions or NothingWaits()
        self._standings = standings or (lambda _: ())
        self._runs: RunsRead = runs or NoRuns()
        self._titles = dict(titles or {})
        self._manual = manual

    def frame(self, page: Page) -> Frame:
        lines = self._lines()
        yours = self._yours(self._sheet(), notes.of_page(page.key, page.label))
        return frame.of_page(page, lines, self._hub(lines), yours)

    def nowhere(self) -> Frame:
        lines = self._lines()
        return frame.of_nowhere(NOTHING_HERE, lines, self._hub(lines), self._yours(self._sheet()))

    def opening_frame(self, name: str, tab_key: str) -> Frame:
        return self._opening_frame(name, tab_key, self._sheet())

    def _opening_frame(
        self,
        name: str,
        tab_key: str,
        sheet: Sequence[Shown] | None,
        leaf: str = "",
        named: Named | None = None,
        label: str = notes.ON_THIS_PAGE,
        note_at: str = "",
    ) -> Frame:
        """The frame round a page of an opening. `leaf`, `named` and `label` are given for the page of one
        thing under a tab: what it is called, the place its notes are left at, and what the way to leave
        one says. `note_at` is the part of the page that takes its notes, where the page has one."""
        lines = self._lines()
        opening = next((one for one in lines if one.name == name and not one.trouble), None)
        tab = next((one for one in site.TABS if one.key == tab_key and one.built), None)
        if opening is None or tab is None:
            raise NoSuchPage(f"{name}/{tab_key}")
        yours = self._yours(sheet, named or notes.of_tab(name, opening.brief, tab.key, tab.label), label)
        if note_at:
            yours = replace(yours, note_at=note_at)
        return frame.of_opening(opening, tab, lines, self._hub(lines), yours=yours, leaf=leaf)

    def _work(self, name: str, sheet: Sequence[Shown] | None) -> Work:
        """One opening with what is worked out about it now. What cannot be read beside its own records is
        said on the page, and the page is shown without it."""
        claim_set_id = next((one for one in self._openings.ids() if site.name_of(one) == name), None)
        if claim_set_id is None:
            raise NoSuchPage(name)
        try:
            claim_set = self._openings.load(claim_set_id)
            texts = self._texts.of(claim_set_id)
        except Broken:
            raise NoSuchPage(name) from None
        trouble = []
        try:
            standings = {one.check: one for one in self._standings(claim_set_id)}
        except Broken as wrong:
            standings, trouble = {}, [f"{NO_STANDINGS}: {wrong}"]
        try:
            runs = self._runs.runs()
        except Broken as wrong:
            runs, trouble = {}, [*trouble, f"{NO_RUNS}: {wrong}"]
        return Work(
            name=name,
            claim_set=claim_set,
            trusts={one.claim: one for one in status(claim_set, standings)},
            standings=standings,
            texts=texts,
            runs=runs,
            titles=self._titles,
            sheet=sheet,
            trouble=tuple(trouble),
            techniques=() if self._manual is None else tuple(self._manual.techniques()),
        )

    def summary(self, name: str) -> tuple[Frame, SummaryPage]:
        """Where one opening stands."""
        sheet = self._sheet()
        around = self._opening_frame(name, site.SUMMARY.key, sheet)
        return around, summary_view.summary(self._work(name, sheet))

    def statements(
        self, name: str, trusted: str = "", idea: str = "", search: str = ""
    ) -> tuple[Frame, StatementsPage]:
        """The statements of one opening, all of them or those a filter lets through."""
        sheet = self._sheet()
        around = self._opening_frame(name, site.STATEMENTS.key, sheet)
        return around, statements_view.statements(self._work(name, sheet), trusted, idea, search)

    def statement(self, name: str, claim_id: str) -> tuple[Frame, StatementPage]:
        """One statement: its proof, what holds it, its checks and who looked."""
        sheet = self._sheet()
        work = self._work(name, sheet)
        said = statements_view.statement(work, claim_id)
        if said is None:
            raise NoSuchPage(f"{name}/{claim_id}")
        named = statements_view.of_statement(name, work.brief, claim_id, said.ref.name)
        around = self._opening_frame(
            name,
            site.STATEMENTS.key,
            sheet,
            leaf=f"{claim_id} {said.ref.name}",
            named=named,
            label=statements_view.ON_THIS_STATEMENT,
        )
        return around, said

    def ideas(self, name: str, query: ideas_view.Query | None = None) -> tuple[Frame, IdeasPage | None]:
        """The ideas of one opening by where they stand; no page where it has no record of ideas."""
        sheet = self._sheet()
        around = self._opening_frame(name, site.IDEAS.key, sheet)
        return around, ideas_view.ideas(self._work(name, sheet), query)

    def ideas_map(self, name: str) -> tuple[Frame, MapPage | None]:
        """The ideas of one opening as a map: where each borrowed from, and what became of it."""
        sheet = self._sheet()
        around = self._opening_frame(name, site.IDEAS.key, sheet)
        return around, map_view.ideas_map(self._work(name, sheet))

    def attempts(self, name: str, domain: str = "") -> tuple[Frame, BoardPage | None]:
        """The ideas of one opening by how far the work on each got."""
        sheet = self._sheet()
        around = self._opening_frame(name, site.IDEAS.key, sheet)
        return around, ideas_view.attempts(self._work(name, sheet), domain)

    def exploration(self, name: str, asked: Building | None = None) -> tuple[Frame, ExplorationPage | None]:
        """How the search on one opening has gone, and what is tried next; no page where no run is
        recorded. `asked` is the step the page's address says is being built."""
        sheet = self._sheet()
        around = self._opening_frame(name, site.EXPLORATION.key, sheet)
        return around, exploration_view.exploration(self._work(name, sheet), asked)

    def idea(self, name: str, idea_id: str) -> tuple[Frame, IdeaPage]:
        """One idea: the attempt on it, its statements, what was said of them, and what the owner can do."""
        sheet = self._sheet()
        work = self._work(name, sheet)
        said = idea_view.idea(work, idea_id)
        if said is None:
            raise NoSuchPage(f"{name}/{idea_id}")
        around = self._opening_frame(
            name,
            site.IDEAS.key,
            sheet,
            leaf=f"{idea_id} {said.ref.name}",
            named=ideas_view.named(work, idea_id),
            label=idea_view.ON_THIS_IDEA,
            note_at="#steer",
        )
        return around, said

    def evidence(self, name: str) -> tuple[Frame, EvidencePage]:
        """The checks of one opening and the sources that were opened."""
        sheet = self._sheet()
        around = self._opening_frame(name, site.EVIDENCE.key, sheet)
        return around, evidence_view.evidence(self._work(name, sheet))

    def feedback(self, name: str) -> tuple[Frame, FeedbackPage]:
        """Everything anyone said about one opening's work."""
        sheet = self._sheet()
        around = self._opening_frame(name, site.FEEDBACK.key, sheet, note_at="#yours")
        return around, feedback_view.feedback(self._work(name, sheet))

    def key(self) -> Key:
        return key.key(self._mathematics())

    def _mathematics(self) -> tuple[Mathematics, ...]:
        """The words of each opening's mathematics, for the key: of every opening whose readings hold
        some. An opening that cannot be read says so on its own row of the side bar, and has none here."""
        found = []
        for claim_set_id in self._openings.ids():
            try:
                held = self._openings.load(claim_set_id)
            except Broken:
                continue
            if held.readings is None or not held.readings.words:
                continue
            name = site.name_of(claim_set_id)
            found.append(
                Mathematics(
                    opening=(held.opening.short or held.opening.title) if held.opening else name,
                    href=frame.first_tab(name, site.TABS),
                    words=tuple((one.word, one.means) for one in held.readings.words),
                )
            )
        return tuple(found)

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
        titles = {claim.id: name_of(claim_set.readings, claim) for claim in claim_set.claims}
        said = text_view.waiting(one, titles, mark_of(one.question), sheet)
        stopped = ideas_view.stopped_under_text(self._work(name, sheet))
        listed = text_view.listing(shown, current.name)
        return around, TextPage(current.title, text_view.LEAD, listed, said, stopped)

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
        sheet = desk.sheet().shown
        ask, back, work = self._asked(question, sheet)
        if choice and ask.option(choice) is None:
            raise PressRefused(NOT_A_CHOICE)
        if len(note) > notes.NOTE_MOST:
            raise PressRefused(NOTE_TOO_LONG)
        if (
            work is not None
            and choice == exploration_view.MY_STEPS
            and not exploration_view.chosen(work, ask)
        ):
            raise PressRefused(f"{exploration_view.BUILD_FIRST} {NOTHING_CHANGED}")
        self._keep(desk, *for_you_view.pressed(ask, for_you_view.held(ask, sheet), choice, note))
        return back

    def _asked(self, question: str, sheet: Sequence[Shown]) -> tuple[waiting.Ask, str, Work | None]:
        """A question by its name: one of the list that waits for the owner, or what is tried next on
        one opening. With it, the address that shows the answer, and the opening where it is the
        opening's own question."""
        ask = self._record()[0].ask(question)
        if ask is not None:
            return ask, f"{site.FOR_YOU.path}#ask-{ask.id}", None
        names = (site.name_of(one) for one in self._openings.ids())
        name = next((one for one in names if exploration_view.ask_id(one) == question), None)
        work = self._work_of(name, sheet) if name is not None else None
        if name is None or work is None or not work.claim_set.explorations:
            raise PressRefused(NO_SUCH_QUESTION)
        back = f"{site.opening_path(name, site.EXPLORATION.key)}#tried-next"
        return exploration_view.question(work), back, work

    def _work_of(self, name: str, sheet: Sequence[Shown] | None) -> Work | None:
        try:
            return self._work(name, sheet)
        except NoSuchPage:
            return None

    def press_step(self, name: str, asked: Building) -> str:
        """The owner added a step they built to the steps of their choice. It becomes a line of their
        answer to what is tried next, kept until they send it. No step is started by it."""
        return self._press_steps(name, lambda work: exploration_view.add_step(work, asked))

    def press_step_out(self, name: str, line: str) -> str:
        """The owner took one of the steps of their choice out again."""
        return self._press_steps(name, lambda work: exploration_view.remove_step(work, line))

    def _press_steps(
        self, name: str, change: Callable[[Work], tuple[Sequence[str], desk_rules.Press | None]]
    ) -> str:
        desk = self._needs_desk()
        work = self._work_of(name, desk.sheet().shown)
        if work is None:
            raise PressRefused(NO_SUCH_OPENING)
        try:
            gone, press = change(work)
        except exploration_view.NotDone as wrong:
            raise PressRefused(f"{wrong} {NOTHING_CHANGED}") from None
        self._keep(desk, gone, press)
        return f"{site.opening_path(name, site.EXPLORATION.key)}#tried-next"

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
        about = one.entry.about.id
        if to_place and one.entry.kind is Kind.REQUEST and about.startswith(notes.IDEA):
            # A request about where an idea stands was pressed on the list of ideas.
            name, _, idea_id = about.removeprefix(notes.IDEA).partition("/")
            return f"{site.opening_path(name, site.IDEAS.key)}#{idea_id}"
        if to_place and one.entry.kind in (Kind.NOTE, Kind.REQUEST):
            return self._place(about)[1]
        return site.YOURS if one.entry.sent is None else site.SENT

    def press_request(self, about: str, what: str) -> str:
        """The owner pressed something a page offers to ask Claude for. It is kept, and waits to be sent
        with their answers; nothing is run, asked or posted by it. A press the page does not offer as
        things stand is refused."""
        desk = self._needs_desk()
        if about.startswith(notes.IDEA):
            return self._press_on_idea(desk, about, what)
        found = self._place_in_an_opening(about) if about.startswith(notes.CHECKS) else None
        if found is None:
            raise PressRefused(NO_SUCH_REQUEST)
        back = found[1]
        work = self._work(about.removeprefix(notes.CHECKS), None)
        offer = next((one for one in evidence_view.offers(work) if one.what.id == what), None)
        if offer is None:
            raise PressRefused(NO_SUCH_REQUEST)
        if offer.off:
            raise PressRefused(f"{offer.off} {NOTHING_CHANGED}")
        desk.keep(requests.press(offer))
        return back

    def _press_on_idea(self, desk: OwnersSide, about: str, what: str) -> str:
        """A request about where an idea stands: a move in the order, across the line, or back from those
        set aside. A move takes the place of an earlier move of the same idea that Claude has not been
        shown, and one that puts the idea back where it stood is not kept at all."""
        name, idea_id = self._idea_named(about)
        work = self._work(name, desk.sheet().shown)
        offer = ideas_view.offer(work, about, what)
        if offer is None:
            raise PressRefused(NO_SUCH_REQUEST)
        self._keep(desk, ideas_view.gives_way(work, idea_id, what), None)
        entry = desk.keep(requests.press(offer))
        if ideas_view.moves_nothing(self._work(name, desk.sheet().shown), entry.id):
            desk.take_back(entry.id)  # moved back to where it stood: nothing is asked of Claude
        return f"{site.opening_path(name, site.IDEAS.key)}#{idea_id}"

    def _idea_named(self, about: str) -> tuple[str, str]:
        """The opening and the idea that a name on the desk stands for; refused when there is none."""
        found = self._place_in_an_opening(about) if about.startswith(notes.IDEA) else None
        if found is None:
            raise PressRefused(NO_SUCH_IDEA)
        name, _, idea_id = about.removeprefix(notes.IDEA).partition("/")
        return name, idea_id

    def press_stop(self, about: str, reason: str, what: str = "") -> str:
        """The owner stopped an idea, or paused or stopped a run that is going, with their reason. The
        stop is in force from the press, and Claude is told as its next turn begins. Nothing is
        deleted. `what` says which of a run's two holds it is."""
        desk = self._needs_desk()
        if len(reason) > notes.NOTE_MOST:
            raise PressRefused(REASON_TOO_LONG)
        if about.startswith(notes.RUN):
            name, run, work = self._run_named(about, desk.sheet().shown)
            going = exploration_view.going(work)
            if what not in exploration_view.HOLDS:
                raise PressRefused(NOT_A_CHOICE)
            if going is None or going.run != run:
                raise PressRefused(RUN_NOT_GOING)
            held = exploration_view.held_run(work, run)
            if held is not None and held.entry.what is not None and held.entry.what.id == what:
                raise PressRefused(HELD_ALREADY)
            desk.keep(exploration_view.stop_press(work, run, what, reason))
            return f"{site.opening_path(name, site.EXPLORATION.key)}#going"
        name, idea_id = self._idea_named(about)
        work = self._work(name, desk.sheet().shown)
        said = idea_view.idea(work, idea_id)
        if said is None:
            raise PressRefused(NO_SUCH_IDEA)
        if said.stop is not None:
            raise PressRefused(STOPPED_ALREADY)
        if not said.can_stop:
            raise PressRefused(ASIDE_ALREADY)
        desk.keep(ideas_view.stop_press(work, idea_id, reason))
        return f"{site.idea_path(name, idea_id)}#steer"

    def _run_named(self, about: str, sheet: Sequence[Shown]) -> tuple[str, int, Work]:
        """The opening and the run that a name on the desk stands for; refused when there is none."""
        found = exploration_view.run_of(about)
        work = self._work_of(found[0], sheet) if found else None
        if found is None or work is None or found[1] not in {one.run for one in work.claim_set.explorations}:
            raise PressRefused(NO_SUCH_RUN)
        return found[0], found[1], work

    def press_lift(self, about: str) -> str:
        """The owner lifted their stop on an idea, or their pause or stop on a run. It holds back none
        of the three things that are theirs alone to allow, so the stop ends with the press."""
        desk = self._needs_desk()
        if about.startswith(notes.RUN):
            name, run, work = self._run_named(about, desk.sheet().shown)
            held = exploration_view.held_run(work, run)
            if held is None:
                raise PressRefused(NO_SUCH_STOP)
            desk.take_back(held.entry.id)
            return f"{site.opening_path(name, site.EXPLORATION.key)}#going"
        name, idea_id = self._idea_named(about)
        stop = ideas_view.stopped(self._work(name, desk.sheet().shown), idea_id)
        if stop is None:
            raise PressRefused(NO_SUCH_STOP)
        desk.take_back(stop.entry.id)
        return f"{site.idea_path(name, idea_id)}#steer"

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
        else:
            found = self._place_in_an_opening(place)
            if found is not None:
                return found
        raise PressRefused(NO_SUCH_PLACE)

    def _place_in_an_opening(self, place: str) -> tuple[Named, str] | None:
        """A statement, a step of its proof, an idea, a run of the search, or the checks of an opening,
        as a place on the desk."""
        kinds = (notes.STATEMENT, notes.STEP, notes.CHECKS, notes.IDEA, notes.RUN)
        kind = next((one for one in kinds if place.startswith(one)), "")
        name, _, rest = place.removeprefix(kind).partition("/")
        if not kind:
            return None
        try:
            work = self._work(name, None)
        except NoSuchPage:
            return None
        if kind == notes.CHECKS:
            back = f"{site.opening_path(name, site.EVIDENCE.key)}#you-can"
            return (evidence_view.about_checks(name, work.brief), back) if not rest else None
        if kind == notes.RUN:
            runs = {str(one.run) for one in work.claim_set.explorations}
            back = f"{site.opening_path(name, site.EXPLORATION.key)}#going"
            return (exploration_view.run_named(work, int(rest)), back) if rest in runs else None
        if kind == notes.IDEA:
            held = work.claim_set.ideas
            if held is None or rest not in {one.id for one in held.ideas}:
                return None
            return ideas_view.named(work, rest), f"{site.idea_path(name, rest)}#steer"
        claim_id, _, number = rest.partition("/")
        claim = next((one for one in work.claim_set.claims if one.id == claim_id), None)
        if claim is None:
            return None
        short, at = work.name_of(claim), site.statement_path(name, claim_id)
        if kind == notes.STATEMENT:
            named = statements_view.of_statement(name, work.brief, claim_id, short)
            return (named, at) if not number else None
        if number not in {str(step.n) for step in claim.proof}:
            return None
        return statements_view.of_step(name, claim_id, short, int(number)), f"{at}#step-{number}"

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

    def _yours(
        self, sheet: Sequence[Shown] | None, named: Named | None = None, label: str = notes.ON_THIS_PAGE
    ) -> Yours:
        now, later = for_you_view.open_counts(self._record()[0], sheet or ())
        if sheet is None:
            return Yours(now=now, later=later)
        return Yours(
            now=now,
            later=later,
            unsent=notes.unsent_words(sheet),
            note=None if named is None else notes.place(named, label, sheet),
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
        """The openings as the side bar lists them: those with a text on its way out first, then the
        others, each group in the order of their folders' names."""
        lines = (self._line(claim_set_id) for claim_set_id in self._openings.ids())
        return tuple(sorted(lines, key=lambda one: not one.stands))

    def _line(self, claim_set_id: str) -> OpeningLine:
        name = site.name_of(claim_set_id)
        try:
            held = self._openings.load(claim_set_id)
            shown = self._texts.of(claim_set_id)
        except Broken:
            # One opening that cannot be read must not take every page down with it: it says so on its row.
            return OpeningLine(name=name, title=name, brief=name, trouble=frame.CANNOT_BE_READ)
        current = in_hand(tuple(one.text for one in shown))
        one = next((one for one in shown if current is not None and one.text.name == current.name), None)
        stands, waits = ("", False) if one is None else (text_view.in_short(one), text_view.waits(one))
        opening, small = held.opening, frame.no_text_words(len(held.claims))
        if opening is None:
            return OpeningLine(name=name, title=name, brief=name, stands=stands, waits=waits, small=small)
        return OpeningLine(
            name=name,
            title=opening.title,
            brief=opening.brief,
            stands=stands,
            waits=waits,
            small=small,
            example=opening.example,
        )

    def _hub(self, lines: Sequence[OpeningLine]) -> Pill:
        try:
            return frame.hub_pill(hub.standing(self._hub_looks.looks()), lines)
        except Broken as wrong:
            return Pill(words="The record of looks at the hub cannot be read", says=str(wrong), wrong=True)
