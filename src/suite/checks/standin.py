"""A check runner for tests: it runs nothing and gives the verdicts it was handed."""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from suite.domain.checks import Check, Verdict


class StandIn:
    def __init__(self, verdicts: Mapping[str, Verdict]) -> None:
        self.verdicts = dict(verdicts)  # by the check's name
        self.ran: list[tuple[str, str, tuple[str, ...]]] = []  # claim set, check, the files it could read

    def run(self, claim_set_id: str, check: Check, inputs: Sequence[str]) -> Verdict:
        self.ran.append((claim_set_id, check.id, tuple(inputs)))
        return self.verdicts[check.id]
