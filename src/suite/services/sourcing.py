"""Holding the passages kept from opened sources against the kept copies. Nothing is fetched and nothing is
kept: the records and the copies are read as they stand, each time."""

from __future__ import annotations

from dataclasses import dataclass

from suite.domain.references import Holding, holdings
from suite.ports import ClaimSets, KeptCopies


@dataclass(frozen=True)
class Sourcing:
    claim_sets: ClaimSets
    kept: KeptCopies

    def holdings(self, claim_set_id: str) -> list[Holding]:
        """Every passage of every reference the claim set holds, held against the kept copy of its source."""
        found: list[Holding] = []
        for reference in self.claim_sets.load(claim_set_id).references:
            copy = None if reference.kept is None else self.kept.read(reference.kept.file)
            found += holdings(reference, copy)
        return found
