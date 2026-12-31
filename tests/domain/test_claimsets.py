"""Guards: a claim set holds together. A name used twice or a pointer to nothing is found and named."""

from __future__ import annotations

from typing import Any

import pytest

from suite.domain.asking import Role
from suite.domain.claims import Covers, Evidence, Kind, Place, Step
from suite.domain.claimsets import ClaimSet, NotThere, problems
from suite.domain.ideas import Idea, Ideas
from suite.domain.keys import Entry
from suite.domain.numbers import FromOutput, Sources
from suite.domain.reviews import Objection, Review
from suite.domain.rounds import Asked, Novelty, Response, Round, Taken
from tests.support import A_PROOF, A_SCRIPT, WORDING, a_claim, a_claim_set, a_key, a_key_set, a_planted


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


def test_a_review_that_points_at_a_step_of_the_proof_holds_together() -> None:
    proved = a_claim(proof=(Step(n=1, text="Count them."), Step(n=2, text="Add one.")))
    assert problems(a_claim_set(claims=(proved,), reviews=(a_review(step=2), a_review()))) == ()
    assert problems(a_claim_set(claims=(proved,), reviews=(a_review(step=3),))) == (
        "review 20260102-120000-critic-small: it points at step 3 of C1, whose proof has 2 steps",
    )


def test_a_folder_with_no_records_is_a_claim_set_with_no_problems() -> None:
    assert problems(ClaimSet(id="tasks/only-a-finding", files=frozenset({"finding.txt"}))) == ()


by_proof = Evidence(kind=Kind.LEAN, covers=Covers.WHOLE, check="gears")
by_both = (
    Evidence(kind=Kind.SCRIPT, covers=Covers.WHOLE, check="count"),
    Evidence(kind=Kind.SCRIPT, covers=Covers.WHOLE, check="again"),
)
TO_ONE_FILE = (
    A_SCRIPT.model_copy(update={"writes": ("gears.json",)}),
    A_SCRIPT.model_copy(update={"id": "again", "writes": ("gears.json",)}),
)
FROM_A_TABLE = FromOutput(kind="output", number="1.5", file="gears.json", at=("ratio",))


def a_review(claim: str = "C1", step: int | None = None) -> Review:
    objections = (Objection(text="A gap.", step=step),)
    return Review(
        claim=claim,
        by=Role.CRITIC,
        run="20260102-120000-critic-small",
        wording=WORDING,
        objections=objections,
    )


def a_round(*points: str) -> Round:
    """A round with one colleague, 'small', and an answer to each of the points named."""
    answers = tuple(
        Response(point=point, taken=Taken.NO, why="Not worth it.", novelty=Novelty.NEW) for point in points
    )
    asked = (Asked(model="small"),)
    return Round(version=1, id="round-1", what="A first look.", questions=asked, responses=answers)


def some_sources(text: str, *numbers: FromOutput) -> dict[str, Sources]:
    return {"findings/note.sources.json": Sources(version=1, text=text, numbers=numbers)}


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
        ({"claims": (a_claim(evidence=by_both),), "checks": TO_ONE_FILE},
         "the file 'gears.json' is written by more than one check"),
        ({"sources": some_sources("note.txt")},
         "sources findings/note.sources.json: 'note.txt' is not in the folder"),
        ({"sources": some_sources("log.md", FROM_A_TABLE)},
         "sources findings/note.sources.json: 'gears.json' is not in the folder"),
        ({"reviews": (a_review("C9"),)},
         "review 20260102-120000-critic-small: it is of the claim 'C9', which is not there"),
        ({"reviews": (a_review(step=1),)},
         "review 20260102-120000-critic-small: it points at step 1 of C1, whose proof has 0 steps"),
        ({"rounds": (a_round(), a_round())}, "the round 'round-1' is there more than once"),
        ({"rounds": (a_round("small/try/1", "large/weak/2"),)},
         "round round-1: an answer is to the point 'large/weak/2', and 'large' is not a colleague of the "
         "round"),
        ({"ideas": some_ideas(an_idea(), an_idea())}, "the idea 'R-1' is there more than once"),
        ({"ideas": some_ideas(an_idea(status="proved"))},
         "idea R-1: its status 'proved' is not one of the file's status words"),
    ],
)  # fmt: skip
def test_each_thing_that_does_not_hold_together_is_found_and_named(
    changes: dict[str, Any], said: str
) -> None:
    assert problems(a_claim_set(**changes)) == (said,)


def test_a_key_in_a_folder_of_its_own_holds_together_and_its_check_is_in_use() -> None:
    assert problems(a_key_set()) == ()
    sound = Entry(item="C1", drawn_from="a made-up claim", rests_on="Proved in Lean.")
    assert problems(a_key_set(key=a_key(sound))) == (
        "check count: no claim's evidence names it, nor does the key",
    )


def test_a_key_beside_claims_is_a_problem_for_what_shows_claims_could_show_it() -> None:
    assert problems(a_claim_set(key=a_key())) == (
        "the key lies in a folder that holds claims; a key is kept in a folder that holds none",
    )


def test_a_key_that_names_a_check_its_folder_does_not_declare_is_a_problem() -> None:
    elsewhere = Entry(item="C1", drawn_from="a made-up claim", planted=a_planted(check="tell"))
    assert problems(a_key_set(key=a_key(elsewhere))) == (
        "check count: no claim's evidence names it, nor does the key",
        "the key, on C1: it names the check 'tell', which is not declared",
    )
    # A check that another claim set declares is not looked for here: it is held against that claim set
    # where the records are validated together.
    there = Entry(item="C1", drawn_from="a made-up claim", planted=a_planted(declared_in="tasks/made-up"))
    assert problems(a_key_set(key=a_key(there), checks=(), files=frozenset({"key.json"}))) == ()


def test_a_claim_and_a_check_are_found_by_name_and_a_wrong_name_is_answered_with_those_there() -> None:
    claim_set = a_claim_set(claims=(a_claim(), a_claim(id="C2")), checks=(A_SCRIPT, A_PROOF))
    assert (claim_set.claim("C2").id, claim_set.check("gears")) == ("C2", A_PROOF)
    with pytest.raises(NotThere, match=r"tasks/made-up holds no claim 'C9' \(it holds: C1, C2\)"):
        claim_set.claim("C9")
    with pytest.raises(NotThere, match=r"tasks/made-up declares no check 'c' \(it declares: count, gears\)"):
        claim_set.check("c")
    with pytest.raises(NotThere, match=r"holds no claim 'C1' \(it holds: none\)"):
        ClaimSet(id="tasks/empty").claim("C1")


def test_a_check_declared_in_another_claim_set_is_not_looked_for_in_this_one() -> None:
    theirs = Evidence(kind=Kind.SCRIPT, covers=Covers.WHOLE, check="tally", declared_in="tasks/widgets")
    drawn = a_claim_set(claims=(a_claim(evidence=(theirs,)),), checks=())
    assert problems(drawn) == ()
    assert problems(a_claim_set(claims=(a_claim(evidence=(theirs,)),))) == (
        "check count: no claim's evidence names it",
    )
