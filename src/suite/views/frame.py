"""What goes round every page: the side bar, the bar across the top, and an opening's line with its tabs."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from suite.domain.hub import Found, Standing
from suite.views import site
from suite.views.notes import Place
from suite.views.site import NOT_BUILT, Page, Tab
from suite.views.wording import day, when

NOT_LOOKED = "The hub has not been looked at"
LOOKING_IS_CLAUDES = "Claude looks at the hub once, at the start of a working session. A page never looks."
CANNOT_BE_READ = "its records cannot be read"


@dataclass(frozen=True)
class Link:
    """Something a page names that may be opened. With no address it is shown grey and leads nowhere."""

    label: str
    href: str = ""
    on: bool = False  # the page being shown, or the part of the pages it belongs to
    small: str = ""  # a second line under the label
    says: str = ""  # what a pointer resting on it is told
    wrong: bool = False  # something is wrong with what it stands for
    count: int = 0  # a number shown beside it, when it is not nought


@dataclass(frozen=True)
class Group:
    heading: str
    links: tuple[Link, ...]
    tall: bool = False  # each of its rows has room for a second line


@dataclass(frozen=True)
class Pill:
    """A state said in a few words in the bar. Dashed, it waits; wrong, something is the matter."""

    words: str
    says: str
    dashed: bool = False
    wrong: bool = False
    href: str = ""  # where it leads, when it leads anywhere


@dataclass(frozen=True)
class OpeningLine:
    """An opening as the frame knows it. `trouble` says so when its records cannot be read."""

    name: str  # its name in an address
    title: str
    brief: str
    trouble: str = ""
    stands: str = ""  # where it stands, in a few words: how its text on the way out stands
    waits: bool = False  # a text of it is approved and on its way


@dataclass(frozen=True)
class Yours:
    """What of the owner's the frame shows on every page."""

    now: int = 0  # questions asked for now that still wait for their word
    later: int = 0  # questions for when they like that still wait
    unsent: str = ""  # what they keep and have not sent, counted in words; empty when nothing
    note: Place | None = None  # where a note on the page being shown is left; None without a desk


@dataclass(frozen=True)
class OpeningBar:
    title: str
    tabs: tuple[Link, ...]
    stands: str = ""  # where the opening stands, beside its title


@dataclass(frozen=True)
class Frame:
    title: str  # of the browser's tab
    side: tuple[Group, ...]
    crumbs: tuple[Link, ...]  # where the page is; the last one is the page itself
    hub: Pill
    key: Link
    for_you: Link
    opening: OpeningBar | None = None
    unsent: Link | None = None  # what the owner keeps and has not sent, leading to where it is sent from
    note: Place | None = None  # where a note on this page is left


NEEDS_YOUR_WORD = "needs your word now"


def _link(page: Page, current: str = "", yours: Yours | None = None) -> Link:
    asked = yours.now if yours is not None and page == site.FOR_YOU else 0
    return Link(
        label=page.label,
        href=page.path,
        on=bool(current) and page.key == current,
        says=(NEEDS_YOUR_WORD if asked else "") if page.built else NOT_BUILT,
        count=asked,
    )


def for_you_words(yours: Yours) -> str:
    """The pill of the bar that leads to For you: how much waits for the owner's word."""
    parts = [f"{yours.now} now"] if yours.now else []
    if yours.later:
        parts.append(f"{yours.later} when you like")
    return f"{site.FOR_YOU.label}: {' · '.join(parts)}" if parts else site.FOR_YOU.label


def first_tab(name: str, tabs: Sequence[Tab] = site.TABS) -> str:
    """Where an opening's name leads: its first built page; nowhere while none is built."""
    return next((site.opening_path(name, tab.key) for tab in tabs if tab.built), "")


def _opening_link(one: OpeningLine, current: str, tabs: Sequence[Tab]) -> Link:
    if one.trouble:
        return Link(label=one.brief, small=one.trouble, wrong=True)
    href = first_tab(one.name, tabs)
    stands = one.stands[:1].upper() + one.stands[1:]
    return Link(
        label=one.brief, href=href, on=one.name == current, small=stands, says="" if href else NOT_BUILT
    )


def side_bar(
    openings: Sequence[OpeningLine],
    page: str = "",
    opening: str = "",
    tabs: Sequence[Tab] = site.TABS,
    yours: Yours | None = None,
) -> tuple[Group, ...]:
    """The side bar with the page being shown marked: `page` is a page's key, `opening` an opening's name."""
    return (
        Group("", tuple(_link(one, page, yours) for one in site.FIRST)),
        Group(site.OPENINGS, tuple(_opening_link(one, opening, tabs) for one in openings), tall=True),
        *(Group(heading, tuple(_link(one, page) for one in pages)) for heading, pages in site.GROUPS),
    )


def texts_waiting(openings: Sequence[OpeningLine]) -> tuple[str, str]:
    """How many approved texts are on their way, in words to stand after the hub's state, and where the
    first of them is shown. Both are empty when none waits."""
    waiting = [one for one in openings if one.waits]
    if not waiting:
        return "", ""
    words = "1 text waits" if len(waiting) == 1 else f"{len(waiting)} texts wait"
    return f" · {words}", site.opening_path(waiting[0].name, site.TEXT.key)


def hub_pill(standing: Standing | None, openings: Sequence[OpeningLine] = ()) -> Pill:
    """The hub's state as last looked at, and beside it how many texts wait to go there."""
    waiting, href = texts_waiting(openings)
    if standing is None:
        return Pill(words=f"{NOT_LOOKED}{waiting}", says=LOOKING_IS_CLAUDES, dashed=True, href=href)
    off = standing.found is Found.OFF
    words = "The hub is switched off" if off else "The hub is on"
    found = "Found switched off" if off else "Found on"
    says = f"{found} at each look since {day(standing.since)}. Last looked: {when(standing.looked)}."
    return Pill(words=f"{words}{waiting}", says=says, dashed=off, href=href)


def _bar(yours: Yours) -> tuple[Link, Link, Link | None]:
    """The right of the bar beside the hub's state: the way to the key, the way to what waits for the owner,
    and what they keep and have not sent."""
    key = Link(label="Key", href=site.KEY.path, says="" if site.KEY.built else NOT_BUILT)
    for_you = Link(
        label=for_you_words(yours),
        href=site.FOR_YOU.path,
        says="" if site.FOR_YOU.built else NOT_BUILT,
    )
    unsent = Link(label=f"Not sent: {yours.unsent} · send", href=site.YOURS) if yours.unsent else None
    return key, for_you, unsent


def of_page(page: Page, openings: Sequence[OpeningLine], hub: Pill, yours: Yours = Yours()) -> Frame:
    """The frame round one of the side bar's pages."""
    heading = site.group_of(page)
    group = next((pages for name, pages in site.GROUPS if name == heading), ())
    lead = next((one.path for one in group if one.built and one != page), "")
    crumbs = (*((Link(heading, href=lead),) if heading else ()), Link(page.label, on=True))
    key, for_you, unsent = _bar(yours)
    return Frame(
        title=page.label,
        side=side_bar(openings, page=page.key, yours=yours),
        crumbs=crumbs,
        hub=hub,
        key=key,
        for_you=for_you,
        unsent=unsent,
        note=yours.note,
    )


def of_nowhere(words: str, openings: Sequence[OpeningLine], hub: Pill, yours: Yours = Yours()) -> Frame:
    """The frame round a page that says there is nothing at an address."""
    key, for_you, unsent = _bar(yours)
    return Frame(
        title=words,
        side=side_bar(openings, yours=yours),
        crumbs=(Link(words, on=True),),
        hub=hub,
        key=key,
        for_you=for_you,
        unsent=unsent,
    )


def of_opening(
    opening: OpeningLine,
    tab: Tab,
    openings: Sequence[OpeningLine],
    hub: Pill,
    tabs: Sequence[Tab] = site.TABS,
    yours: Yours = Yours(),
) -> Frame:
    """The frame round one page of an opening: the opening's line and its tabs under the bar."""
    drawn = tuple(
        Link(
            label=one.label,
            href=site.opening_path(opening.name, one.key) if one.built else "",
            on=one.key == tab.key,
            says="" if one.built else NOT_BUILT,
        )
        for one in tabs
    )
    lead = first_tab(opening.name, tabs)
    key, for_you, unsent = _bar(yours)
    return Frame(
        title=f"{tab.label} · {opening.brief}",
        side=side_bar(openings, opening=opening.name, tabs=tabs, yours=yours),
        crumbs=(Link(opening.brief, href=lead), Link(tab.label, on=True)),
        hub=hub,
        key=key,
        for_you=for_you,
        opening=OpeningBar(title=opening.title, tabs=drawn, stands=opening.stands),
        unsent=unsent,
        note=yours.note,
    )
