"""Guards: a claim set holds together. A name used twice or a pointer to nothing is found and named."""

from __future__ import annotations

from typing import Any

import pytest

from suite.domain.claims import Covers, Evidence, Kind, Place
from suite.domain.claimsets import ClaimSet, problems
from suite.domain.ideas import Idea, Ideas
from tests.support import A_PROOF, A_SCRIPT, a_claim, a_claim_set


def an_idea(**changes: Any) -> Idea:
    fields: dict[str, Any] = {
        "id": "R-1",
        "title": "Count gears",
        "operators": ("an operator",),
        "frames": ("a frame",),
        "statement": "Count them.",
        "result": "Counted.",
        "status": "checked",
        "trust": ("checked by script",),
        "known": "not looked up",
        "evidence": ("count.py",),
        "next_check": "none",
        "next_cost": "none",
        "rank": 1,
        "rank_reason": "It is the only one.",
    }
    return Idea(**(fields | changes))


def some_ideas(*ideas: Idea) -> Ideas:
    return Ideas(
        opening="made-up",
        hub="none",
        title="Widgets",
        run=1,
        date="2026-01-02",
        shape="a draft",
        frames=("a frame",),
        status_words=("checked", "by hand"),
        ranking="rank 1 first",
        ideas=ideas,
    )


def test_a_claim_set_that_holds_together_has_no_problems() -> None:
    assert problems(a_claim_set()) == ()
    with_ideas = a_claim_set(claims=(a_claim(ideas=("R-1",)),), ideas=some_ideas(an_idea()))
    assert problems(with_ideas) == ()


def test_a_folder_with_no_records_is_a_claim_set_with_no_problems() -> None:
    assert problems(ClaimSet(id="tasks/only-a-finding", files=frozenset({"finding.txt"}))) == ()


by_proof = Evidence(kind=Kind.LEAN, covers=Covers.WHOLE, check="gears")


@pytest.mark.parametrize(
    ("changes", "said"),
    [
        ({"claims": (a_claim(), a_claim())}, "the claim 'C1' is there more than once"),
        ({"checks": (A_SCRIPT, A_SCRIPT)}, "the check 'count' is there more than once"),
        ({"claims": (a_claim(evidence=(by_proof,)),), "checks": ()},
         "claim C1: it names the check 'gears', which is not declared"),
        ({"claims": (a_claim(place=Place(file="notes.md", heading="The statements")),)},
         "claim C1: it points at 'notes.md', which is not in the folder"),
        ({"claims": (a_claim(place=Place(file="log.md", heading="The statments")),)},
         "claim C1: 'log.md' has no heading 'The statments'"),
        ({"claims": (a_claim(ideas=("R-1",)),)},
         "claim C1: it names the idea 'R-1', which ideas.json does not hold"),
        ({"claims": (a_claim(ideas=("R-2",)),), "ideas": some_ideas(an_idea())},
         "claim C1: it names the idea 'R-2', which ideas.json does not hold"),
        ({"files": frozenset({"log.md"})}, "check count: 'count.py' is not in the folder"),
        ({"claims": (a_claim(evidence=(by_proof,)),), "checks": (A_PROOF,)},
         "check gears: 'lean/Gears.lean' is not in the folder"),
        ({"checks": (A_SCRIPT, A_PROOF), "files": frozenset({"log.md", "count.py", "lean/Gears.lean"})},
         "check gears: no claim's evidence names it"),
        ({"ideas": some_ideas(an_idea(), an_idea())}, "the idea 'R-1' is there more than once"),
        ({"ideas": some_ideas(an_idea(status="proved"))},
         "idea R-1: its status 'proved' is not one of the file's status words"),
    ],
)  # fmt: skip
def test_each_thing_that_does_not_hold_together_is_found_and_named(
    changes: dict[str, Any], said: str
) -> None:
    assert problems(a_claim_set(**changes)) == (said,)
