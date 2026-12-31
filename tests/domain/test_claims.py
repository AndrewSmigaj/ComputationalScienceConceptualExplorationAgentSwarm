"""Guards: the shape of a claim. Evidence fits its kind, steps are numbered; a wording is its words."""

from __future__ import annotations

import json
from typing import Any

import pytest
from pydantic import ValidationError

from suite.domain.checks import ChecksFile
from suite.domain.claims import ClaimsFile, Covers, Evidence, Kind, Step, wording
from suite.domain.shapes import Broken, read_as, written
from tests.support import A_PROOF, A_SCRIPT, a_claim

GOOD: list[dict[str, Any]] = [
    {"kind": Kind.LEAN, "covers": Covers.WHOLE, "check": "gears"},
    {"kind": Kind.SCRIPT, "covers": Covers.INSTANCES, "what": "every widget up to size 5", "check": "count"},
    {"kind": Kind.BY_HAND, "covers": Covers.PART, "what": "the bound for even n"},
    {"kind": Kind.LITERATURE, "covers": Covers.WHOLE, "source": "A. Author, 'Gears' (1990)", "opened": False},
    {"kind": Kind.HUB, "covers": Covers.WHOLE, "source": "note 0123456789ab"},
    {"kind": Kind.SCRIPT, "covers": Covers.WHOLE, "check": "count", "declared_in": "tasks/widgets"},
]


@pytest.mark.parametrize("fields", GOOD)
def test_evidence_that_fits_its_kind_is_accepted(fields: dict[str, Any]) -> None:
    assert Evidence(**fields).kind is fields["kind"]


@pytest.mark.parametrize(
    ("fields", "said"),
    [
        ({"kind": Kind.SCRIPT, "covers": Covers.WHOLE}, "lean and script evidence names a check"),
        ({"kind": Kind.LEAN, "covers": Covers.WHOLE}, "lean and script evidence names a check"),
        ({"kind": Kind.BY_HAND, "covers": Covers.WHOLE, "check": "count"}, "and no other kind does"),
        ({"kind": Kind.SCRIPT, "covers": Covers.PART, "check": "count"}, "says which, in 'what'"),
        ({"kind": Kind.BY_HAND, "covers": Covers.INSTANCES}, "says which, in 'what'"),
        ({"kind": Kind.LITERATURE, "covers": Covers.WHOLE, "opened": True}, "names its source"),
        ({"kind": Kind.HUB, "covers": Covers.WHOLE}, "names its source"),
        (
            {"kind": Kind.LITERATURE, "covers": Covers.WHOLE, "source": "A paper"},
            "whether the source was opened",
        ),
        (
            {"kind": Kind.HUB, "covers": Covers.WHOLE, "source": "a note", "opened": True},
            "no other kind does",
        ),
        ({"kind": Kind.BY_HAND, "covers": Covers.WHOLE, "source": "my notebook"}, "no other kind does"),
        (
            {"kind": Kind.BY_HAND, "covers": Covers.WHOLE, "declared_in": "tasks/widgets"},
            "only evidence that names a check says which claim set declares it",
        ),
    ],
)
def test_evidence_that_does_not_fit_its_kind_is_refused(fields: dict[str, Any], said: str) -> None:
    with pytest.raises(ValidationError, match=said):
        Evidence(**fields)


def test_the_steps_of_a_proof_are_numbered_from_one_in_order() -> None:
    proof = (Step(n=1, text="Count the gears."), Step(n=2, text="Each is counted once."))
    assert a_claim(proof=proof).proof == proof
    for numbers in ([2, 3], [1, 3], [2, 1], [1, 1]):
        with pytest.raises(ValidationError, match="numbered 1, 2, 3"):
            a_claim(proof=tuple(Step(n=n, text="A step.") for n in numbers))


def test_a_file_is_read_back_exactly_as_it_was_written() -> None:
    claims = ClaimsFile(version=1, claims=(a_claim(), a_claim(id="C2", proof=(Step(n=1, text="Count."),))))
    checks = ChecksFile(version=1, checks=(A_SCRIPT, A_PROOF))
    assert read_as(ClaimsFile, written(claims), "claims.json") == claims
    assert read_as(ChecksFile, written(checks), "checks.json") == checks
    assert written(read_as(ClaimsFile, written(claims), "claims.json")) == written(claims)


def test_a_file_says_its_version_and_leaves_out_what_was_left_at_its_default() -> None:
    text = json.loads(written(ClaimsFile(version=1, claims=(a_claim(),))))
    assert text["version"] == 1
    assert "proof" not in text["claims"][0] and "what" not in text["claims"][0]["evidence"][0]


def as_text(**changes: Any) -> str:
    claim = json.loads(a_claim().model_dump_json()) | changes.pop("claim", {})
    return json.dumps({"version": 1, "claims": [claim]} | changes)


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("{not json", "tasks/x/claims.json: "),
        (as_text(version=2), "tasks/x/claims.json: version: Input should be 1"),
        (json.dumps({"claims": []}), "tasks/x/claims.json: version: Field required"),
        (as_text(mood="fine"), "tasks/x/claims.json: mood: Extra inputs are not permitted"),
        (
            as_text(claim={"statment": "A slip of the keys."}),
            "claims.0.statment: Extra inputs are not permitted",
        ),
        (as_text(claim={"evidence": [{"kind": "script", "covers": "the whole statement"}]}), "names a check"),
        (
            as_text(claim={"evidence": [{"kind": "a feeling", "covers": "a part"}]}),
            "claims.0.evidence.0.kind",
        ),
    ],
)
def test_a_broken_file_is_refused_and_the_refusal_names_the_file_and_the_place(text: str, said: str) -> None:
    with pytest.raises(Broken) as stop:
        read_as(ClaimsFile, text, "tasks/x/claims.json")
    assert said in str(stop.value)


def test_a_check_of_a_kind_the_suite_does_not_know_is_refused() -> None:
    text = json.dumps({"version": 1, "checks": [{"kind": "tea leaves", "id": "t", "what": "Reads them."}]})
    with pytest.raises(Broken, match="checks.0"):
        read_as(ChecksFile, text, "checks.json")


def test_the_wording_of_a_statement_changes_with_its_words_and_not_with_its_spacing() -> None:
    claim = a_claim()
    assert claim.wording == wording("Every widget of size n\n  has at most n gears.")
    assert claim.wording != wording("Every widget of size n has at most n + 1 gears.")
    # Only the statement is worded: a new title or a new label leaves every look at the claim as it was.
    assert a_claim(title="Another title", label="Checked by script").wording == claim.wording


def test_a_claim_names_each_of_its_checks_once() -> None:
    by_hand = Evidence(kind=Kind.BY_HAND, covers=Covers.WHOLE)
    script = Evidence(kind=Kind.SCRIPT, covers=Covers.PART, what="even n", check="count")
    again = Evidence(kind=Kind.SCRIPT, covers=Covers.INSTANCES, what="n up to 5", check="count")
    lean = Evidence(kind=Kind.LEAN, covers=Covers.PART, what="the bound", check="bound")
    assert a_claim(evidence=(by_hand, script, again, lean)).checks == ("bound", "count")
    assert a_claim(evidence=(by_hand,)).checks == ()


def test_a_check_declared_in_another_claim_set_is_not_one_of_the_claims_own() -> None:
    own = Evidence(kind=Kind.SCRIPT, covers=Covers.PART, what="even n", check="count")
    theirs = Evidence(kind=Kind.LEAN, covers=Covers.WHOLE, check="bound", declared_in="tasks/widgets")
    assert a_claim(evidence=(own, theirs)).checks == ("count",)
