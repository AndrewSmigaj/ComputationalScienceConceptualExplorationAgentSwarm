"""Tracing the numbers of a claim set's texts to their declared sources. Nothing is run and nothing is kept:
the files are read as they stand, each time."""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping, Sequence
from contextlib import suppress
from dataclasses import dataclass

from suite.domain.checks import Standing
from suite.domain.claimsets import ClaimSet
from suite.domain.numbers import FromOutput, Sources, Trace, trace
from suite.ports import ReadableClaimSets


@dataclass(frozen=True)
class Tracing:
    claim_sets: ReadableClaimSets
    # Where each declared check of a claim set stands now (suite.services.checking).
    standings: Callable[[str], Sequence[Standing]]

    def traces(self, claim_set_id: str) -> list[Trace]:
        """One trace for each file of declared sources the claim set holds."""
        claim_set = self.claim_sets.load(claim_set_id)
        if not claim_set.sources:
            return []
        standings = {one.check: one for one in self.standings(claim_set_id)}
        return [
            self._trace(claim_set, name, sources, standings)
            for name, sources in sorted(claim_set.sources.items())
        ]

    def _trace(
        self, claim_set: ClaimSet, name: str, sources: Sources, standings: Mapping[str, Standing]
    ) -> Trace:
        documents: dict[str, object] = {}
        for file in sorted({one.file for one in sources.numbers if isinstance(one, FromOutput)}):
            held = self.claim_sets.text(claim_set.id, file)
            # A file that is not there or is not JSON is left out; the trace says so for each number in it.
            with suppress(ValueError):
                if held is not None:
                    documents[file] = json.loads(held)
        text = self.claim_sets.text(claim_set.id, sources.text)
        return trace(name, sources, text, documents, claim_set.checks, standings)
