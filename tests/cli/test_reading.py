"""Guards: the commands that only read: validate, checks, numbers, sources. In words and in JSON, with
their ends."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from suite.domain.references import Passage
from suite.store.claimsets import FileClaimSets
from tests.project import SET, Project
from tests.support import A_COPY, A_PASSAGE, a_reference

Run = Callable[..., Any]


def test_validate_says_what_a_claim_set_holds_and_that_it_holds_together(run: Run) -> None:
    # Until its check has run, the table a number is said to come from is not there.
    early = run("validate")
    assert early.code == 1
    assert "  - sources findings/note.sources.json: 'gears.json' is not in the folder\n" in early.out
    run("check", SET)
    said = run("validate")
    assert (said.code, said.out, said.err) == (0, f"{SET}: 2 claims, 1 checks, 2 ideas: holds together\n", "")
    assert run("validate", "--json").json == {
        "claim_sets": [{"id": SET, "claims": 2, "checks": 1, "ideas": 2, "problems": []}]
    }


def test_validate_ends_with_1_and_names_what_does_not_hold(project: Project, run: Run) -> None:
    run("check", SET)
    (project.folder / "count.py").unlink()
    said = run("validate", SET)
    assert said.code == 1 and "1 problem(s)" in said.out
    assert "  - check count: 'count.py' is not in the folder" in said.out
    (project.folder / "claims.json").write_text('{"version": 1, "claims": [{"id": "C1"}]}', encoding="utf-8")
    broken = run("validate", "--json")
    assert (
        broken.code == 1 and "claims.0.title: Field required" in broken.json["claim_sets"][0]["problems"][0]
    )
    assert "there is no claim set 'tasks/nowhere'" in run("validate", "tasks/nowhere").out


def test_checks_says_where_each_check_stands_and_ends_with_1_until_all_hold(run: Run) -> None:
    before = run("checks")
    assert (before.code, before.out) == (1, f"{SET}: 0 of 1 checks hold\n  count: never run\n")
    assert run("check", SET).code == 0
    after = run("checks")
    assert after.code == 0 and after.out.startswith(f"{SET}: 1 of 1 checks hold\n  count: pass (20")
    (report,) = run("checks", "--json").json["claim_sets"][SET]
    assert (report["check"], report["stands"], report["holds"]) == ("count", "pass", True)
    assert report["changed_since"] == [] and report["last_run"].startswith("20")


def test_checks_names_what_changed_since_a_check_last_ran(project: Project, run: Run) -> None:
    run("check", SET)
    project.change_the_script()
    said = run("checks")
    assert said.code == 1 and "  count: pass, stale (20" in said.out
    assert "    - count.py has changed\n" in said.out


def test_sources_holds_each_kept_passage_against_the_kept_copy_of_its_source(
    project: Project, run: Run
) -> None:
    none = run("sources")
    assert (none.code, none.out) == (0, f"{SET}: no passage kept from a source\n")
    wrong = Passage(n=2, where="Theorem 1", words="at most n - 1 gears")
    FileClaimSets(project.root, ("tasks",)).write_references(SET, (a_reference(passages=(A_PASSAGE, wrong)),))
    # A copy that is not on this computer is said, and is not a failure: it shows nothing either way.
    absent = run("sources")
    assert (absent.code, absent.out) == (
        0,
        f"{SET}: 2 passage(s) kept from 1 source(s): 2 no copy on this computer\n"
        "  - author-1990, passage 1 (the abstract): no copy on this computer\n"
        "  - author-1990, passage 2 (Theorem 1): no copy on this computer\n",
    )
    kept = project.root / "data/sources/author-1990"
    kept.mkdir(parents=True)
    (kept / "paper.txt").write_bytes(A_COPY)
    held = run("sources", SET)
    assert (held.code, held.out) == (
        1,
        f"{SET}: 2 passage(s) kept from 1 source(s): 1 found, 1 not found\n"
        "  - author-1990, passage 2 (Theorem 1): not found\n",
    )
    assert [one["held"] for one in run("sources", "--json").json["claim_sets"][SET]] == ["found", "not found"]


def test_numbers_holds_only_while_the_check_behind_a_number_holds(project: Project, run: Run) -> None:
    never_run = run("numbers")
    assert never_run.code == 1 and "2 problem(s)" in never_run.out
    assert "  - 1.5: it rests on the check 'count', which stands as: never run\n" in never_run.out
    assert "  - 1.5: gears.json is not there, or is not a JSON file\n" in never_run.out
    run("check", SET)
    held = run("numbers")
    assert (held.code, held.out) == (
        0,
        f"{SET}/note.txt: 1 decimal in the text; sources: 1 output: every number has its source\n"
        "  rests on the checks: count\n",
    )
    (trace,) = run("numbers", "--json").json["claim_sets"][SET]
    assert (trace["text"], trace["holds"], trace["rests_on"]) == ("note.txt", True, ["count"])
    (project.folder / "note.txt").write_text("A widget has 3 gears: 1.6 for two parts.\n", encoding="utf-8")
    changed = run("numbers")
    assert changed.code == 1 and "1.6 has no declared source" in changed.out
