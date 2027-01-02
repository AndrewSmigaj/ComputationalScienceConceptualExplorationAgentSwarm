"""The Ideas of an opening: the count from the ideas found down to the candidates, and the ideas by where
they stand, as a ranked list and as the attempts (how far the work on each got).

The page shows the record with the owner's own word on top: a row they moved stands at its new place and
says so, and an idea they stopped stands with those set aside, until Claude has carried the word out or
they have taken it back. Nothing here writes the record: every press is a request or a stop on the desk."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field, replace

from suite.domain import desk
from suite.domain import explorations as search_rules
from suite.domain import ideas as rules
from suite.domain.desk import Kind, Named, Shown
from suite.domain.ideas import Cost, Idea, Ideas, NotDone, Stage
from suite.domain.readings import Plain
from suite.views import marks, notes, requests, site
from suite.views import search as said
from suite.views import text as text_view
from suite.views.opening import Ref, Work
from suite.views.search import OUR_OWN, Came, Tag, came
from suite.views.statements import Option
from suite.views.text import StoppedIdea
from suite.views.wording import capital, n_of, when

RANKED, MAP, ATTEMPTS = "", "map", "attempts"
VIEWS = ((RANKED, "Ranked"), (MAP, "Map"), (ATTEMPTS, "Attempts"))
ANY = ""
EARLIER = "earlier"  # the value of the filter by domain that stands for our own earlier work
FROM_OPENING = "opening"  # the value of the filter by start that stands for the opening itself
# What a request about where an idea stands asks for, as the desk keeps it.
CANDIDATE, BELOW, ABOVE, BENEATH = "candidate", "below", "above:", "beneath:"
STOP = "stop"
STOPPED = "Stopped by you"
NO_REASON = "You gave no reason."
PAGE = 25  # how many rows a long list shows before it asks
FLAT_MOST = 25  # up to this many ideas set aside are one list; more are grouped by reason
MOVED, STOPPED_MARK = "moved by you", "stopped by you"
COST_WORDS = {
    Cost.NONE: "nothing to do",
    Cost.SMALL: "under an hour of Claude’s work, no other model",
    Cost.MEDIUM: "one working session of Claude’s, no other model",
    Cost.LARGE: "several sessions, or a tool we do not have yet",
}
THE_ORDER = (
    "The order sets what is gained if an idea holds against what its next check costs; both are on every "
    "row, so you can disagree. Move a row with the arrows and the order is yours: Claude works from the "
    "top. A move waits with your other answers until you send them; until then the record is unchanged."
)
THE_LINE = (
    "Claude drew it here: below it, the next check costs more than what is gained if the idea holds. Each "
    "row gives both, so you can disagree."
)
KEPT_ALL = (
    "A dead end is a result, and so is a known technique. “Bring back” returns an idea to the candidates, "
    "at the bottom of the order. It waits with your other answers until you send them."
)
NO_MOVES_FILTERED = "Show all the ideas to move a row: a move is said against the rows next to it."
# How the filter from everything found down to the candidates works, as Claude proposes it. The owner has
# not decided it; the page shows it, marked as proposed, once the ideas set aside are grouped by reason.
HOW_FILTERED = (
    (
        "Who sets an idea aside",
        "Claude, alone, as each step ends. No other model is asked: another model looks only at candidates.",
    ),
    ("What is kept", "Everything. An idea set aside keeps one line that says why, and nothing is deleted."),
    (
        "A known technique is a result",
        "It is filed in the library with its source opened. It is never dropped.",
    ),
    (
        "Yours",
        "Bring any idea back, set one aside yourself, or move the line. Each waits with your other answers "
        "until you send them.",
    ),
)
STILL_A_START = "Still a place to start"
LANE_NOTES = {
    Stage.NO_STATEMENT: "an idea, or tried in the run, with nothing written down to check",
    Stage.STATED: "a statement with its proof in numbered steps",
    Stage.CHECK_PASSES: "a script or a Lean file passes, at least for a part",
    Stage.LOOKED_AT: "another model was shown a statement and tried to break it",
    Stage.IN_A_TEXT: "a text rests on it; it goes only with your yes",
    Stage.ON_THE_HUB: "posted, with what the hub answered",
}
A_COLUMN_IS = (
    "A column is a stage, not a verdict: an idea that was looked at can still rest on statements that are "
    "only partly checked. The dots on each card show that."
)
DONE_FOR_NOW = (Stage.IN_A_TEXT, Stage.ON_THE_HUB)


@dataclass(frozen=True)
class Press:
    """A press that asks Claude to change where an idea stands."""

    about: str
    what: str
    label: str
    says: str


@dataclass(frozen=True)
class Yours:
    """The owner's own word on a row, while it is in play."""

    words: str  # moved by you, stopped by you
    state: str  # not sent, sent, read by Claude
    entry: str  # its number on the desk
    stop: bool = False  # a stop: it is lifted on the idea's own page
    reason: str = ""  # the owner's reason for a stop, in their words


@dataclass(frozen=True)
class Chip:
    """A statement by its number, with how far it is trusted."""

    ref: Ref
    trust: marks.Trust


@dataclass(frozen=True)
class Row:
    """One idea in a list."""

    ref: Ref
    line: Plain | None
    came: Came
    why: str
    gain: str
    cost: str
    cost_words: str
    next_check: str
    stage: marks.Stage
    statements: tuple[Chip, ...]
    looks: int
    place: int = 0  # its place among the candidates to work on; 0 where it has none
    reason: str = ""  # the reason it was set aside under
    presses: tuple[Press, ...] = ()
    yours: Yours | None = None
    text: str = ""  # the text that rests on it, by its title
    text_stands: str = ""
    began: str = ""  # how many steps of the search started from it
    start_href: str = ""  # where a step that starts from it is built


@dataclass(frozen=True)
class Box:
    """One count of the strip that narrows from the ideas found to those in a text."""

    big: str
    label: str
    small: str
    href: str


@dataclass(frozen=True)
class Listed:
    """A long list as far as it is shown."""

    rows: tuple[Row, ...]
    total: int
    more: tuple[tuple[str, str], ...] = ()  # what the address that shows more of it asks for
    more_words: str = ""  # how many are not shown
    show: str = ""  # what the press that shows more says
    anchor: str = ""


@dataclass(frozen=True)
class Group:
    reason: str
    anchor: str
    listed: Listed


@dataclass(frozen=True)
class Line:
    """The line between the candidates and the ideas kept below them."""

    words: str
    up: Press | None
    down: Press | None


@dataclass(frozen=True)
class Link:
    label: str
    href: str
    on: bool = False


@dataclass(frozen=True)
class Query:
    """What narrows the page and how much of its long lists is shown, as its address says it."""

    view: str = RANKED
    start: str = ANY  # where the step that made an idea started: the opening, or an idea
    domain: str = ANY
    technique: str = ANY  # a technique of the chain that made an idea, by its code
    stage: str = ANY
    search: str = ""
    shown: Mapping[str, int] = field(default_factory=dict)


@dataclass(frozen=True)
class IdeasPage:
    lead: str
    boxes: tuple[Box, ...]
    under: str
    views: tuple[Link, ...]
    starts: tuple[Option, ...]  # empty where no run of the search is recorded
    domains: tuple[Option, ...]
    techniques: tuple[Option, ...]  # empty where no run of the search is recorded
    stages: tuple[Option, ...]
    search: str
    filtered: bool
    found: str
    work: tuple[Row, ...]
    work_head: str
    line: Line | None
    below: Listed | None
    done: tuple[Row, ...]
    aside: tuple[Group, ...]
    aside_total: int
    aside_flat: bool
    how_filtered: tuple[tuple[str, str], ...]  # empty while the ideas set aside are few enough for one list
    here: str
    text_href: str
    desk: bool
    trouble: tuple[str, ...] = ()
    the_order: str = THE_ORDER
    kept_all: str = KEPT_ALL
    no_moves: str = NO_MOVES_FILTERED
    earlier_wording: str = "written for an earlier wording"


@dataclass(frozen=True)
class Card:
    ref: Ref
    tags: tuple[Tag, ...]
    statements: tuple[Chip, ...]
    foot: str


@dataclass(frozen=True)
class Lane:
    name: str
    note: str
    cards: tuple[Card, ...]


@dataclass(frozen=True)
class BoardPage:
    lead: str
    views: tuple[Link, ...]
    domains: tuple[Option, ...]
    legend: tuple[marks.Trust, ...]
    lanes: tuple[Lane, ...]
    aside: tuple[Card, ...]
    aside_total: int
    reading: str
    here: str
    ranked: str
    trouble: tuple[str, ...] = ()


# ---------- the record with the owner's word on top ----------


@dataclass(frozen=True)
class Arranged:
    """The ideas as the page shows them: the record, with what the owner has asked for or stopped."""

    ideas: Ideas
    yours: Mapping[str, Shown]  # the owner's latest word in play on an idea, by the idea's number


def place(opening: str, idea_id: str) -> str:
    """One idea, by the name the desk keeps it under."""
    return f"{notes.IDEA}{opening}/{idea_id}"


def named(work: Work, idea_id: str) -> Named:
    ref = work.idea_ref(idea_id)
    return Named(id=place(work.name, idea_id), words=f"{idea_id} “{ref.name}” of “{work.brief}”")


def _in_play(one: Shown) -> bool:
    """Whether an entry still moves an idea on the page: a stop that holds, or a request Claude has not
    answered and the owner has not taken back."""
    entry = one.entry
    if entry.kind is Kind.STOP:
        return one.holds
    return entry.kind is Kind.REQUEST and entry.taken_back is None and entry.reply is None


def _applied(record: Ideas, idea_id: str, entry: desk.Entry) -> Ideas:
    what = entry.what.id if entry.what else ""
    if entry.kind is Kind.STOP:
        reason = entry.note.strip() or NO_REASON
        return rules.set_aside(rules.with_reason(record, STOPPED), idea_id, STOPPED, reason)
    if what == CANDIDATE:
        return rules.to_candidates(record, idea_id)
    if what == BELOW:
        return rules.below_the_line(record, idea_id)
    if what.startswith(ABOVE):
        return rules.moved(record, idea_id, above=what.removeprefix(ABOVE))
    if what.startswith(BENEATH):
        return rules.moved(record, idea_id, beneath=what.removeprefix(BENEATH))
    raise NotDone(f"'{what}' asks for nothing the page offers")


def in_play(work: Work, idea_id: str = "") -> tuple[Shown, ...]:
    """What the owner has asked for or stopped on the ideas of an opening and is still in play, in the
    order it was pressed: on one idea, or on all of them."""
    under = place(work.name, idea_id)
    mine = (
        one
        for one in work.sheet or ()
        if _in_play(one)
        and (one.entry.about.id == under if idea_id else one.entry.about.id.startswith(under))
    )
    return tuple(sorted(mine, key=lambda one: desk.number_of(one.entry)))


def arranged(work: Work, without: str = "") -> Arranged | None:
    """The ideas with the owner's word on top; None when the opening has no record of ideas. A word that
    no longer fits the record (Claude has carried it out, or the idea stands elsewhere now) moves nothing.
    `without` names one entry of the desk to leave out."""
    record = work.claim_set.ideas
    if record is None:
        return None
    yours: dict[str, Shown] = {}
    under = place(work.name, "")
    for one in in_play(work):
        if one.entry.id == without:
            continue
        idea_id = one.entry.about.id.removeprefix(under)
        try:
            record = _applied(record, idea_id, one.entry)
        except NotDone:
            continue
        yours[idea_id] = one
    return Arranged(ideas=record, yours=yours)


# ---------- one idea as a row ----------


def chips(work: Work, idea_id: str) -> tuple[Chip, ...]:
    return tuple(
        Chip(ref=work.ref(one.id), trust=marks.trust(work.trusts[one.id].in_a_word))
        for one in work.claims_of(idea_id)
    )


def looks(work: Work, idea_id: str) -> int:
    claims = {one.id for one in work.claims_of(idea_id)}
    return sum(1 for review in work.claim_set.reviews if review.claim in claims)


def owners_word(one: Shown | None) -> Yours | None:
    if one is None:
        return None
    stop = one.entry.kind is Kind.STOP
    return Yours(
        words=STOPPED_MARK if stop else MOVED,
        state=f"in force since {when(one.entry.kept)}" if stop else notes.stands(one),
        entry=one.entry.id,
        stop=stop,
        reason=one.entry.note if stop else "",
    )


def _row(work: Work, shown: Arranged, idea: Idea, position: int = 0, presses: Sequence[Press] = ()) -> Row:
    line = work.idea_line(idea)
    current = work.current
    stage = work.stage(idea)
    rests = stage in DONE_FOR_NOW and current is not None
    return Row(
        ref=work.idea_ref(idea.id),
        line=line,
        came=came(work, idea),
        why=idea.stands.why,
        gain=line.more if line else "",
        cost=idea.next_cost.value,
        cost_words=COST_WORDS[idea.next_cost],
        next_check=idea.next_check,
        stage=marks.stage(stage.value),
        statements=chips(work, idea.id),
        looks=looks(work, idea.id),
        place=position,
        reason=idea.stands.reason,
        presses=tuple(presses),
        yours=owners_word(shown.yours.get(idea.id)),
        text=current.text.title if rests and current else "",
        text_stands=text_view.in_short(current) if rests and current else "",
        began=said.began(work, idea.id),
        start_href=said.start_href(work, idea.id) if work.search else "",
    )


def _press(work: Work, idea: Idea, what: str, label: str, says: str) -> Press:
    return Press(about=place(work.name, idea.id), what=what, label=label, says=says)


def _said(work: Work, idea: Idea) -> str:
    return f"“{work.idea_ref(idea.id).name}”"


@dataclass(frozen=True)
class _Sections:
    work: tuple[Row, ...]
    line: Line | None
    below: tuple[Row, ...]
    done: tuple[Row, ...]
    aside: tuple[tuple[str, tuple[Row, ...]], ...]


def _sections(work: Work, shown: Arranged) -> _Sections:
    """Every idea as a row, under where it stands, with the presses its row offers."""
    record = shown.ideas
    candidates = rules.candidates(record)
    to_work = [one for one in candidates if work.stage(one) not in DONE_FOR_NOW]
    done = [one for one in candidates if work.stage(one) in DONE_FOR_NOW]
    kept_below = rules.below(record)
    rows = []
    for at, idea in enumerate(to_work):
        presses = []
        if at > 0:
            other = to_work[at - 1]
            presses.append(
                _press(work, idea, f"{ABOVE}{other.id}", "▲", f"Move it above {_said(work, other)}")
            )
        if at + 1 < len(to_work):
            other = to_work[at + 1]
            says = f"Move it beneath {_said(work, other)}"
            presses.append(_press(work, idea, f"{BENEATH}{other.id}", "▼", says))
        rows.append(_row(work, shown, idea, at + 1, presses))
    line = None
    if kept_below:
        last, first = (to_work[-1] if to_work else None), kept_below[0]
        line = Line(
            words=THE_LINE,
            up=_press(work, last, BELOW, "Move the line up", f"Put {_said(work, last)} below the line")
            if last
            else None,
            down=_press(
                work, first, CANDIDATE, "Move the line down", f"Make {_said(work, first)} a candidate"
            ),
        )
    below_rows = tuple(
        _row(
            work,
            shown,
            idea,
            len(to_work) + at + 1,
            [_press(work, idea, CANDIDATE, "Make it a candidate", "Make it a candidate")],
        )
        for at, idea in enumerate(kept_below)
    )
    aside = tuple(
        (
            reason,
            tuple(
                _row(
                    work,
                    shown,
                    idea,
                    presses=[]
                    if reason == STOPPED
                    else [_press(work, idea, CANDIDATE, "Bring back", "Bring it back to the candidates")],
                )
                for idea in under
            ),
        )
        for reason, under in rules.by_reason(record)
    )
    return _Sections(
        work=tuple(rows),
        line=line,
        below=below_rows,
        done=tuple(_row(work, shown, idea) for idea in done),
        aside=aside,
    )


# ---------- the ranked list ----------


def _n(number: int, one: str = "idea") -> str:
    return f"{number} {one}" if number == 1 else f"{number} {one}s"


def runs(record: Ideas) -> str:
    """The runs that made the ideas, in the few words a count is followed by."""
    return f"run {record.runs[0].n}" if len(record.runs) == 1 else f"{len(record.runs)} runs"


@dataclass(frozen=True)
class Short:
    """The ideas of an opening in a few numbers, and those to work on next, as another page says them."""

    total: int
    runs: str
    work: tuple[Row, ...]  # the candidates to work on, in order
    split: str  # how many to work on, in a text, below the line, set aside
    href: str


def in_short(work: Work) -> Short | None:
    """The ideas in short, with the owner's own word on top; None when the opening has no record of
    ideas."""
    shown = arranged(work)
    if shown is None:
        return None
    every = _sections(work, shown)
    aside = sum(len(rows) for _, rows in every.aside)
    split = [
        f"{len(every.work)} to work on",
        f"{len(every.done)} in the text" if every.done else "",
        f"{len(every.below)} below the line" if every.below else "",
        f"{aside} set aside" if aside else "",
    ]
    return Short(
        total=len(shown.ideas.ideas),
        runs=runs(shown.ideas),
        work=every.work,
        split=" · ".join(one for one in split if one),
        href=site.opening_path(work.name, site.IDEAS.key),
    )


def _matches(row: Row, idea: Idea, made: search_rules.Placed | None, query: Query) -> bool:
    if query.stage and row.stage.word != query.stage:
        return False
    if query.start and (made is None or (made.step.start or FROM_OPENING) != query.start):
        return False
    if query.technique and (made is None or query.technique not in made.step.codes()):
        return False
    borrowed = {frame.domain or EARLIER for frame in idea.frames}
    if query.domain and query.domain not in borrowed:
        return False
    line = row.line.says if row.line else ""
    words = " ".join((idea.id, idea.title, idea.statement, row.ref.name, line)).lower()
    return all(word in words for word in query.search.lower().split())


def _asking(query: Query, **changed: int) -> tuple[tuple[str, str], ...]:
    """What the page's address asks for: its view, its filter and how much of each long list it shows.
    The web face writes it into the address."""
    held: dict[str, object] = {
        "view": query.view,
        "start": query.start,
        "domain": query.domain,
        "technique": query.technique,
        "stage": query.stage,
        "q": query.search,
        **query.shown,
        **changed,
    }
    return tuple((name, str(value)) for name, value in held.items() if value not in ("", 0))


def _listed(rows: Sequence[Row], key: str, query: Query, anchor: str, where: str) -> Listed:
    """A long list as far as the address asks to see it; `where` says what the rest is part of."""
    showing = max(query.shown.get(key, PAGE), PAGE)
    rest = len(rows) - showing
    if rest <= 0:
        return Listed(rows=tuple(rows), total=len(rows))
    return Listed(
        rows=tuple(rows[:showing]),
        total=len(rows),
        more=_asking(query, **{key: showing + PAGE}),
        more_words=f"{rest} more {where}",
        show=f"Show {min(rest, PAGE)} more",
        anchor=anchor,
    )


def _start_options(work: Work, chosen: str) -> tuple[Option, ...]:
    """Where the steps of the search started; nothing to choose where no run is recorded."""
    steps = work.search
    if not steps:
        return ()
    ideas = search_rules.starts(steps)
    return (
        Option(ANY, "anywhere", on=not chosen),
        Option(FROM_OPENING, said.THE_OPENING, on=chosen == FROM_OPENING),
        *(Option(one, f"{one} {work.idea_ref(one).name}".strip(), on=chosen == one) for one in ideas),
    )


def _technique_options(work: Work, chosen: str) -> tuple[Option, ...]:
    """The techniques the steps of the search chained, by the levels of the manual."""
    used = sorted({code for one in work.search for code in one.step.codes()})
    if not used:
        return ()
    names = said.technique_names(work)
    return (
        Option(ANY, "any", on=not chosen),
        *(Option(code, names.get(code, code), on=chosen == code) for code in used),
    )


def _domain_options(record: Ideas, chosen: str) -> tuple[Option, ...]:
    used = {frame.domain or EARLIER for idea in record.ideas for frame in idea.frames}
    named_ = [(one.name, capital(one.name)) for one in record.domains if one.name in used]
    if EARLIER in used:
        named_.append((EARLIER, OUR_OWN.name))
    return (
        Option(ANY, "all", on=not chosen),
        *(Option(value, label, on=value == chosen) for value, label in named_),
    )


def views(here: str, view: str) -> tuple[Link, ...]:
    return tuple(
        Link(label=label, href=f"{here}?view={key}" if key else here, on=key == view) for key, label in VIEWS
    )


def _boxes(work: Work, record: Ideas, sections: _Sections, here: str) -> tuple[Box, ...]:
    candidates = [*sections.work, *sections.done]
    put_aside = sum(len(rows) for _, rows in sections.aside)
    kept = len(candidates) + len(sections.below)
    drawn = (
        "above the line; the line is yours to move" if sections.below else "no line drawn: every idea kept"
    )
    if sections.done:
        # The list below counts the candidates to work on; those in a text stand apart under it.
        drawn = f"{len(sections.work)} to work on · {len(sections.done)} in a text"
    current = work.current
    return (
        Box(
            str(len(record.ideas)),
            "ideas found",
            f"by {_n(rules.steps(record), 'step')} of {runs(record)}",
            here,
        ),
        Box(
            str(kept),
            "kept after filtering",
            f"{put_aside} set aside, each with its reason" if put_aside else "none set aside",
            f"{here}#aside",
        ),
        Box(str(len(candidates)), "candidates", drawn, f"{here}#candidates"),
        Box(
            str(sum(1 for row in candidates if row.statements)),
            "worked into a statement",
            "something that can be checked",
            site.opening_path(work.name, site.STATEMENTS.key),
        ),
        Box(
            str(len(sections.done)),
            "in a text",
            "the text that waits" if current is not None else "no text is on its way out",
            site.opening_path(work.name, site.TEXT.key),
        ),
    )


def _under(record: Ideas, sections: _Sections) -> str:
    """What is said under the strip of counts while no line is drawn."""
    if sections.below:
        return ""
    return (
        f"No line is drawn: with {_n(len(record.ideas))}, every one that was not set aside after work "
        "is a candidate. A search is meant to make hundreds and keep a handful."
    )


@dataclass(frozen=True)
class Counted:
    """The strip of counts, with what is said under it and how many ideas are still to work on."""

    boxes: tuple[Box, ...]
    under: str
    to_work_on: int


def counted(work: Work) -> Counted | None:
    """The count from the ideas found down to those in a text, as every page of the search shows it;
    None when the opening has no record of ideas."""
    shown = arranged(work)
    if shown is None:
        return None
    every = _sections(work, shown)
    here = site.opening_path(work.name, site.IDEAS.key)
    return Counted(_boxes(work, shown.ideas, every, here), _under(shown.ideas, every), len(every.work))


def ideas(work: Work, query: Query | None = None) -> IdeasPage | None:
    """The ranked list of an opening's ideas; None when it has no record of ideas. A filter that names
    nothing lets everything through."""
    query = query or Query()
    shown = arranged(work)
    if shown is None:
        return None
    record, here = shown.ideas, site.opening_path(work.name, site.IDEAS.key)
    by_id = {one.id: one for one in record.ideas}
    stages_used = {work.stage(one).value for one in record.ideas}
    domains = _domain_options(record, query.domain)
    starts = _start_options(work, query.start)
    techniques = _technique_options(work, query.technique)
    query = Query(
        view=RANKED,
        start=query.start if query.start in {one.value for one in starts} else ANY,
        domain=query.domain if query.domain in {one.value for one in domains} else ANY,
        technique=query.technique if query.technique in {one.value for one in techniques} else ANY,
        stage=query.stage if query.stage in stages_used else ANY,
        search=query.search.strip(),
        shown=query.shown,
    )
    filtered = bool(query.start or query.domain or query.technique or query.stage or query.search)
    made = {one.id: search_rules.maker(work.search, one.id) for one in record.ideas}
    every = _sections(work, shown)

    def through(rows: Sequence[Row]) -> tuple[Row, ...]:
        return tuple(row for row in rows if _matches(row, by_id[row.ref.number], made[row.ref.number], query))

    def still(rows: Sequence[Row]) -> tuple[Row, ...]:
        # A move is said against the rows next to it, so a filtered list offers none.
        found = through(rows)
        if filtered or work.sheet is None:
            return tuple(_without_presses(row) for row in found)
        return found

    work_rows, below_rows, done = still(every.work), still(every.below), through(every.done)
    aside = [(reason, still(rows)) for reason, rows in every.aside]
    aside = [(reason, rows) for reason, rows in aside if rows]
    aside_total = sum(len(rows) for _, rows in aside)
    total = len(work_rows) + len(below_rows) + len(done) + aside_total
    line = every.line if not filtered and work.sheet is not None else None
    if every.line and line is None:
        line = Line(words=every.line.words, up=None, down=None)
    heading = "Candidates" if every.below and not done else "Candidates to work on"
    return IdeasPage(
        lead=(
            f"{_n(len(record.ideas))} from {runs(record)}, each made by one step of the search. The "
            "candidates come first: number 1 is where Claude would spend the next effort, and the order "
            "is yours to change."
        ),
        boxes=_boxes(work, record, every, here),
        under=_under(record, every),
        views=views(here, RANKED),
        starts=tuple(replace(one, on=one.value == query.start) for one in starts),
        domains=domains,
        techniques=tuple(replace(one, on=one.value == query.technique) for one in techniques),
        stages=(
            Option(ANY, "any", on=not query.stage),
            *(
                Option(one.value, one.value, on=one.value == query.stage)
                for one in Stage
                if one.value in stages_used
            ),
        ),
        search=query.search,
        filtered=filtered,
        found=f"{total} of {_n(len(record.ideas))}" if filtered else "",
        work=work_rows,
        work_head=f"{heading} · {len(work_rows)}",
        line=line,
        below=_listed(below_rows, "below", query, "below", "below the line") if every.below else None,
        done=done,
        aside=tuple(
            Group(
                reason=reason,
                anchor=f"aside-{at}",
                listed=_listed(rows, f"aside{at}", query, f"aside-{at}", "under this reason"),
            )
            for at, (reason, rows) in enumerate(aside)
        ),
        aside_total=aside_total,
        aside_flat=aside_total <= FLAT_MOST,
        how_filtered=() if aside_total <= FLAT_MOST else (*HOW_FILTERED, _still_a_start(work, shown.ideas)),
        here=here,
        text_href=site.opening_path(work.name, site.TEXT.key),
        desk=work.sheet is not None,
        trouble=work.trouble,
    )


def _still_a_start(work: Work, ideas: Ideas) -> tuple[str, str]:
    """That an idea set aside can start a step, with how often the search has done so."""
    aside = {one.id for one in ideas.ideas if one.stands.where is rules.Where.ASIDE}
    began = sum(1 for one in work.search if one.step.start in aside)
    done = f" {capital(n_of(began, 'step'))} of the search started from an idea that is now set aside."
    return STILL_A_START, "An idea set aside can start a step." + (done if began else "")


def _without_presses(row: Row) -> Row:
    return replace(row, presses=())


# ---------- what a press may ask ----------


def offer(work: Work, about: str, what: str) -> requests.Offer | None:
    """The request a row of the page offers as things stand, by what it is about and what it asks; None
    when no row offers it."""
    shown = arranged(work)
    if shown is None:
        return None
    every = _sections(work, shown)
    rows = [*every.work, *every.below, *(row for _, rows in every.aside for row in rows)]
    at_the_line = [one for one in (every.line.up, every.line.down) if one] if every.line else []
    offered = [*(press for row in rows for press in row.presses), *at_the_line]
    press = next((one for one in offered if one.about == about and one.what == what), None)
    if press is None:
        return None
    idea_id = about.removeprefix(place(work.name, ""))
    return requests.Offer(
        about=named(work, idea_id),
        what=Named(id=press.what, words=press.says),
        says=press.says,
        then="It waits with your other answers until you send them.",
    )


def _is_move(what: str) -> bool:
    return what.startswith((ABOVE, BENEATH))


def gives_way(work: Work, idea_id: str, what: str) -> tuple[str, ...]:
    """The owner's earlier moves of an idea in the order that a new move of it takes the place of: those
    Claude has not been shown. One it has read stays, and the new one is said after it. A request that
    takes an idea across the line, or brings it back, is no move in the order and gives way to none."""
    if not _is_move(what):
        return ()
    return tuple(
        one.entry.id
        for one in in_play(work, idea_id)
        if one.entry.kind is Kind.REQUEST
        and one.entry.picked_up is None
        and one.entry.what is not None
        and _is_move(one.entry.what.id)
    )


def moves_nothing(work: Work, entry_id: str) -> bool:
    """Whether the ideas stand the same with an entry of the owner's as without it: a row moved back to
    where it stood asks Claude for nothing."""
    with_it, without = arranged(work), arranged(work, without=entry_id)
    return with_it is None or without is None or with_it.ideas == without.ideas


def stop_press(work: Work, idea_id: str, reason: str) -> desk.Press:
    """What the owner's desk is handed when they stop an idea. It is in force from the press."""
    return desk.Press(
        kind=Kind.STOP,
        about=named(work, idea_id),
        what=Named(id=STOP, words="Stop this idea"),
        note=reason.strip(),
    )


def stopped(work: Work, idea_id: str) -> Shown | None:
    """The owner's stop on an idea, while it holds."""
    return next((one for one in reversed(in_play(work, idea_id)) if one.entry.kind is Kind.STOP), None)


def stopped_under_text(work: Work) -> tuple[StoppedIdea, ...]:
    """The ideas the owner has stopped that the text on its way out still rests on. Stopping an idea does
    not withdraw a text, so the text's own page says it too."""
    record = work.claim_set.ideas
    if record is None or work.current is None:
        return ()
    found = []
    for idea in record.ideas:
        resting = [claim.id for claim in work.claims_of(idea.id) if claim.id in work.in_text]
        if resting and stopped(work, idea.id) is not None:
            ref = work.idea_ref(idea.id)
            found.append(StoppedIdea(ref.number, ref.name, ref.href, ", ".join(resting)))
    return tuple(found)


# ---------- the attempts ----------


def _foot(row: Row, of: int, where: str) -> str:
    said = where or f"ranked {row.place} of {of}"
    said += f" · {_n(row.looks, 'look')}"
    return f"{said} · {Stage.NOT_WORKED_ON.value}" if row.stage.word == Stage.NOT_WORKED_ON.value else said


def _card(work: Work, record: Ideas, row: Row, foot: str) -> Card:
    idea = next(one for one in record.ideas if one.id == row.ref.number)
    return Card(ref=row.ref, tags=said.borrowed(work, idea), statements=row.statements, foot=foot)


def attempts(work: Work, domain: str = ANY) -> BoardPage | None:
    """How far the work on each idea got: a card for every idea kept, under the furthest stage any of its
    statements has reached; the ideas set aside beneath, each with its reason."""
    shown = arranged(work)
    if shown is None:
        return None
    record, here = shown.ideas, site.opening_path(work.name, site.IDEAS.key)
    options = _domain_options(record, domain)
    domain = domain if domain in {one.value for one in options} else ANY
    by_id = {one.id: one for one in record.ideas}

    def through(rows: Sequence[Row]) -> list[Row]:
        return [
            row
            for row in rows
            if not domain or domain in {frame.domain or EARLIER for frame in by_id[row.ref.number].frames}
        ]

    every = _sections(work, shown)
    of = len(every.work)
    kept = [
        *((row, _foot(row, of, "")) for row in through(every.work)),
        *((row, _foot(row, of, "in a text, not ranked")) for row in through(every.done)),
        *((row, _foot(row, of, "kept below the line")) for row in through(every.below)),
    ]
    lanes = []
    for stage in rules.STAGES[1:]:
        words = (stage.value, Stage.NOT_WORKED_ON.value) if stage is Stage.NO_STATEMENT else (stage.value,)
        cards = tuple(_card(work, record, row, foot) for row, foot in kept if row.stage.word in words)
        lanes.append(Lane(name=capital(stage.value), note=LANE_NOTES[stage], cards=cards))
    aside = [row for _, rows in every.aside for row in through(rows)]
    current = work.current
    hub = "Nothing is on the hub yet" if not work.posted else "What was posted stands in the last column"
    waits = (
        f": the text on its way out is “{current.text.title}”, {text_view.in_short(current)}"
        if current
        else ""
    )
    return BoardPage(
        lead=(
            "The attempts: how far the work on each idea got. A card sits in the furthest column any of "
            "its statements has reached; the dots say how far each statement is trusted. The work places "
            "a card, so a card cannot be dragged."
        ),
        views=views(here, ATTEMPTS),
        domains=options,
        legend=tuple(marks.trust(word) for word in marks.TRUST_WORDS[:-1]),
        lanes=tuple(lanes),
        aside=tuple(_card(work, record, row, row.why) for row in aside[:FLAT_MOST]),
        aside_total=len(aside),
        reading=f"{A_COLUMN_IS} {hub}{waits if not work.posted else ''}.",
        here=here,
        ranked=f"{here}#aside",
        trouble=work.trouble,
    )
