"""An opening as its pages read it, and the few things every one of those pages says the same way: a
statement or an idea by its number and short name, a mark with its words, how far the statements are
trusted as a bar, how far the work on an idea has got.

Everything here is read from the records as they stand. Nothing is run, asked or written."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime

from suite.domain import ideas as idea_rules
from suite.domain import readings
from suite.domain.asking import Role
from suite.domain.checks import Check, Outcome, Standing
from suite.domain.claims import Claim, Covers, Evidence, Kind
from suite.domain.claimsets import ClaimSet
from suite.domain.desk import Shown
from suite.domain.explorations import Placed, Technique, steps_of
from suite.domain.ideas import Idea, Reached, Stage
from suite.domain.readings import Plain
from suite.domain.ready import TextNow
from suite.domain.runs import Run, who
from suite.domain.texts import in_hand
from suite.domain.trust import Attack, Freshness, InAWord, Trust
from suite.views import marks, site
from suite.views.wording import when

EARLIER_WORDING = "written for an earlier wording"
NO_LINE = "No plain-words line is written for it yet."
# How a mark is drawn: a tick, a dashed chip (it waits), a red chip (something is wrong), plain or dim words.
OK, WAITS, BAD, PLAIN, DIM = "ok", "waits", "bad", "plain", "dim"


@dataclass(frozen=True)
class Mark:
    """A state in a few words, and how it is drawn."""

    kind: str
    words: str


@dataclass(frozen=True)
class Ref:
    """A statement or an idea by its number and its short name, leading to its page. Ringed, the text on
    its way out rests on it."""

    number: str
    name: str
    href: str
    ringed: bool = False


@dataclass(frozen=True)
class Segment:
    word: str
    colour: str
    count: int
    start: int  # where it begins along the bar, counted in statements


@dataclass(frozen=True)
class Bar:
    """How far the statements are trusted, strongest first: one segment for each word that occurs."""

    segments: tuple[Segment, ...]
    total: int

    @property
    def says(self) -> str:
        return ", ".join(f"{one.count} {one.word}" for one in self.segments)


@dataclass(frozen=True)
class Work:
    """One opening with what is worked out about it now."""

    name: str  # its name in an address
    claim_set: ClaimSet
    trusts: Mapping[str, Trust]  # how far each statement is trusted, by its number
    standings: Mapping[str, Standing]  # where each declared check stands
    texts: Sequence[TextNow]
    runs: Mapping[str, Run]  # the questions put to other models, by their ids
    titles: Mapping[str, str]  # each model's title, by its full name
    sheet: Sequence[Shown] | None  # the owner's desk as it stands; None when the pages have none
    trouble: tuple[str, ...] = ()  # what could not be read, said on the page
    techniques: Sequence[Technique] = ()  # the exploration techniques of the owner's manual

    @property
    def brief(self) -> str:
        opening = self.claim_set.opening
        return opening.brief if opening else self.name

    @property
    def current(self) -> TextNow | None:
        """The text on its way out, as it stands."""
        text = in_hand(tuple(one.text for one in self.texts))
        return next((one for one in self.texts if text is not None and one.text.name == text.name), None)

    @property
    def in_text(self) -> tuple[str, ...]:
        """The statements the text on its way out rests on, in the order of the text."""
        return () if self.current is None else self.current.text.claims()

    @property
    def search(self) -> tuple[Placed, ...]:
        """Every step of the search on the opening, in the order they were taken."""
        return steps_of(self.claim_set.explorations)

    def line(self, claim: Claim) -> Plain | None:
        return readings.of_statement(self.claim_set.readings, claim)

    def name_of(self, claim: Claim) -> str:
        """A statement's short name: Claude's, or the record's title where none is written."""
        return readings.name_of(self.claim_set.readings, claim)

    def ref(self, claim_id: str) -> Ref:
        claim = next((one for one in self.claim_set.claims if one.id == claim_id), None)
        return Ref(
            number=claim_id,
            name=self.name_of(claim) if claim else "",
            href=site.statement_path(self.name, claim_id) if claim else "",
            ringed=claim_id in self.in_text,
        )

    def check_name(self, check: Check) -> Plain:
        """A check's name: Claude's, or the suite's own name for it where none is written."""
        return readings.of_check(self.claim_set.readings, check) or Plain(name=check.id)

    @property
    def posted(self) -> frozenset[str]:
        """The statements a text that was posted rests on."""
        return frozenset(
            name for one in self.texts if one.text.posted is not None for name in one.text.claims()
        )

    def claims_of(self, idea_id: str) -> tuple[Claim, ...]:
        """The statements an idea was worked into."""
        return tuple(one for one in self.claim_set.claims if idea_id in one.ideas)

    def stage(self, idea: Idea) -> Stage:
        """How far the work on an idea has got: the furthest any of its statements has reached."""
        claims = self.claims_of(idea.id)
        trusts = [self.trusts[one.id] for one in claims]
        reached = Reached(
            statements=len(claims),
            passes=any(one.in_a_word in (InAWord.CHECKED, InAWord.PARTLY) for one in trusts),
            looked=any(one.attack is not Attack.UNTESTED for one in trusts),
            in_text=any(one.id in self.in_text for one in claims),
            posted=any(one.id in self.posted for one in claims),
        )
        return idea_rules.stage(idea, reached)

    def idea_line(self, idea: Idea) -> Plain | None:
        return readings.of_idea(self.claim_set.readings, idea)

    def idea_ref(self, idea_id: str) -> Ref:
        """An idea by its number and its short name: Claude's, or the record's title where none is
        written. It leads to the idea's page when the record of ideas holds it."""
        held = self.claim_set.ideas
        idea = next((one for one in held.ideas if one.id == idea_id), None) if held else None
        return Ref(
            number=idea_id,
            name=readings.idea_name(self.claim_set.readings, idea) if idea else "",
            href=site.idea_path(self.name, idea_id) if idea else "",
        )

    def who(self, run_id: str, role: Role) -> str:
        return who(self.runs.get(run_id), self.titles, role)

    def asked(self, run_id: str) -> datetime | None:
        run = self.runs.get(run_id)
        return run.at if run else None

    def asked_words(self, run_id: str) -> str:
        at = self.asked(run_id)
        return when(at) if at else ""


def bar(trusts: Sequence[Trust]) -> Bar:
    segments, start = [], 0
    for word in marks.TRUST_WORDS:
        count = sum(1 for one in trusts if one.in_a_word is word)
        if count:
            mark = marks.trust(word)
            segments.append(Segment(word=mark.word, colour=mark.colour, count=count, start=start))
            start += count
    return Bar(segments=tuple(segments), total=start)


def _reach(covers: set[Covers]) -> str:
    if Covers.WHOLE in covers:
        return "the whole statement"
    named = ((Covers.PART, "a part"), (Covers.INSTANCES, "instances"))
    return " and ".join(word for one, word in named if one in covers)


def holds(evidence: Sequence[Evidence], word: InAWord) -> tuple[tuple[str, str], ...]:
    """What holds a statement, in a line: what a machine covers of it, and what is argued by hand."""
    by_machine = []
    for kind, name in ((Kind.LEAN, "Lean"), (Kind.SCRIPT, "a script")):
        covers = {one.covers for one in evidence if one.kind is kind}
        if covers:
            by_machine.append(f"{name} for {_reach(covers)}")
    by_hand = {one.covers for one in evidence if one.kind is Kind.BY_HAND}
    said = []
    if by_machine:
        said.append(("By machine:", "; ".join(by_machine) + "."))
    if by_hand:
        said.append(("By hand:", _reach(by_hand) + "."))
    if word is InAWord.CITED:
        opened = sum(1 for one in evidence if one.kind is Kind.LITERATURE and one.opened)
        said.append(("Cited:", f"what {_sources(opened)}; nothing of our own stands behind it."))
    if not said:
        said.append(("Nothing holds it yet:", "it is an idea."))
    return tuple(said)


def _sources(number: int) -> str:
    return "1 opened source says" if number == 1 else f"{number} opened sources say"


# The three kinds of trouble the key explains, as every page draws them.
A_POINT_IS_OPEN = Mark(BAD, "a point is open")
OUT_OF_DATE = Mark(WAITS, "out of date")
FAILS = Mark(BAD, "fails")
_LOOKED = {
    Attack.UNTESTED: Mark(PLAIN, "not looked at"),
    Attack.EARLIER: Mark(WAITS, "looked at in an earlier wording only"),
    Attack.IN_PART: Mark(PLAIN, "a part of it was looked at; no point open"),
    Attack.NOTHING_OPEN: Mark(PLAIN, "looked at; no point open"),
    Attack.OPEN: A_POINT_IS_OPEN,
    Attack.REFUTED: Mark(BAD, "a point stands against it"),
}


def looked_words(attack: Attack) -> str:
    """How a statement stands against the looks at it, in the words every page uses."""
    return _LOOKED[attack].words


_FRESH = {
    Freshness.NOTHING: Mark(DIM, "no check to run"),
    Freshness.FRESH: Mark(OK, "checks up to date"),
    Freshness.STALE: Mark(WAITS, "a check is out of date"),
    Freshness.NEVER_RUN: Mark(WAITS, "a check was never run"),
    Freshness.COULD_NOT_RUN: Mark(BAD, "a check could not run"),
    Freshness.FAILS: Mark(BAD, "a check fails"),
}


def looked(trust: Trust) -> Mark:
    """Whether another model has looked at a statement, and whether a point it raised is open."""
    return _LOOKED[trust.attack]


def fresh(trust: Trust) -> Mark:
    """Whether the checks a statement rests on still speak for it."""
    return _FRESH[trust.freshness]


def known(trust: Trust) -> str:
    """Whether a statement is known already, in the page's words."""
    words = trust.known
    if words == "not looked":
        return "not looked up yet"
    part = " (a part only)"
    return f"a part of it: {words.removesuffix(part)}" if words.endswith(part) else words


def check_mark(standing: Standing | None) -> Mark:
    """How one check stands: its last result, unless a file it read has changed since."""
    if standing is None or standing.last is None:
        return Mark(WAITS, "never run")
    if standing.changed:
        return OUT_OF_DATE
    return {
        Outcome.PASSED: Mark(OK, "pass"),
        Outcome.FAILED: FAILS,
        Outcome.COULD_NOT_RUN: Mark(BAD, "could not run"),
    }[standing.last.verdict.outcome]


def last_run(standing: Standing | None) -> str:
    return when(standing.last.at) if standing is not None and standing.last is not None else ""
