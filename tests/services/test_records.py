"""Guards: validating the records. Every claim set is read; a look in no review is a problem of its set."""

from __future__ import annotations

from suite.domain.claims import Covers, Evidence, Kind
from suite.domain.claimsets import ClaimSet
from suite.domain.keys import Entry, Mistake
from suite.domain.shapes import Broken
from suite.services.records import Validation, validate
from tests.support import A_PROOF, A_SCRIPT, a_claim, a_claim_set, a_key, a_key_set, a_planted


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


def test_a_look_that_is_in_no_review_is_a_problem_of_its_claim_set() -> None:
    store = MadeUpClaimSets(a_claim_set(), a_claim_set(id="tasks/other"))
    missing = "the look 'attack' on C1 of tasks/made-up by 'small' (run r1) is in no review"
    assert validate(store, unrecorded={"tasks/made-up": (missing,)}) == [
        Validation("tasks/made-up", 1, 1, 0, (missing,)),
        Validation("tasks/other", 1, 1, 0, ()),
    ]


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


def test_an_answer_key_is_held_against_the_items_it_is_the_key_to() -> None:
    fits = a_key(Entry(item="C1", drawn_from="a made-up claim", rests_on="Proved in Lean."))
    sound_only = a_key_set(key=fits, checks=(), files=frozenset({"key.json"}))
    assert validate(MadeUpClaimSets(a_claim_set(), sound_only)) == [
        Validation("lab/keys", 0, 0, 0, ()),
        Validation("tasks/made-up", 1, 1, 0, ()),
    ]
    # The made-up claim has no steps, so a key that points at its step 2 does not fit it.
    assert validate(MadeUpClaimSets(a_claim_set(), a_key_set()), ["lab/keys"]) == [
        Validation("lab/keys", 0, 1, 0, ("the key points at step 2 of C1, whose proof has 0 steps",)),
    ]


def test_a_key_to_items_that_are_not_there_or_cannot_be_read_is_a_problem_of_the_key() -> None:
    nowhere = a_key_set(key=a_key(Entry(item="C1", drawn_from="x", planted=a_planted()), to="lab/gone"))
    assert validate(MadeUpClaimSets(nowhere)) == [
        Validation("lab/keys", 0, 1, 0, (
            "the key is to 'lab/gone', which cannot be read: there is no claim set 'lab/gone'",
        )),
    ]  # fmt: skip


def test_a_check_named_in_another_claim_set_must_be_declared_there() -> None:
    def drawn(check: str, other: str) -> ClaimSet:
        rests = Evidence(kind=Kind.SCRIPT, covers=Covers.WHOLE, check=check, declared_in=other)
        return a_claim_set(id="lab/items", claims=(a_claim(evidence=(rests,)),), checks=())

    def found(items: ClaimSet) -> tuple[str, ...]:
        return validate(MadeUpClaimSets(a_claim_set(), items), ["lab/items"])[0].problems

    assert found(drawn("count", "tasks/made-up")) == ()
    assert found(drawn("tally", "tasks/made-up")) == (
        "claim C1: it names the check 'tally' of tasks/made-up, which does not declare it",
    )
    assert found(drawn("count", "tasks/gone")) == (
        "claim C1: its check 'count' is of 'tasks/gone', which cannot be read: "
        "there is no claim set 'tasks/gone'",
    )


def test_a_check_a_key_names_in_another_claim_set_must_be_declared_there() -> None:
    def keyed(check: str, other: str) -> ClaimSet:
        told = a_planted(kind=Mistake.SAYS_MORE, steps=(), check=check, declared_in=other)
        key = a_key(Entry(item="C1", drawn_from="a made-up claim", planted=told))
        return a_key_set(key=key, checks=(), files=frozenset({"key.json"}))

    def found(keys: ClaimSet) -> tuple[str, ...]:
        return validate(MadeUpClaimSets(a_claim_set(), keys), ["lab/keys"])[0].problems

    assert found(keyed("count", "tasks/made-up")) == ()
    assert found(keyed("tally", "tasks/made-up")) == (
        "the key, on C1: it names the check 'tally' of tasks/made-up, which does not declare it",
    )
    assert found(keyed("count", "tasks/gone")) == (
        "the key, on C1: its check 'count' is of 'tasks/gone', which cannot be read: "
        "there is no claim set 'tasks/gone'",
    )
