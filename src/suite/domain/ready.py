"""Whether a text may go to the hub: the ten conditions, worked out from the records as they stand.

The process page lists what a text is ready by (docs/process/handing-in.md, "Ready when"). Each of the ten
is worked out here from what is recorded; none is typed in as met. The page of the text and Claude's step
before a post both ask this one function, so the page cannot say one thing and the post do another.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import StrEnum

from suite.domain import hub
from suite.domain.checks import Standing
from suite.domain.claims import Claim, Kind
from suite.domain.claimsets import ClaimSet
from suite.domain.desk import Entry
from suite.domain.numbers import Trace, is_decimal, numerals
from suite.domain.private import hits
from suite.domain.texts import ASKER, HOLD, READER, Asked, Cut, Miscut, Text, Word, cut, exact, mark_of
from suite.domain.trust import Attack, Trust, trust

# The ten, as the process page words them (docs/process/handing-in.md, "Ready when"); a test holds the two
# against each other.
RECORDED = (
    "Every asserting sentence states a claim and carries its word.",
    "Every number traces to a check that passes and is fresh.",
    "No claim it uses has an open objection.",
    "Each claim has had the looks its word calls for, of its present wording.",
    "Every sentence about the literature has its opened source.",
    "The reader's look at this exact text found nothing a reader would wrongly conclude.",
    "The text answers what the hub's question asks, or says which part it does not answer.",
    "The privacy check passes on this exact text.",
    "The hub was read again just before.",
    "The owner has said yes to this exact text.",
)
CONDITIONS = len(RECORDED)
# How long a reading of the hub's question counts as "just before" a post.
JUST_BEFORE = timedelta(hours=1)


class Stands(StrEnum):
    """How one condition stands."""

    MET = "met"
    NOT_MET = "not met"
    WAITS_FOR_HUB = "waits for the hub"
    WAITS_FOR_OWNER = "waits for the owner"


class How(StrEnum):
    """How a text stands, in one word for the rules. A page and the command line each say it their way."""

    SET_ASIDE = "set aside"
    POSTED = "posted"
    NO_YES = "no yes yet"
    YES_ENDED = "the yes was for another wording"
    TAKEN_BACK = "the yes is taken back"
    ON_HOLD = "the yes is on hold"
    STANDS_AGAIN = "the yes stands again, and counts from the owner's next message"
    NOT_READY = "approved, and not ready"
    WAITS_FOR_HUB = "approved, and waits for the hub"
    MAY_GO = "may go"


@dataclass(frozen=True)
class Condition:
    n: int
    stands: Stands
    # Why it is not met; or, for one that is met, what whoever relies on it should know.
    says: tuple[str, ...] = ()

    @property
    def met(self) -> bool:
        return self.stands is Stands.MET


@dataclass(frozen=True)
class Facts:
    """Everything the ten conditions are worked out from, as it stands now."""

    text: Text
    words: str | None  # what the text's file holds; None when it is not there
    claim_set: ClaimSet
    standings: Mapping[str, Standing]  # where each declared check of the opening stands
    trace: Trace | None  # what the declared sources of its numbers come to; None when none are declared
    private: Sequence[str]  # the owner's private strings
    hub: hub.Standing | None  # how the hub stood at the last look
    held: Entry | None  # a stop of the owner's that holds the text back, lifted or not
    now: datetime


@dataclass(frozen=True)
class Ready:
    mark: str  # what stands for the exact text; empty when its file is not there
    conditions: tuple[Condition, ...]
    how: How
    held: Entry | None

    @property
    def met(self) -> int:
        return sum(one.met for one in self.conditions)

    @property
    def may_go(self) -> bool:
        return self.how is How.MAY_GO


def _met(n: int, says: Sequence[str], otherwise: Stands = Stands.NOT_MET) -> Condition:
    return Condition(n=n, stands=otherwise if says else Stands.MET, says=tuple(says))


def _holds(claim: Claim, kind: Kind, standings: Mapping[str, Standing]) -> bool:
    """Whether a check of this kind that the claim rests on passes and is fresh now. A check declared in
    another claim set is run and judged there, so it does not count here."""
    ours = (one.check for one in claim.evidence if one.kind is kind and not one.declared_in)
    return any(name in standings and standings[name].holds for name in ours)


def bears(claim: Claim, word: Word, standings: Mapping[str, Standing]) -> bool:
    """Whether a statement can carry a word: whether it is known in that way, as things stand now."""
    kinds = {one.kind for one in claim.evidence}
    by_hand = bool(claim.proof) or Kind.BY_HAND in kinds
    match word:
        case Word.PROVED:
            return _holds(claim, Kind.LEAN, standings)
        case Word.COMPUTED:
            return _holds(claim, Kind.SCRIPT, standings)
        case Word.ARGUED:
            return by_hand
        case Word.OBSERVED:
            return by_hand or _holds(claim, Kind.SCRIPT, standings)
        case Word.CITED:
            return Kind.LITERATURE in kinds
        case Word.NOT_CHECKED:
            return True


def _used(facts: Facts) -> list[Claim]:
    held = {claim.id: claim for claim in facts.claim_set.claims}
    return [held[name] for name in facts.text.claims() if name in held]


def _states_and_carries(facts: Facts) -> Condition:
    held = {claim.id: claim for claim in facts.claim_set.claims}
    says = []
    for sentence in facts.text.sentences:
        if not sentence.asserts:
            continue
        if not sentence.claims:
            says.append(f"sentence {sentence.n} asserts something and names no statement")
        says += [
            f"sentence {sentence.n} names {name}, which the opening does not hold"
            for name in sentence.claims
            if name not in held
        ]
        named = [held[name] for name in sentence.claims if name in held]
        says += [
            f"sentence {sentence.n} says '{known.word.value}', and no statement it names is known so now"
            for known in sentence.known
            if named and not any(bears(claim, known.word, facts.standings) for claim in named)
        ]
    if not facts.text.sentences:
        says.append("the record names no sentence of the text")
    return _met(1, says)


def _numbers_trace(facts: Facts, words: str) -> Condition:
    if facts.trace is None:
        decimals = sum(is_decimal(one.numeral) for one in numerals(words))
        return _met(
            2, [f"the text holds {decimals} decimals and no sources are declared"] if decimals else []
        )
    return _met(2, facts.trace.problems)


def _nothing_open(trusts: Sequence[Trust]) -> Condition:
    against = (Attack.OPEN, Attack.REFUTED)
    return _met(3, [f"{one.claim}: {one.attack.value}" for one in trusts if one.attack in against])


def _looked_at(facts: Facts, trusts: Sequence[Trust]) -> Condition:
    """A statement that a sentence gives as argued by hand is read step by step by another model, as it is
    worded now. Every other statement is at least held against what its evidence covers."""
    argued = {
        name
        for sentence in facts.text.sentences
        if any(known.word is Word.ARGUED for known in sentence.known)
        for name in sentence.claims
    }
    says = []
    for one in trusts:
        if one.attack in (Attack.UNTESTED, Attack.EARLIER):
            says.append(f"{one.claim}: {one.attack.value}")
        elif one.claim in argued and one.attack is Attack.IN_PART:
            says.append(
                f"{one.claim}: given as argued, and no look was at the whole statement as it is worded"
            )
    return _met(4, says)


def _sources_opened(facts: Facts) -> Condition:
    held = {claim.id: claim for claim in facts.claim_set.claims}
    kept = {reference.id for reference in facts.claim_set.references}
    says = []
    for sentence in facts.text.sentences:
        if not any(known.word is Word.CITED for known in sentence.known):
            continue
        read = [
            one
            for name in sentence.claims
            if name in held
            for one in held[name].evidence
            if one.kind is Kind.LITERATURE
        ]
        if not read:
            says.append(
                f"sentence {sentence.n} is given as cited, and no statement it names rests on a source"
            )
        says += [
            f"sentence {sentence.n}: the source '{one.source}' was not opened, or no passage of it is kept"
            for one in read
            if not one.opened or one.reference not in kept
        ]
    return _met(5, says)


def _read_by(n: int, recipe: str, text: Text, mark: str) -> Condition:
    """A look of one kind at this exact text, with every point it raised tested. When the text was changed
    after the look, the record says what changed, for the text as it stands now; the condition is then met
    and says so."""
    look = text.last_look(recipe)
    if look is None:
        return _met(n, [f"no look '{recipe}' at this text is recorded"])
    still_open = [
        f"point {point.n} is not tested yet" for point in text.points if recipe in point.looks and point.open
    ]
    if still_open:
        return _met(n, still_open)
    if look.saw == mark:
        return _met(n, [])
    if look.since is None or look.since.to != mark:
        return _met(
            n, [f"the text was changed after its last look '{recipe}', and the record does not say how"]
        )
    return Condition(n=n, stands=Stands.MET, says=(f"after that look: {look.since.what}",))


def _private(facts: Facts, words: str) -> Condition:
    if not facts.private:
        return _met(8, ["the list of private strings is not there, so the check cannot be made"])
    found = hits(words, facts.private)
    return _met(8, [f"{len(found)} of the private strings stand in the text"] if found else [])


def _hub_read_again(facts: Facts) -> Condition:
    if facts.hub is None or facts.hub.found is not hub.Found.ON:
        return Condition(n=9, stands=Stands.WAITS_FOR_HUB)
    reread = facts.text.reread
    if reread is None or reread.at < facts.hub.looked:
        return _met(9, ["the hub is back; the question is read again before anything goes"])
    if reread.found is not Asked.AS_IT_WAS:
        return _met(9, [f"the question was found {reread.found.value}"])
    if facts.now - reread.at > JUST_BEFORE:
        return _met(9, ["the question was read again too long ago to count as just before"])
    return _met(9, [])


def _yes(facts: Facts, mark: str) -> tuple[Condition, How | None]:
    """The last condition, and how the text stands where the yes does not: None while the yes stands."""
    waits = Condition(n=CONDITIONS, stands=Stands.WAITS_FOR_OWNER)
    if facts.text.yes is None:
        return waits, How.NO_YES
    if facts.text.yes.of != mark:
        return waits, How.YES_ENDED
    stop = facts.held
    if stop is None:
        return Condition(n=CONDITIONS, stands=Stands.MET), None
    if stop.taken_back is not None:
        return waits, How.STANDS_AGAIN
    return waits, (How.ON_HOLD if stop.what is not None and stop.what.id == HOLD else How.TAKEN_BACK)


def ready(facts: Facts) -> Ready:
    """The ten conditions of a text as they stand, and how the text stands in one word."""
    text = facts.text
    if facts.words is None:
        gone = f"{text.file} is not there, or is not text"
        conditions = tuple(
            Condition(n=n, stands=Stands.NOT_MET, says=(gone,)) for n in range(1, CONDITIONS + 1)
        )
        how = How.SET_ASIDE if text.set_aside else How.NOT_READY
        return Ready(mark="", conditions=conditions, how=how, held=facts.held)
    words = exact(facts.words)
    mark = mark_of(words)
    trusts = [
        trust(claim, facts.standings, facts.claim_set.reviews, facts.claim_set.ideas)
        for claim in _used(facts)
    ]
    last, without_yes = _yes(facts, mark)
    conditions = (
        _states_and_carries(facts),
        _numbers_trace(facts, words),
        _nothing_open(trusts),
        _looked_at(facts, trusts),
        _sources_opened(facts),
        _read_by(6, READER, text, mark),
        _read_by(7, ASKER, text, mark),
        _private(facts, words),
        _hub_read_again(facts),
        last,
    )
    return Ready(mark=mark, conditions=conditions, how=_how(text, conditions, without_yes), held=facts.held)


def _how(text: Text, conditions: Sequence[Condition], without_yes: How | None) -> How:
    if text.posted is not None:
        return How.POSTED
    if text.set_aside:
        return How.SET_ASIDE
    if without_yes is not None:
        return without_yes
    rest = [one.stands for one in conditions if not one.met]
    if not rest:
        return How.MAY_GO
    return How.WAITS_FOR_HUB if set(rest) == {Stands.WAITS_FOR_HUB} else How.NOT_READY


@dataclass(frozen=True)
class TextNow:
    """One text of an opening, with everything that is worked out about it now."""

    claim_set: str
    text: Text
    words: str  # the exact text; empty when its file is not there
    lines: tuple[Cut, ...]  # the text cut into its lines; none when it could not be cut
    miscut: str  # why it could not be cut; empty when it was
    question: str  # the question it answers, as it was put; empty when none is kept
    ready: Ready


def text_now(facts: Facts, question: str | None) -> TextNow:
    """A text as a page or the command line shows it: its exact words, its lines, and how it stands."""
    words = "" if facts.words is None else exact(facts.words)
    lines: tuple[Cut, ...] = ()
    miscut = ""
    try:
        lines = cut(facts.text, words) if words else ()
    except Miscut as wrong:
        miscut = str(wrong)
    return TextNow(
        claim_set=facts.claim_set.id,
        text=facts.text,
        words=words,
        lines=lines,
        miscut=miscut,
        question=(question or "").strip(),
        ready=ready(facts),
    )
