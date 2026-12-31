"""Trust status: how far a claim can be trusted, worked out from the records as four separate answers.

How the claim is supported, whether that support is fresh, how it has been attacked, and whether it is
known. They are not one ladder: a claim can be proved in Lean, stale and never attacked. Nothing here is
typed by hand and nothing is stored; the label typed by hand is kept and shown beside what is worked out."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from enum import StrEnum

from suite.domain.asking import Role
from suite.domain.checks import Outcome, Standing
from suite.domain.claims import RUNNABLE, Claim, Covers, Evidence, Kind
from suite.domain.claimsets import ClaimSet
from suite.domain.ideas import Ideas
from suite.domain.reviews import Objection, Review, State
from suite.domain.shapes import Record

# Our own evidence, strongest first. Evidence from the literature or the hub says the claim is known.
OWN = (Kind.LEAN, Kind.SCRIPT, Kind.BY_HAND)
_KIND = {Kind.LEAN: "Lean", Kind.SCRIPT: "script", Kind.BY_HAND: "by hand"}
_REACH = {
    Covers.WHOLE: "for the whole statement",
    Covers.PART: "for a part",
    Covers.INSTANCES: "on instances",
}
NO_SUPPORT = "idea only"
CITED = "nothing of our own; cited from opened sources"


class InAWord(StrEnum):
    """The support of a claim in one of the status words an ideas file types by hand."""

    CHECKED = "checked"  # a check that can be run again covers the whole statement
    PARTLY = "partly checked"  # such a check covers a part of it, or instances
    BY_HAND = "by hand"
    CITED = "cited"  # nothing of ours stands behind it: it reports what sources say, each of them opened
    IDEA = "idea only"


class Freshness(StrEnum):
    """Whether the checks a claim's evidence names still speak for it. The worst of them is the word."""

    NOTHING = "nothing to run"
    FRESH = "fresh"
    STALE = "stale"
    NEVER_RUN = "never run"
    COULD_NOT_RUN = "could not run"
    FAILS = "a check fails"


_WORST_LAST = (
    Freshness.FRESH,
    Freshness.STALE,
    Freshness.NEVER_RUN,
    Freshness.COULD_NOT_RUN,
    Freshness.FAILS,
)


class Attack(StrEnum):
    UNTESTED = "untested"  # no critic has looked at it
    EARLIER = "looked at in an earlier wording only"  # critics have, and the statement was worded anew since
    IN_PART = "attacked in part, nothing open"  # critics have looked, none at the whole statement
    NOTHING_OPEN = "attacked, nothing open"
    OPEN = "an open objection"
    REFUTED = "refuted"  # an objection was upheld and stands against the claim as written


class Trust(Record):
    """The trust status of one claim."""

    claim: str
    label: str  # the words typed by hand where the claim was written down
    support: str  # each kind of our own evidence and how much of the statement it covers
    in_a_word: InAWord
    freshness: Freshness
    checks: dict[str, str] = {}  # each check the evidence names, and how it stands
    attack: Attack
    objections: tuple[str, ...] = ()  # those that are open or upheld
    earlier_looks: int = (
        0  # critics' looks at an earlier wording of the statement; they count for nothing now
    )
    known: str
    differs: tuple[str, ...] = ()  # where what is typed by hand and what is worked out do not agree


def _cited(evidence: Sequence[Evidence]) -> bool:
    """Whether a claim only reports what sources say, and may: nothing of our own stands behind it, it
    names at least one source from the literature, and every one it names was opened. One source known
    from a summary only, and the claim is an idea again: nothing is cited that was not read."""
    read = [one.opened for one in evidence if one.kind is Kind.LITERATURE]
    return bool(read) and all(read) and not any(one.kind in OWN for one in evidence)


def _support(evidence: Sequence[Evidence]) -> str:
    own = {(one.covers, one.kind) for one in evidence if one.kind in OWN}
    widest_first = sorted(own, key=lambda pair: (list(Covers).index(pair[0]), OWN.index(pair[1])))
    ours = "; ".join(f"{_KIND[kind]} {_REACH[covers]}" for covers, kind in widest_first)
    return ours or (CITED if _cited(evidence) else NO_SUPPORT)


def _in_a_word(evidence: Sequence[Evidence]) -> InAWord:
    if any(one.kind in RUNNABLE and one.covers is Covers.WHOLE for one in evidence):
        return InAWord.CHECKED
    if any(one.kind in RUNNABLE for one in evidence):
        return InAWord.PARTLY
    if any(one.kind is Kind.BY_HAND for one in evidence):
        return InAWord.BY_HAND
    return InAWord.CITED if _cited(evidence) else InAWord.IDEA


def fresh(standing: Standing | None) -> Freshness:
    """Whether one check still speaks: a result that is out of date is stale, whatever it was."""
    if standing is None or standing.last is None:
        return Freshness.NEVER_RUN
    if standing.changed:
        return Freshness.STALE
    return {
        Outcome.PASSED: Freshness.FRESH,
        Outcome.FAILED: Freshness.FAILS,
        Outcome.COULD_NOT_RUN: Freshness.COULD_NOT_RUN,
    }[standing.last.verdict.outcome]


def _known(claim: Claim) -> str:
    def how(one: Evidence) -> tuple[int, str]:
        if one.kind is Kind.HUB:
            return 1, "stated on the hub"
        return (0, "known, with the source opened") if one.opened else (2, "known from a summary only")

    outside = [one for one in claim.evidence if one.kind in (Kind.LITERATURE, Kind.HUB)]
    whole = sorted(how(one) for one in outside if one.covers is Covers.WHOLE)
    part = sorted(how(one) for one in outside if one.covers is not Covers.WHOLE)
    if whole:
        return whole[0][1]
    if part:
        return f"{part[0][1]} (a part only)"
    return "not found in the sources opened" if claim.looked_in else "not looked"


def _said(objection: Objection, review: Review, wording: str) -> str:
    where = f"step {objection.step}: " if objection.step else ""
    earlier = "" if review.wording == wording else ", of an earlier wording"
    return f"{objection.state.value}: {where}{objection.text} ({review.by.value}, {review.run}{earlier})"


def _attack(reviews: Sequence[Review], wording: str) -> tuple[Attack, tuple[str, ...], int]:
    """How the claim these reviews are of has been attacked, as it is worded now (`wording`), and how many
    of the critics' looks were at an earlier wording.

    An objection counts whoever raised it and whatever wording it was raised against, until it is answered
    by hand. Having been attacked with nothing found counts only from a critic, so a colleague's agreement
    changes nothing; only from a look at the statement as it is worded now, so a look goes out of date when
    the statement changes; and for the whole claim only once such a look was at the whole statement."""
    raised = [
        (one, review) for review in reviews for one in review.objections if one.state is not State.ANSWERED
    ]
    upheld_first = sorted(raised, key=lambda pair: pair[0].state is not State.UPHELD)
    said = tuple(_said(one, review, wording) for one, review in upheld_first)
    by_critics = [review for review in reviews if review.by is Role.CRITIC]
    looked_at = [review.part for review in by_critics if review.wording == wording]
    earlier = len(by_critics) - len(looked_at)
    if any(one.state is State.UPHELD for one, _ in raised):
        return Attack.REFUTED, said, earlier
    if raised:
        return Attack.OPEN, said, earlier
    if not looked_at:
        return (Attack.EARLIER if earlier else Attack.UNTESTED), said, earlier
    return (Attack.IN_PART if all(looked_at) else Attack.NOTHING_OPEN), said, earlier


def _differs(claim: Claim, word: InAWord, ideas: Ideas | None) -> tuple[str, ...]:
    typed = {} if ideas is None else {idea.id: idea.status for idea in ideas.ideas}
    return tuple(
        f"idea {name} is typed '{typed[name]}'; the evidence recorded for {claim.id} comes to '{word.value}'"
        for name in claim.ideas
        if typed.get(name) in set(InAWord) and typed[name] != word
    )


def trust(
    claim: Claim, standings: Mapping[str, Standing], reviews: Sequence[Review], ideas: Ideas | None = None
) -> Trust:
    """The trust status of a claim, given where each declared check stands now, the reviews of its claim
    set, and the ideas file whose typed status words it is compared with."""
    each = {name: fresh(standings.get(name)) for name in claim.checks}
    of_this_claim = [review for review in reviews if review.claim == claim.id]
    attack, objections, earlier_looks = _attack(of_this_claim, claim.wording)
    word = _in_a_word(claim.evidence)
    return Trust(
        claim=claim.id,
        label=claim.label,
        support=_support(claim.evidence),
        in_a_word=word,
        freshness=max(each.values(), key=_WORST_LAST.index, default=Freshness.NOTHING),
        checks={name: standings[name].word if name in standings else "never run" for name in claim.checks},
        attack=attack,
        objections=objections,
        earlier_looks=earlier_looks,
        known=_known(claim),
        differs=_differs(claim, word, ideas),
    )


def status(claim_set: ClaimSet, standings: Mapping[str, Standing]) -> tuple[Trust, ...]:
    """The trust status of every claim of a claim set."""
    return tuple(trust(claim, standings, claim_set.reviews, claim_set.ideas) for claim in claim_set.claims)
