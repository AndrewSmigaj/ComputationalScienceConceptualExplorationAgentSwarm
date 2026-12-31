"""Guards: trust status. Four answers from the records; cited needs opened sources; a look can go stale."""

from __future__ import annotations

from typing import Any

import pytest

from suite.domain.asking import Role
from suite.domain.checks import Outcome, Standing
from suite.domain.claims import Covers, Evidence, Kind, wording
from suite.domain.reviews import Objection, Review, State
from suite.domain.trust import Attack, Freshness, InAWord, status, trust
from tests.domain.test_claimsets import an_idea, some_ideas
from tests.support import WORDING, a_claim, a_claim_set, a_result, a_verdict

WHOLE, PART, INSTANCES = Covers.WHOLE, Covers.PART, Covers.INSTANCES


def by(kind: Kind, covers: Covers = WHOLE, **more: Any) -> Evidence:
    """A piece of evidence of this kind, with what its kind must say filled in."""
    fields: dict[str, Any] = {"kind": kind, "covers": covers}
    if covers is not WHOLE:
        fields["what"] = "some of it"
    if kind in (Kind.LEAN, Kind.SCRIPT):
        fields["check"] = "gears" if kind is Kind.LEAN else "count"
    if kind in (Kind.LITERATURE, Kind.HUB):
        fields["source"] = "A. Author, 'Gears' (1990)" if kind is Kind.LITERATURE else "note 0123456789ab"
    if kind is Kind.LITERATURE:
        fields["opened"] = True
    return Evidence(**(fields | more))


def stands(check: str = "count", outcome: Outcome = Outcome.PASSED, *changed: str) -> Standing:
    return Standing(
        check=check, last=a_result(check=check, verdict=a_verdict(outcome=outcome)), changed=changed
    )


PASSED = {"count": stands(), "gears": stands("gears")}
A_GAP = Objection(text="Step 2 uses n > 1.", step=2)
SETTLED = A_GAP.model_copy(update={"state": State.ANSWERED, "answer": "The check covers n = 1."})
UPHELD = A_GAP.model_copy(update={"state": State.UPHELD, "answer": "The bound fails at n = 1."})


def review(role: Role = Role.CRITIC, *objections: Objection, claim: str = "C1", of: str = WORDING) -> Review:
    """A look at the made-up claim; `of` is the wording it was at, the present one unless another is given."""
    run = f"20260102-120000-{role.value}-small"
    return Review(claim=claim, by=role, run=run, wording=of, objections=objections)


# A critic that worked out two of the claim's numbers for itself and was shown nothing else of it.
OF_A_PART = Review(
    claim="C1", by=Role.CRITIC, run="20260102-130000-critic-small", wording=WORDING, part="its two numbers"
)
# What stood for the made-up claim's statement before it was narrowed to "of size n".
BEFORE = wording("Every widget has at most n gears.")
CITED = "nothing of our own; cited from opened sources"


@pytest.mark.parametrize(
    ("evidence", "support", "word"),
    [
        ((), "idea only", InAWord.IDEA),
        # It only reports what sources say, and each of them was opened: cited.
        ((by(Kind.LITERATURE),), CITED, InAWord.CITED),
        ((by(Kind.LITERATURE, PART), by(Kind.LITERATURE, PART)), CITED, InAWord.CITED),
        ((by(Kind.LITERATURE), by(Kind.HUB)), CITED, InAWord.CITED),
        # One source known from a summary only, and nothing is cited: what was not read is not reported.
        ((by(Kind.LITERATURE, opened=False),), "idea only", InAWord.IDEA),
        ((by(Kind.LITERATURE), by(Kind.LITERATURE, opened=False)), "idea only", InAWord.IDEA),
        # What the hub states is no source that was read.
        ((by(Kind.HUB),), "idea only", InAWord.IDEA),
        # Anything of our own behind it, and the word is for that.
        ((by(Kind.LITERATURE), by(Kind.BY_HAND, PART)), "by hand for a part", InAWord.BY_HAND),
        ((by(Kind.BY_HAND),), "by hand for the whole statement", InAWord.BY_HAND),
        ((by(Kind.BY_HAND, PART),), "by hand for a part", InAWord.BY_HAND),
        ((by(Kind.SCRIPT),), "script for the whole statement", InAWord.CHECKED),
        ((by(Kind.LEAN),), "Lean for the whole statement", InAWord.CHECKED),
        ((by(Kind.SCRIPT, INSTANCES),), "script on instances", InAWord.PARTLY),
        ((by(Kind.LEAN, PART),), "Lean for a part", InAWord.PARTLY),
        (
            (by(Kind.SCRIPT, INSTANCES), by(Kind.BY_HAND), by(Kind.LEAN, PART)),
            "by hand for the whole statement; Lean for a part; script on instances",
            InAWord.PARTLY,
        ),
        (
            (by(Kind.BY_HAND), by(Kind.SCRIPT), by(Kind.LEAN), by(Kind.SCRIPT, PART), by(Kind.SCRIPT, PART)),
            "Lean for the whole statement; script for the whole statement; by hand for the whole statement; "
            "script for a part",
            InAWord.CHECKED,
        ),
    ],
)
def test_support_is_each_kind_of_our_own_evidence_with_its_reach(
    evidence: tuple[Evidence, ...], support: str, word: InAWord
) -> None:
    worked_out = trust(a_claim(evidence=evidence), PASSED, ())
    assert (worked_out.support, worked_out.in_a_word) == (support, word)


@pytest.mark.parametrize(
    ("evidence", "standings", "freshness", "checks"),
    [
        ((by(Kind.BY_HAND),), PASSED, Freshness.NOTHING, {}),
        ((by(Kind.SCRIPT),), PASSED, Freshness.FRESH, {"count": "pass"}),
        ((by(Kind.SCRIPT),), {}, Freshness.NEVER_RUN, {"count": "never run"}),
        ((by(Kind.SCRIPT),), {"count": Standing(check="count")}, Freshness.NEVER_RUN, {"count": "never run"}),
        ((by(Kind.SCRIPT),), {"count": stands("count", Outcome.PASSED, "count.py has changed")},
         Freshness.STALE, {"count": "pass, stale"}),
        ((by(Kind.SCRIPT),), {"count": stands("count", Outcome.FAILED)}, Freshness.FAILS, {"count": "fail"}),
        # A failure on files that have changed since says nothing about the files as they are now.
        ((by(Kind.SCRIPT),), {"count": stands("count", Outcome.FAILED, "count.py has changed")},
         Freshness.STALE, {"count": "fail, stale"}),
        ((by(Kind.SCRIPT),), {"count": stands("count", Outcome.COULD_NOT_RUN)},
         Freshness.COULD_NOT_RUN, {"count": "could not run"}),
        # The worst of the checks is the word.
        ((by(Kind.SCRIPT), by(Kind.LEAN, PART)), PASSED | {"gears": stands("gears", Outcome.PASSED, "x")},
         Freshness.STALE, {"count": "pass", "gears": "pass, stale"}),
        ((by(Kind.SCRIPT), by(Kind.LEAN, PART)), {"count": stands("count", Outcome.FAILED)},
         Freshness.FAILS, {"count": "fail", "gears": "never run"}),
        ((by(Kind.SCRIPT), by(Kind.LEAN, PART)),
         {"count": stands("count", Outcome.COULD_NOT_RUN), "gears": stands("gears", Outcome.PASSED, "x")},
         Freshness.COULD_NOT_RUN, {"count": "could not run", "gears": "pass, stale"}),
    ],
)  # fmt: skip
def test_freshness_is_the_worst_of_the_checks_the_evidence_names(
    evidence: tuple[Evidence, ...],
    standings: dict[str, Standing],
    freshness: Freshness,
    checks: dict[str, str],
) -> None:
    worked_out = trust(a_claim(evidence=evidence), standings, ())
    assert (worked_out.freshness, worked_out.checks) == (freshness, checks)


def test_stale_evidence_shows_as_stale_and_the_support_is_still_named() -> None:
    stale = {"count": stands("count", Outcome.PASSED, "count.py has changed")}
    worked_out = trust(a_claim(evidence=(by(Kind.SCRIPT),)), stale, ())
    assert (worked_out.support, worked_out.in_a_word) == ("script for the whole statement", InAWord.CHECKED)
    assert worked_out.freshness is Freshness.STALE


@pytest.mark.parametrize(
    ("reviews", "attack", "objections"),
    [
        ((), Attack.UNTESTED, ()),
        ((review(),), Attack.NOTHING_OPEN, ()),
        ((review(Role.CRITIC, SETTLED),), Attack.NOTHING_OPEN, ()),
        ((review(Role.CRITIC, A_GAP),), Attack.OPEN,
         ("open: step 2: Step 2 uses n > 1. (critic, 20260102-120000-critic-small)",)),
        ((review(Role.CRITIC, UPHELD),), Attack.REFUTED,
         ("upheld: step 2: Step 2 uses n > 1. (critic, 20260102-120000-critic-small)",)),
        # One objection upheld outweighs any number of reviews that found nothing.
        ((review(), review(), review(Role.CRITIC, UPHELD, A_GAP)), Attack.REFUTED,
         ("upheld: step 2: Step 2 uses n > 1. (critic, 20260102-120000-critic-small)",
          "open: step 2: Step 2 uses n > 1. (critic, 20260102-120000-critic-small)")),
        # A look at a part of the statement is not a look at the claim: it shows as what it is, until a
        # critic has looked at all of it.
        ((OF_A_PART,), Attack.IN_PART, ()),
        ((OF_A_PART, OF_A_PART), Attack.IN_PART, ()),
        ((OF_A_PART, review()), Attack.NOTHING_OPEN, ()),
        ((OF_A_PART, review(Role.COLLEAGUE)), Attack.IN_PART, ()),
        ((OF_A_PART.model_copy(update={"objections": (A_GAP,)}),), Attack.OPEN,
         ("open: step 2: Step 2 uses n > 1. (critic, 20260102-130000-critic-small)",)),
        # Another claim's review says nothing about this one.
        ((review(), review(Role.CRITIC, UPHELD, claim="C2")), Attack.NOTHING_OPEN, ()),
    ],
)  # fmt: skip
def test_attack_is_what_the_reviews_of_the_claim_come_to(
    reviews: tuple[Review, ...], attack: Attack, objections: tuple[str, ...]
) -> None:
    worked_out = trust(a_claim(), PASSED, reviews)
    assert (worked_out.attack, worked_out.objections) == (attack, objections)


@pytest.mark.parametrize(
    ("reviews", "attack", "earlier_looks"),
    [
        # Every look was at the earlier wording: the claim as it stands has not been looked at.
        ((review(of=BEFORE),), Attack.EARLIER, 1),
        ((review(of=BEFORE), review(Role.CRITIC, SETTLED, of=BEFORE)), Attack.EARLIER, 2),
        # A look at the present wording counts, whatever was looked at before.
        ((review(of=BEFORE), review()), Attack.NOTHING_OPEN, 1),
        # The look at the whole statement was at the earlier wording: of this one, only a part was looked at.
        ((review(of=BEFORE), OF_A_PART), Attack.IN_PART, 1),
        # A colleague's look is no critic's look, at whichever wording.
        ((review(Role.COLLEAGUE, of=BEFORE),), Attack.UNTESTED, 0),
        ((review(), review(Role.COLLEAGUE, of=BEFORE)), Attack.NOTHING_OPEN, 0),
    ],
)  # fmt: skip
def test_a_look_at_an_earlier_wording_counts_for_nothing(
    reviews: tuple[Review, ...], attack: Attack, earlier_looks: int
) -> None:
    worked_out = trust(a_claim(), PASSED, reviews)
    assert (worked_out.attack, worked_out.earlier_looks) == (attack, earlier_looks)


def test_a_look_goes_out_of_date_when_the_statement_is_worded_anew() -> None:
    looked_at = (review(),)
    assert trust(a_claim(), PASSED, looked_at).attack is Attack.NOTHING_OPEN
    reworded = a_claim(statement="Every widget of size n has at most n + 1 gears.")
    assert trust(reworded, PASSED, looked_at).attack is Attack.EARLIER
    # Only the words count: the same statement broken into lines another way is the same wording.
    rewrapped = a_claim(statement="Every widget of size n\nhas   at most n gears.")
    assert trust(rewrapped, PASSED, looked_at).attack is Attack.NOTHING_OPEN


def test_an_objection_to_an_earlier_wording_stands_until_it_is_answered_by_hand() -> None:
    doubted = trust(a_claim(), PASSED, (review(Role.CRITIC, A_GAP, of=BEFORE), review()))
    assert doubted.attack is Attack.OPEN
    assert doubted.objections == (
        "open: step 2: Step 2 uses n > 1. (critic, 20260102-120000-critic-small, of an earlier wording)",
    )


def test_a_colleagues_agreement_changes_nothing() -> None:
    alone = trust(a_claim(), PASSED, ())
    agreed = trust(a_claim(), PASSED, (review(Role.COLLEAGUE), review(Role.COLLEAGUE, SETTLED)))
    assert agreed == alone and agreed.attack is Attack.UNTESTED


def test_a_colleagues_objection_still_counts_against_the_claim() -> None:
    doubted = trust(a_claim(), PASSED, (review(), review(Role.COLLEAGUE, A_GAP)))
    assert doubted.attack is Attack.OPEN
    assert doubted.objections == (
        "open: step 2: Step 2 uses n > 1. (colleague, 20260102-120000-colleague-small)",
    )


@pytest.mark.parametrize(
    ("evidence", "looked_in", "known"),
    [
        ((), (), "not looked"),
        ((by(Kind.SCRIPT),), ("Wegener (1987)",), "not found in the sources opened"),
        ((by(Kind.LITERATURE),), (), "known, with the source opened"),
        ((by(Kind.LITERATURE, opened=False),), (), "known from a summary only"),
        ((by(Kind.HUB),), (), "stated on the hub"),
        ((by(Kind.LITERATURE, PART),), ("Wegener (1987)",), "known, with the source opened (a part only)"),
        ((by(Kind.HUB, PART),), (), "stated on the hub (a part only)"),
        (
            (by(Kind.LITERATURE, opened=False), by(Kind.HUB), by(Kind.LITERATURE)),
            (),
            "known, with the source opened",
        ),
        ((by(Kind.LITERATURE, opened=False), by(Kind.HUB)), (), "stated on the hub"),
        ((by(Kind.LITERATURE, PART), by(Kind.LITERATURE, opened=False)), (), "known from a summary only"),
    ],
)
def test_known_is_what_the_sources_outside_say(
    evidence: tuple[Evidence, ...], looked_in: tuple[str, ...], known: str
) -> None:
    assert trust(a_claim(evidence=evidence, looked_in=looked_in), PASSED, ()).known == known


@pytest.mark.parametrize(
    ("typed", "evidence", "differs"),
    [
        ("checked", (by(Kind.SCRIPT),), ()),
        ("partly checked", (by(Kind.SCRIPT, INSTANCES),), ()),
        ("checked", (by(Kind.SCRIPT, INSTANCES),),
         ("idea R-1 is typed 'checked'; the evidence recorded for C1 comes to 'partly checked'",)),
        ("by hand", (by(Kind.SCRIPT),),
         ("idea R-1 is typed 'by hand'; the evidence recorded for C1 comes to 'checked'",)),
        ("idea only", (by(Kind.BY_HAND),),
         ("idea R-1 is typed 'idea only'; the evidence recorded for C1 comes to 'by hand'",)),
        ("dead end", (by(Kind.BY_HAND),), ()),  # not a word for support: nothing to compare
    ],
)  # fmt: skip
def test_a_typed_status_that_differs_from_the_worked_out_one_is_a_finding(
    typed: str, evidence: tuple[Evidence, ...], differs: tuple[str, ...]
) -> None:
    ideas = some_ideas(an_idea(status=typed)).model_copy(update={"status_words": (typed,)})
    claim = a_claim(evidence=evidence, ideas=("R-1",))
    assert trust(claim, PASSED, (), ideas).differs == differs
    assert trust(claim, PASSED, ()).differs == ()  # no ideas file: nothing typed to compare with


def test_the_label_typed_by_hand_is_kept_beside_what_is_worked_out() -> None:
    worked_out = trust(a_claim(label="Proved, I think"), PASSED, ())
    assert (worked_out.label, worked_out.in_a_word) == ("Proved, I think", InAWord.CHECKED)


def test_the_four_answers_do_not_move_each_other() -> None:
    claim = a_claim(evidence=(by(Kind.LEAN), by(Kind.LITERATURE, opened=False)))
    stale = {"gears": stands("gears", Outcome.PASSED, "lean/Gears.lean has changed")}
    worked_out = trust(claim, stale, (review(Role.CRITIC, UPHELD),))
    assert (worked_out.support, worked_out.freshness) == ("Lean for the whole statement", Freshness.STALE)
    assert (worked_out.attack, worked_out.known) == (Attack.REFUTED, "known from a summary only")


def test_every_claim_of_a_claim_set_has_its_status() -> None:
    second = a_claim(id="C2", evidence=(by(Kind.BY_HAND),))
    claim_set = a_claim_set(claims=(a_claim(), second), reviews=(review(claim="C2"),))
    first, other = status(claim_set, PASSED)
    assert (first.claim, first.attack, first.freshness) == ("C1", Attack.UNTESTED, Freshness.FRESH)
    assert (other.claim, other.attack, other.freshness) == ("C2", Attack.NOTHING_OPEN, Freshness.NOTHING)
