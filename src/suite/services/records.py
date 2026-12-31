"""Reading the records and saying whether they hold together."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from suite.domain.claimsets import ClaimSet, NotThere, problems
from suite.domain.keys import Key, mismatches
from suite.domain.shapes import Broken
from suite.ports import ClaimSets


@dataclass(frozen=True)
class Validation:
    """What validating one claim set found."""

    id: str
    claims: int
    checks: int
    ideas: int
    problems: tuple[str, ...]


def validate(
    claim_sets: ClaimSets, ids: Sequence[str] = (), unrecorded: Mapping[str, Sequence[str]] | None = None
) -> list[Validation]:
    """Read each claim set (all of them when none is named) and list what is wrong with it. A file that
    cannot be read is that claim set's one problem; the others are still read. `unrecorded` names, by claim
    set, the looks that were asked at its claims and are in none of its reviews (suite.services.looks);
    they are problems of that claim set like any other."""
    not_recorded = unrecorded or {}
    outcomes = []
    for claim_set_id in ids or claim_sets.ids():
        try:
            claim_set = claim_sets.load(claim_set_id)
        except Broken as broken:
            outcomes.append(Validation(claim_set_id, 0, 0, 0, (str(broken),)))
            continue
        ideas = 0 if claim_set.ideas is None else len(claim_set.ideas.ideas)
        counts = (len(claim_set.claims), len(claim_set.checks), ideas)
        of_key = () if claim_set.key is None else _against_its_items(claim_set.key, claim_sets)
        elsewhere = _checks_declared_elsewhere(claim_set, claim_sets)
        of_looks = tuple(not_recorded.get(claim_set_id, ()))
        found = (*problems(claim_set), *elsewhere, *of_key, *of_looks)
        outcomes.append(Validation(claim_set_id, *counts, found))
    return outcomes


def _checks_declared_elsewhere(claim_set: ClaimSet, claim_sets: ClaimSets) -> tuple[str, ...]:
    """Where a claim's evidence, or an answer key, names a check of another claim set that is not declared
    there."""
    named = {
        (f"claim {claim.id}", one.declared_in, one.check)
        for claim in claim_set.claims
        for one in claim.evidence
        if one.declared_in
    }
    if claim_set.key is not None:
        named |= {(f"the key, on {item}", other, check) for item, other, check in claim_set.key.elsewhere}
    found = []
    for who, other, check in sorted(named):
        try:
            claim_sets.load(other).check(check)
        except Broken as broken:
            found.append(f"{who}: its check '{check}' is of '{other}', which cannot be read: {broken}")
        except NotThere:
            found.append(f"{who}: it names the check '{check}' of {other}, which does not declare it")
    return tuple(found)


def _against_its_items(key: Key, claim_sets: ClaimSets) -> tuple[str, ...]:
    """Where an answer key does not fit the items it is the key to, which lie in another claim set."""
    try:
        items = claim_sets.load(key.to)
    except Broken as broken:
        return (f"the key is to '{key.to}', which cannot be read: {broken}",)
    return mismatches(key, items.claims)
