"""Guards: trust status on disk. A changed file shows as stale at once; every real claim has its status."""

from __future__ import annotations

from pathlib import Path

import pytest

from suite.checks.standin import StandIn
from suite.domain.checks import Standing
from suite.domain.claimsets import NotThere
from suite.domain.trust import Attack, Freshness, InAWord
from suite.services.checking import Checking
from suite.services.status import Status
from suite.store.claimsets import FileClaimSets
from tests.support import NOON, a_claim_set, a_folder, a_result, a_verdict

PROJECT = Path(__file__).resolve().parents[2]
SET = "tasks/made-up"


def status(root: Path) -> Status:
    """The made-up claim set on disk, its one check run and passed."""
    a_folder(root)
    store = FileClaimSets(root, ("tasks",))
    store.write(a_claim_set())
    checking = Checking(store, StandIn({"count": a_verdict()}), (), now=lambda: NOON)
    checking.run(SET, "count")
    return Status(store, checking.standing)


def test_a_claim_whose_check_passed_on_the_files_as_they_are_is_fresh(tmp_path: Path) -> None:
    (one,) = status(tmp_path).of(SET)
    assert (one.claim, one.support, one.in_a_word) == (
        "C1",
        "script for the whole statement",
        InAWord.CHECKED,
    )
    assert (one.freshness, one.checks, one.attack) == (Freshness.FRESH, {"count": "pass"}, Attack.UNTESTED)


def test_a_changed_script_shows_as_stale_at_once(tmp_path: Path) -> None:
    service = status(tmp_path)
    (tmp_path / SET / "count.py").write_text("print(4)\n", encoding="utf-8")
    (one,) = service.of(SET)
    assert (one.freshness, one.checks) == (Freshness.STALE, {"count": "pass, stale"})
    assert one.support == "script for the whole statement"


def test_a_claim_set_without_claims_has_no_status(tmp_path: Path) -> None:
    (tmp_path / "tasks" / "empty").mkdir(parents=True)

    def never(claim_set_id: str) -> list[Standing]:
        raise AssertionError("no check is looked at when there is no claim")

    assert Status(FileClaimSets(tmp_path, ("tasks",)), never).of("tasks/empty") == ()


def test_every_real_claim_has_its_status() -> None:
    """Against the real records as they are stored, with every check taken as having passed: whether the
    checks still hold is `suite checks`' question, and reviews will come with the first critic experiment."""
    store = FileClaimSets(PROJECT, ("tasks",))

    def all_passed(claim_set_id: str) -> list[Standing]:
        return [
            Standing(check=one.id, last=a_result(check=one.id)) for one in store.load(claim_set_id).checks
        ]

    service = Status(store, all_passed)
    m_k = {one.claim: one for one in service.of("tasks/475edf736ec8")}
    windows = {one.claim: one for one in service.of("tasks/184b0b566a05")}
    assert list(m_k) == [f"S{n}" for n in range(1, 18)] and list(windows) == ["W-1", "W-2", "W-3", "W-4"]
    assert service.of("tasks/ac06f268fe5f") == ()
    assert (m_k["S6"].support, m_k["S6"].in_a_word) == ("script for the whole statement", InAWord.CHECKED)
    assert (m_k["S10"].support, m_k["S10"].freshness) == (
        "by hand for the whole statement",
        Freshness.NOTHING,
    )
    # S4 is argued by hand; the source opened speaks for a part of it only (restated 2026-12-29).
    assert m_k["S4"].known == "known, with the source opened (a part only)"
    assert m_k["S1"].known == "stated on the hub"
    # S13 to S15 only report what opened sources say: nothing of our own stands behind them, and they are
    # cited. S16 is argued from the sources, and a script settles what it can of it.
    cited = [m_k[name] for name in ("S13", "S14", "S15")]
    assert {(one.in_a_word, one.support) for one in cited} == {
        (InAWord.CITED, "nothing of our own; cited from opened sources")
    }
    assert m_k["S13"].known == "known, with the source opened (a part only)"
    assert m_k["S16"].support == "by hand for the whole statement; script for a part"
    # The looks of the second hand-in trial are in the record: the three cited statements were each held
    # against their passages, and S16 was attacked and held against its evidence.
    assert [one.attack for one in cited] == [Attack.IN_PART] * 3
    assert m_k["S16"].attack is Attack.NOTHING_OPEN
    # A look at an earlier wording counts for nothing: S11 was restated after its first look, S3 after two.
    assert (m_k["S11"].earlier_looks, m_k["S3"].earlier_looks) == (1, 2)
    assert windows["W-1"].support == "by hand for the whole statement; Lean for a part; script on instances"
    assert windows["W-1"].known == "known, with the source opened (a part only)"
    assert all(
        one.freshness in (Freshness.FRESH, Freshness.NOTHING) for one in (*m_k.values(), *windows.values())
    )


def test_one_claim_is_given_with_its_status_and_where_its_checks_stand(tmp_path: Path) -> None:
    service = status(tmp_path)
    shown = service.claim(SET, "C1")
    assert (shown.claim.id, shown.trust) == ("C1", service.of(SET)[0])
    assert [(one.check, one.word) for one in shown.checks] == [("count", "pass")]
    (tmp_path / SET / "count.py").write_text("print(4)\n", encoding="utf-8")
    stale = service.claim(SET, "C1")
    assert (stale.trust.freshness, stale.checks[0].word) == (Freshness.STALE, "pass, stale")
    with pytest.raises(NotThere, match="holds no claim 'C7'"):
        service.claim(SET, "C7")
