"""The trust status of a claim set's claims, worked out from the records as they stand. Nothing is run."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass

from suite.domain.checks import Standing
from suite.domain.claims import Claim
from suite.domain.trust import Trust, status, trust
from suite.ports import ClaimSets


@dataclass(frozen=True)
class Shown:
    """One claim as its records hold it, with what is worked out about it."""

    claim: Claim
    trust: Trust
    checks: tuple[Standing, ...]  # where each check its evidence names stands


@dataclass(frozen=True)
class Status:
    claim_sets: ClaimSets
    # Where each declared check of a claim set stands now (suite.services.checking).
    standings: Callable[[str], Sequence[Standing]]

    def of(self, claim_set_id: str) -> tuple[Trust, ...]:
        claim_set = self.claim_sets.load(claim_set_id)
        if not claim_set.claims:
            return ()
        return status(claim_set, {one.check: one for one in self.standings(claim_set_id)})

    def claim(self, claim_set_id: str, claim_id: str) -> Shown:
        claim_set = self.claim_sets.load(claim_set_id)
        claim = claim_set.claim(claim_id)
        standings = {one.check: one for one in self.standings(claim_set_id)} if claim.checks else {}
        return Shown(
            claim=claim,
            trust=trust(claim, standings, claim_set.reviews, claim_set.ideas),
            checks=tuple(standings[name] for name in claim.checks if name in standings),
        )
