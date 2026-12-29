"""Running the declared checks of a claim set, keeping every result, and saying where each check stands."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import datetime

from suite.domain.checks import (
    Check,
    Result,
    Standing,
    could_not_run,
    declaration,
    inputs,
    last_of,
    matters,
    standing,
)
from suite.domain.claimsets import ClaimSet
from suite.domain.private import redacted
from suite.ports import CheckedClaimSets, CheckRunner


class NoSuchCheck(Exception):
    """A check was named that its claim set does not declare. The message says which are declared."""


def declared(claim_set: ClaimSet, check_id: str) -> Check:
    for check in claim_set.checks:
        if check.id == check_id:
            return check
    known = ", ".join(check.id for check in claim_set.checks) or "none"
    raise NoSuchCheck(f"{claim_set.id} declares no check '{check_id}' (it declares: {known})")


@dataclass(frozen=True)
class Checking:
    claim_sets: CheckedClaimSets
    runner: CheckRunner
    private: tuple[str, ...]
    now: Callable[[], datetime]

    def run(self, claim_set_id: str, check_id: str) -> Result:
        """Run one check now and add what came of it to the claim set's results, whatever it was."""
        claim_set = self.claim_sets.load(claim_set_id)
        check = declared(claim_set, check_id)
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
        claim_set = self.claim_sets.load(claim_set_id)
        names: set[str] = set()
        for check in claim_set.checks:
            names |= matters(check, last_of(claim_set.results, check.id), claim_set.files)
        now = self.claim_sets.fingerprints(claim_set_id, names)
        return [standing(check, claim_set.results, claim_set.files, now) for check in claim_set.checks]

    def chosen(self, claim_set_id: str, names: Sequence[str] = (), *, stale_only: bool = False) -> list[str]:
        """The checks to run: those named, or all that are declared; with `stale_only`, only those among
        them that have no result or whose result no longer speaks for them."""
        claim_set = self.claim_sets.load(claim_set_id)
        for name in names:
            declared(claim_set, name)
        wanted = list(names) or [check.id for check in claim_set.checks]
        if not stale_only:
            return wanted
        fresh = {one.check for one in self.standing(claim_set_id) if one.fresh}
        return [name for name in wanted if name not in fresh]
