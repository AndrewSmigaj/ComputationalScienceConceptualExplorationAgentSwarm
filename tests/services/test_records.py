"""Guards: validating the records. Every claim set is read; one that cannot be read does not hide the rest."""

from __future__ import annotations

from suite.domain.claimsets import ClaimSet
from suite.domain.shapes import Broken
from suite.services.records import Validation, validate
from tests.support import A_PROOF, A_SCRIPT, a_claim_set


class MadeUpClaimSets:
    def __init__(self, *claim_sets: ClaimSet, broken: dict[str, str] | None = None) -> None:
        self.held = {claim_set.id: claim_set for claim_set in claim_sets}
        self.broken = broken or {}

    def ids(self) -> list[str]:
        return sorted([*self.held, *self.broken])

    def load(self, claim_set_id: str) -> ClaimSet:
        if claim_set_id in self.held:
            return self.held[claim_set_id]
        raise Broken(self.broken.get(claim_set_id, f"there is no claim set '{claim_set_id}'"))


def test_every_claim_set_is_read_and_counted() -> None:
    good = a_claim_set()
    loose = a_claim_set(id="tasks/loose", checks=(A_SCRIPT, A_PROOF))
    assert validate(MadeUpClaimSets(good, loose)) == [
        Validation("tasks/loose", 1, 2, 0, (
            "check gears: 'lean/Gears.lean' is not in the folder",
            "check gears: no claim's evidence names it",
        )),
        Validation("tasks/made-up", 1, 1, 0, ()),
    ]  # fmt: skip


def test_a_claim_set_that_cannot_be_read_is_reported_and_the_others_are_still_read() -> None:
    store = MadeUpClaimSets(
        a_claim_set(), broken={"tasks/broken": "tasks/broken/claims.json: version: wrong"}
    )
    assert validate(store) == [
        Validation("tasks/broken", 0, 0, 0, ("tasks/broken/claims.json: version: wrong",)),
        Validation("tasks/made-up", 1, 1, 0, ()),
    ]


def test_only_the_named_claim_sets_are_read_and_an_unknown_name_is_a_problem() -> None:
    store = MadeUpClaimSets(a_claim_set(), a_claim_set(id="tasks/other"))
    assert validate(store, ["tasks/other", "tasks/nowhere"]) == [
        Validation("tasks/other", 1, 1, 0, ()),
        Validation("tasks/nowhere", 0, 0, 0, ("there is no claim set 'tasks/nowhere'",)),
    ]
