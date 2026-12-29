"""Guards: a real Lean compile with the axiom audit. The real proof passes; one with a step left out fails."""

from __future__ import annotations

import shutil
from pathlib import Path

from suite import app
from suite.domain.checks import Outcome
from suite.services.checking import Checking
from suite.store.claimsets import FileClaimSets

PROJECT = Path(__file__).resolve().parents[2]
SET = "tasks/475edf736ec8"
PROOF = "lean/Maj3Level.lean"
LAST_STEPS = "    count]\n  push_cast\n  ring\n"


def a_copy(root: Path, proof: str) -> Checking:
    """A project that holds the real claim set's declared checks, the real programs, and this proof."""
    (root / SET / "lean").mkdir(parents=True)
    (root / "config").mkdir()
    shutil.copyfile(PROJECT / "config" / "programs.toml", root / "config" / "programs.toml")
    shutil.copyfile(PROJECT / SET / "checks.json", root / SET / "checks.json")
    (root / SET / PROOF).write_text(proof, encoding="utf-8")
    return app.checking(root, app.places()[1], FileClaimSets(root, ("tasks",)))


def test_the_real_proof_passes_with_its_audit(tmp_path: Path) -> None:
    proof = (PROJECT / SET / PROOF).read_text(encoding="utf-8")
    result = a_copy(tmp_path, proof).run(SET, "maj3-level")
    assert (result.verdict.outcome, result.verdict.reasons) == (Outcome.PASSED, ())
    assert "@sha256:" in result.verdict.by
    assert (tmp_path / SET / PROOF).read_text(encoding="utf-8") == proof


def test_the_same_proof_with_its_last_steps_left_out_is_refused_by_the_audit(tmp_path: Path) -> None:
    proof = (PROJECT / SET / PROOF).read_text(encoding="utf-8")
    assert proof.count(LAST_STEPS) == 1
    left_out = proof.replace(LAST_STEPS, "    count]\n  sorry\n")
    result = a_copy(tmp_path, left_out).run(SET, "maj3-level")
    assert result.verdict.outcome is Outcome.FAILED
    [reason] = result.verdict.reasons
    assert "Maj3Level.count_law rests on the axiom sorryAx, which is not on the allowed list" in reason
    assert "declaration uses `sorry`" in " ".join(result.verdict.notes)
