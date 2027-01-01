"""Running the declared checks of a claim set, keeping every result, and saying where each check stands."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import datetime

from suite.domain.checks import (
    Result,
    Standing,
    could_not_run,
    declaration,
    inputs,
    last_of,
    matters,
    standing,
)
from suite.domain.private import redacted
from suite.ports import CheckedClaimSets, CheckRunner, FingerprintedClaimSets


@dataclass(frozen=True)
class Standings:
    """Where each declared check of a claim set stands. It is handed nothing that can run a check: the
    files are only looked at. A page is given this and never `Checking`."""

    claim_sets: FingerprintedClaimSets

    def of(self, claim_set_id: str) -> list[Standing]:
        claim_set = self.claim_sets.load(claim_set_id)
        names: set[str] = set()
        for check in claim_set.checks:
            names |= matters(check, last_of(claim_set.results, check.id), claim_set.files)
        now = self.claim_sets.fingerprints(claim_set_id, names)
        return [standing(check, claim_set.results, claim_set.files, now) for check in claim_set.checks]


@dataclass(frozen=True)
class Checking:
    claim_sets: CheckedClaimSets
    runner: CheckRunner
    private: tuple[str, ...]
    now: Callable[[], datetime]

    def run(self, claim_set_id: str, check_id: str) -> Result:
        """Run one check now and add what came of it to the claim set's results, whatever it was."""
        claim_set = self.claim_sets.load(claim_set_id)
        check = claim_set.check(check_id)
        readable = inputs(check, claim_set.files)
        absent = sorted(set(readable) - claim_set.files)
        at = self.now().replace(microsecond=0)
        read = self.claim_sets.fingerprints(claim_set_id, readable)
        if absent:
            verdict = could_not_run(*(f"{name} is not in the claim set" for name in absent))
        else:
            verdict = self.runner.run(claim_set_id, check, readable)
        result = Result(
            check=check.id,
            at=at,
            declared=declaration(check),
            read=read,
            # What a program printed can name the owner's folders; nothing of that is written down.
            verdict=redacted(verdict, self.private),
        )
        self.claim_sets.add_result(claim_set_id, result)
        return result

    def standing(self, claim_set_id: str) -> list[Standing]:
        """Where each declared check stands now: nothing is run, the files are only looked at."""
        return Standings(self.claim_sets).of(claim_set_id)

    def chosen(
        self, claim_set_id: str, names: Sequence[str] = (), *, claim: str = "", stale_only: bool = False
    ) -> list[str]:
        """The checks to run: those named and those the evidence of `claim` names, or all that are declared
        when neither is given; with `stale_only`, only those among them that have no result or whose result
        no longer speaks for them."""
        claim_set = self.claim_sets.load(claim_set_id)
        wanted = [claim_set.check(name).id for name in names]
        if claim:
            wanted += [name for name in claim_set.claim(claim).checks if name not in wanted]
        elif not names:
            wanted = [check.id for check in claim_set.checks]
        if not stale_only:
            return wanted
        fresh = {one.check for one in self.standing(claim_set_id) if one.fresh}
        return [name for name in wanted if name not in fresh]
