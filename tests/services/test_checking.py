"""Guards: running checks. Every run is kept with what it read; a changed file makes a pass stale."""

from __future__ import annotations

from datetime import timedelta
from pathlib import Path

import pytest

from suite.checks.standin import StandIn
from suite.domain.checks import Outcome, ScriptCheck, Verdict, declaration, fingerprint
from suite.domain.claims import Covers, Evidence, Kind
from suite.domain.claimsets import NotThere
from suite.domain.private import MARK
from suite.domain.shapes import Broken
from suite.services.checking import Checking
from suite.store.claimsets import FileClaimSets
from tests.support import A_SCRIPT, COUNT_PY, NOON, PRIVATE, a_claim, a_claim_set, a_folder, a_verdict

SET = "tasks/made-up"
FAILED = a_verdict(outcome=Outcome.FAILED, reasons=("it ended with exit code 1",))


def checking(root: Path, *checks: ScriptCheck, **verdicts: Verdict) -> Checking:
    """The made-up claim set on disk with these checks declared, and a runner that gives these verdicts."""
    store = FileClaimSets(root, ("tasks",))
    if not (root / SET).exists():
        a_folder(root)
    store.write(a_claim_set(checks=checks or (A_SCRIPT,)))
    return Checking(store, StandIn({"count": a_verdict()} | verdicts), PRIVATE, now=lambda: NOON)


def ran(service: Checking) -> list[tuple[str, str, tuple[str, ...]]]:
    assert isinstance(service.runner, StandIn)
    return service.runner.ran


def test_a_run_is_kept_with_the_time_the_declaration_and_what_it_could_read(tmp_path: Path) -> None:
    service = checking(tmp_path)
    (tmp_path / SET / "helper.py").write_text("", encoding="utf-8")
    result = service.run(SET, "count")
    assert (result.check, result.at, result.verdict) == ("count", NOON, a_verdict())
    assert result.declared == declaration(A_SCRIPT)
    assert result.read == {"count.py": fingerprint(COUNT_PY.encode()), "helper.py": fingerprint(b"")}
    assert ran(service) == [(SET, "count", ("count.py", "helper.py"))]
    assert service.claim_sets.load(SET).results == (result,)


def test_every_run_is_kept_whatever_came_of_it(tmp_path: Path) -> None:
    service = checking(tmp_path, count=FAILED)
    first = service.run(SET, "count")
    again = service.run(SET, "count")
    assert first.verdict.outcome is Outcome.FAILED
    assert service.claim_sets.load(SET).results == (first, again)


def test_the_time_is_kept_to_the_second(tmp_path: Path) -> None:
    service = checking(tmp_path)
    exact = Checking(
        service.claim_sets, service.runner, (), now=lambda: NOON + timedelta(microseconds=123456)
    )
    assert exact.run(SET, "count").at == NOON


def test_what_a_program_printed_is_written_down_without_private_strings(tmp_path: Path) -> None:
    printed = a_verdict(
        outcome=Outcome.FAILED,
        reasons=('  File "/home/jexample/.local/lib/numpy/core.py", line 3', "ValueError: no"),
        notes=("run by Jordan Example",),
    )
    service = checking(tmp_path, count=printed)
    verdict = service.run(SET, "count").verdict
    assert verdict.reasons == (f'  File "{MARK}/.local/lib/numpy/core.py", line 3', "ValueError: no")
    assert verdict.notes == (f"run by {MARK}",)
    written = (tmp_path / SET / "checks" / "results.jsonl").read_text(encoding="utf-8")
    assert "jexample" not in written.lower() and "jordan" not in written.lower()


def test_a_check_whose_file_is_not_there_is_not_started(tmp_path: Path) -> None:
    service = checking(tmp_path, A_SCRIPT.model_copy(update={"reads": ("sizes.json",)}))
    result = service.run(SET, "count")
    assert result.verdict.outcome is Outcome.COULD_NOT_RUN
    assert result.verdict.reasons == ("sizes.json is not in the claim set",)
    assert ran(service) == [] and service.claim_sets.load(SET).results == (result,)


def test_a_check_that_is_not_declared_cannot_be_run(tmp_path: Path) -> None:
    service = checking(tmp_path)
    with pytest.raises(NotThere, match=r"tasks/made-up declares no check 'gears' \(it declares: count\)"):
        service.run(SET, "gears")
    with pytest.raises(NotThere):
        service.chosen(SET, ["count", "gears"])
    with pytest.raises(Broken, match="there is no claim set 'tasks/elsewhere'"):
        service.run("tasks/elsewhere", "count")
    assert ran(service) == []


def test_a_pass_holds_until_a_file_it_read_changes_and_holds_again_after_a_new_run(tmp_path: Path) -> None:
    service = checking(tmp_path)
    assert [(one.check, one.word, one.holds) for one in service.standing(SET)] == [
        ("count", "never run", False)
    ]

    service.run(SET, "count")
    assert [(one.word, one.holds, one.changed) for one in service.standing(SET)] == [("pass", True, ())]

    (tmp_path / SET / "count.py").write_text("print(4)\n", encoding="utf-8")
    (tmp_path / SET / "helper.py").write_text("", encoding="utf-8")
    (tmp_path / SET / "log.md").write_text(
        "# A made-up log\n\n## The statements\n\nMore.\n", encoding="utf-8"
    )
    [stale] = service.standing(SET)
    assert (stale.word, stale.holds) == ("pass, stale", False)
    assert stale.changed == ("count.py has changed", "helper.py is new among the files it reads")

    service.run(SET, "count")
    assert [(one.word, one.holds) for one in service.standing(SET)] == [("pass", True)]


def test_a_file_a_check_left_is_watched_too(tmp_path: Path) -> None:
    writes = A_SCRIPT.model_copy(update={"writes": ("gears.json",)})
    service = checking(tmp_path, writes, count=a_verdict(wrote={"gears.json": fingerprint(b'{"gears": 3}')}))
    (tmp_path / SET / "gears.json").write_text('{"gears": 3}', encoding="utf-8")
    service.run(SET, "count")
    assert service.standing(SET)[0].holds
    (tmp_path / SET / "gears.json").write_text('{"gears": 30}', encoding="utf-8")
    assert service.standing(SET)[0].changed == ("gears.json is not as the check left it",)


def test_the_checks_to_run_are_those_named_or_all_and_with_stale_only_those_not_fresh(tmp_path: Path) -> None:
    other = A_SCRIPT.model_copy(update={"id": "count-again"})
    service = checking(tmp_path, A_SCRIPT, other, **{"count-again": FAILED})
    assert service.chosen(SET) == ["count", "count-again"]
    assert service.chosen(SET, ["count-again"]) == ["count-again"]
    assert service.chosen(SET, stale_only=True) == ["count", "count-again"]

    service.run(SET, "count")
    service.run(SET, "count-again")
    assert service.chosen(SET, stale_only=True) == []
    (tmp_path / SET / "count.py").write_text("print(4)\n", encoding="utf-8")
    assert service.chosen(SET, stale_only=True) == ["count", "count-again"]
    assert service.chosen(SET, ["count"], stale_only=True) == ["count"]


def test_a_claim_set_with_no_checks_has_nothing_standing(tmp_path: Path) -> None:
    store = FileClaimSets(tmp_path, ("tasks",))
    a_folder(tmp_path)
    service = Checking(store, StandIn({}), PRIVATE, now=lambda: NOON)
    assert (service.standing(SET), service.chosen(SET)) == ([], [])


def test_the_checks_of_one_claim_are_chosen_by_its_evidence(tmp_path: Path) -> None:
    store = FileClaimSets(tmp_path, ("tasks",))
    a_folder(tmp_path)
    other = A_SCRIPT.model_copy(update={"id": "count-again"})
    by_hand = a_claim(id="C2", evidence=(Evidence(kind=Kind.BY_HAND, covers=Covers.WHOLE),))
    store.write(a_claim_set(claims=(a_claim(), by_hand), checks=(A_SCRIPT, other)))
    service = Checking(
        store, StandIn({"count": a_verdict(), "count-again": a_verdict()}), PRIVATE, lambda: NOON
    )
    assert service.chosen(SET) == ["count", "count-again"]
    assert service.chosen(SET, claim="C1") == ["count"]
    assert service.chosen(SET, ["count-again"], claim="C1") == ["count-again", "count"]
    assert service.chosen(SET, claim="C2") == []  # by hand: it has nothing to run, and nothing else is run
    service.run(SET, "count")
    assert service.chosen(SET, claim="C1", stale_only=True) == []
    with pytest.raises(NotThere, match=r"holds no claim 'C9' \(it holds: C1, C2\)"):
        service.chosen(SET, claim="C9")
