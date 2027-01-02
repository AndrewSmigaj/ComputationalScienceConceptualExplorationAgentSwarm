"""The map of the pages: every page the sketches draw, where it is served, and whether it is built.

The side bar, the tabs of an opening and the routes of the web face are all read from here, so a page is
switched on in one place. A page with no path is sketched and not built: it is shown grey and leads nowhere.
"""

from __future__ import annotations

from dataclasses import dataclass

NOT_BUILT = "sketched, not built"


@dataclass(frozen=True)
class Page:
    key: str
    label: str
    path: str = ""  # where it is served; empty while the page is sketched and not built

    @property
    def built(self) -> bool:
        return bool(self.path)


@dataclass(frozen=True)
class Tab:
    """One page of an opening. Every opening has the same tabs."""

    key: str
    label: str
    built: bool = False


TODAY = Page("today", "Today")
FOR_YOU = Page("for-you", "For you", "/for-you")
BOARD = Page("hub-board", "Board")
DIRECTIONS = Page("hub-map", "Directions")
PROCESS = Page("process", "Process")
EXPLORATION_TECHNIQUES = Page("exploration-techniques", "Exploration techniques")
DOMAINS = Page("domains", "Domains")
KNOWN_TECHNIQUES = Page("techniques", "Known techniques")
KEY = Page("key", "Key: marks and words", "/key")
DECISIONS = Page("decisions", "Decisions")
DOCUMENTS = Page("documents", "Documents")
ASKED = Page("lab", "Asked of other models")

# The side bar, top to bottom. The openings stand between the first group and the second.
FIRST = (TODAY, FOR_YOU)
OPENINGS = "Openings"
GROUPS: tuple[tuple[str, tuple[Page, ...]], ...] = (
    ("The hub", (BOARD, DIRECTIONS)),
    ("The method", (PROCESS, EXPLORATION_TECHNIQUES, DOMAINS, KNOWN_TECHNIQUES, KEY)),
    ("The record", (DECISIONS, DOCUMENTS, ASKED)),
)
PAGES = (*FIRST, *(page for _, pages in GROUPS for page in pages))

SUMMARY = Tab("summary", "Summary", built=True)
STATEMENTS = Tab("statements", "Statements", built=True)
EVIDENCE = Tab("evidence", "Evidence", built=True)
FEEDBACK = Tab("feedback", "Feedback", built=True)
TEXT = Tab("text", "Text", built=True)
IDEAS = Tab("ideas", "Ideas", built=True)
EXPLORATION = Tab("exploration", "Exploration", built=True)
TABS = (
    SUMMARY,
    EXPLORATION,
    IDEAS,
    STATEMENTS,
    EVIDENCE,
    FEEDBACK,
    TEXT,
)

HOME = "/"
STATIC = "/static"
OPENING = "/openings/{name}/{tab}"
# One statement of an opening, under the tab that lists them.
STATEMENT = f"/openings/{{name}}/{STATEMENTS.key}/{{claim}}"
# One idea of an opening, under the tab that lists them.
IDEA = f"/openings/{{name}}/{IDEAS.key}/{{idea}}"
# Where the owner's presses are sent. Each records their word on their desk, and does nothing else.
ANSWER = f"{FOR_YOU.path}/answer"
SEND = f"{FOR_YOU.path}/send"
PICKS = f"{FOR_YOU.path}/picks"
CLEAR = f"{FOR_YOU.path}/clear"
TAKE_BACK = f"{FOR_YOU.path}/take-back"
NOTE = "/notes"
REQUEST = "/requests"
# A press that stops something, and the press that lifts such a stop. A stop is in force from the press.
STOP = "/stops"
LIFT = f"{STOP}/lift"
# A step of the search that the owner builds goes into their answer to what is tried next, and comes out
# of it again. Neither starts a step.
STEP = "/steps"
STEP_OUT = f"{STEP}/out"
PRESSES = (ANSWER, SEND, PICKS, CLEAR, TAKE_BACK, NOTE, REQUEST, STOP, LIFT, STEP, STEP_OUT)
# The parts of For you that a page leads to.
YOURS = f"{FOR_YOU.path}#yours"
SENT = f"{FOR_YOU.path}#sent"


def group_of(page: Page) -> str:
    """The heading of the side bar that a page stands under; none for the first pages."""
    return next((heading for heading, pages in GROUPS if page in pages), "")


def first_built(pages: tuple[Page, ...] = PAGES) -> Page | None:
    """Where the program's own address leads: For you once it is built, until then the first built page."""
    built = [page for page in pages if page.built]
    return next((page for page in built if page.key == FOR_YOU.key), built[0] if built else None)


def name_of(claim_set_id: str) -> str:
    """An opening's name in an address: the name of its folder."""
    return claim_set_id.rsplit("/", 1)[-1]


def opening_path(name: str, tab: str) -> str:
    return OPENING.format(name=name, tab=tab)


def statement_path(name: str, claim: str) -> str:
    return STATEMENT.format(name=name, claim=claim)


def idea_path(name: str, idea: str) -> str:
    return IDEA.format(name=name, idea=idea)
