"""Guards: the Lean check. The audit is added to a copy of the file, and og's answers are read as they are."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from suite.checks.commands import Commands, Done
from suite.checks.lean import ADDED, LONGEST, LeanRunner, audited, verdict_of
from suite.domain.checks import LeanCheck, Outcome

RECORDED = Path(__file__).resolve().parents[1] / "fixtures" / "og"
SCRATCH = Path("/tmp/suite-check-recorded")
IMAGE = (
    "images.opengoat.com/judge/pnp@sha256:908cb6fbb3e89a62cc0d2ab63f9bc11f2ef7236c7264fa6cd01b753a70e62abb"
)
CHECK = LeanCheck(
    kind="lean compile",
    id="maj3-level",
    what="The two laws of one gate.",
    file="lean/Maj3Level.lean",
    theorems=("Maj3Level.live_law", "Maj3Level.count_law"),
)
SOURCE = "import Mathlib\n\nnamespace Maj3Level\ntheorem live_law : True := trivial\nend Maj3Level\n\n\n"


def recorded(name: str, code: int, seconds: float = 140.0) -> Done:
    return Done(code, (RECORDED / f"{name}.json").read_text(encoding="utf-8"), "", seconds, False)


def test_the_audit_comes_after_the_file_with_one_assertion_for_each_named_theorem() -> None:
    whole = audited(SOURCE, CHECK.theorems)
    assert whole.startswith(SOURCE.rstrip() + "\n\n" + ADDED + "\n")
    assert whole.endswith(
        "\n#suite_assert_axioms Maj3Level.live_law\n#suite_assert_axioms Maj3Level.count_law\n"
    )
    assert "collectAxioms name" in whole and "``propext" in whole
    assert whole.count("#suite_assert_axioms ") == 3  # the command's own definition, and one for each theorem


def test_a_file_that_compiles_with_its_audit_passes_and_names_the_judge_image() -> None:
    verdict = verdict_of(recorded("passed", 0), CHECK, SCRATCH, 900)
    assert (verdict.outcome, verdict.reasons, verdict.notes) == (Outcome.PASSED, (), ())
    assert (verdict.by, verdict.seconds) == (IMAGE, 140.0)


def test_a_theorem_resting_on_a_proof_left_out_is_refused_in_the_compilers_words() -> None:
    verdict = verdict_of(recorded("refused-by-the-audit", 1, 7.0), CHECK, SCRATCH, 900)
    assert verdict.outcome is Outcome.FAILED
    assert verdict.reasons == (
        "lean/Maj3Level.lean:99:0: Maj3Level.count_law rests on the axiom sorryAx, "
        "which is not on the allowed list",
    )


def test_a_refused_files_warnings_are_notes_and_only_its_errors_are_reasons() -> None:
    verdict = verdict_of(recorded("refused-with-a-warning", 1, 7.0), CHECK, SCRATCH, 900)
    assert verdict.outcome is Outcome.FAILED
    assert verdict.reasons == (
        "lean/Maj3Level.lean:99:0: Maj3Level.count_law rests on the axiom sorryAx, "
        "which is not on the allowed list",
    )
    assert verdict.notes == ("lean/Maj3Level.lean:80:8: declaration uses `sorry`",)


def test_a_warning_is_kept_as_a_note_and_does_not_fail_the_check() -> None:
    verdict = verdict_of(recorded("passed-with-a-warning", 0), CHECK, SCRATCH, 900)
    assert (verdict.outcome, verdict.reasons) == (Outcome.PASSED, ())
    assert verdict.notes == ("lean/Maj3Level.lean:80:8: declaration uses `sorry`",)


def test_long_messages_are_cut_and_many_warnings_are_counted() -> None:
    hint = "`if_pos` has been deprecated\\n\\nHint: Replace the deprecated name"
    one = '{{"line": {n}, "col": 6, "severity": "warning", "message": "{hint}"}}'
    warnings = ", ".join(one.format(n=n, hint=hint) for n in range(1, 12))
    error = '{"line": 50, "col": 2, "message": "unsolved goals\\n' + "x" * 2000 + '"}'
    passed = Done(0, f'{{"ok": true, "warnings": [{warnings}]}}', "", 9.0, False)
    notes = verdict_of(passed, CHECK, SCRATCH, 900).notes
    assert notes[0] == "lean/Maj3Level.lean:1:6: `if_pos` has been deprecated"
    assert (len(notes), notes[-1]) == (9, "and 3 more warnings")

    failed = f'{{"ok": false, "refused": "lean-failed", "errors": [{error}], "warnings": [{warnings}]}}'
    verdict = verdict_of(Done(1, failed, "", 9.0, False), CHECK, SCRATCH, 900)
    assert verdict.outcome is Outcome.FAILED and len(verdict.notes) == 9
    [reason] = verdict.reasons
    assert reason.startswith("lean/Maj3Level.lean:50:2: unsolved goals\nxxx")
    assert len(reason) == len("lean/Maj3Level.lean:50:2: ") + LONGEST


@pytest.mark.parametrize(
    ("done", "reasons"),
    [
        (
            recorded("no-file", 2, 0.4),
            ("og refused (no-file): there is no file at lean/Nothing.lean",),
        ),
        (
            Done(
                75,
                '{"ok": false, "refused": "check-could-not-run", "fact": "the runtime died"}',
                "",
                3.0,
                False,
            ),
            ("og refused (check-could-not-run): the runtime died",),
        ),
        (
            Done(1, "", f"Traceback\n  File {SCRATCH}/lean/x\nog: it broke\n", 0.2, False),
            ("og's answer could not be read", "Traceback", "  File lean/x", "og: it broke"),
        ),
        (
            Done(0, '["not", "a", "table"]', "", 0.2, False),
            ("og's answer could not be read", '["not", "a", "table"]'),
        ),
        (Done(124, "", "", 900.0, True), ("it was stopped at its time limit of 900 s",)),
    ],
)
def test_anything_else_og_says_is_a_check_that_could_not_run(done: Done, reasons: tuple[str, ...]) -> None:
    verdict = verdict_of(done, CHECK, SCRATCH, 900)
    assert (verdict.outcome, verdict.reasons) == (Outcome.COULD_NOT_RUN, reasons)


def a_stand_in_og(folder: Path, answer: Path) -> Path:
    """A program that keeps what it was started with and the file it was given, then answers as og did."""
    program = folder / "og"
    program.write_text(
        f'#!/bin/sh\necho "$@" > "{folder}/arguments"\ncp "$2" "{folder}/compiled.lean"\ncat "{answer}"\n',
        encoding="utf-8",
    )
    program.chmod(0o755)
    return program


def test_og_is_given_a_copy_with_the_audit_and_the_claim_sets_file_is_left_alone(tmp_path: Path) -> None:
    timeout = shutil.which("timeout")
    assert timeout is not None
    root, bin_folder = tmp_path / "project", tmp_path / "bin"
    (root / "tasks/made-up/lean").mkdir(parents=True)
    bin_folder.mkdir()
    (root / "tasks/made-up/lean/Maj3Level.lean").write_text(SOURCE, encoding="utf-8")
    og = a_stand_in_og(bin_folder, RECORDED / "passed.json")

    runner = LeanRunner(root, Commands(timeout=timeout), og=str(og), seconds=900)
    verdict = runner.run("tasks/made-up", CHECK, ("lean/Maj3Level.lean",))

    assert (verdict.outcome, verdict.by) == (Outcome.PASSED, IMAGE)
    arguments = (bin_folder / "arguments").read_text(encoding="utf-8").split()
    assert arguments[0] == "lean" and arguments[2:] == ["--warnings", "--json"]
    assert arguments[1].endswith("/lean/Maj3Level.lean") and not arguments[1].startswith(str(root))
    assert (bin_folder / "compiled.lean").read_text(encoding="utf-8") == audited(SOURCE, CHECK.theorems)
    assert (root / "tasks/made-up/lean/Maj3Level.lean").read_text(encoding="utf-8") == SOURCE
    assert not Path(arguments[1]).exists()


def test_a_missing_og_is_a_check_that_could_not_run(tmp_path: Path) -> None:
    runner = LeanRunner(tmp_path, Commands(timeout="timeout"), og="an-og-that-is-not-there", seconds=900)
    verdict = runner.run("tasks/made-up", CHECK, ("lean/Maj3Level.lean",))
    assert verdict.outcome is Outcome.COULD_NOT_RUN
    assert verdict.reasons == ("the program 'an-og-that-is-not-there' is not on the PATH",)
