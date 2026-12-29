"""Guards: the check command. It really runs a script, keeps the result, and can be aimed at one claim."""

from __future__ import annotations

import json
from collections.abc import Callable
from typing import Any

from tests.project import SET, Project

Run = Callable[..., Any]


def results(project: Project) -> list[dict[str, Any]]:
    path = project.folder / "checks" / "results.jsonl"
    return (
        [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []
    )


def test_a_check_is_run_and_its_result_and_what_it_wrote_are_kept(project: Project, run: Run) -> None:
    said = run("check", SET)
    assert said.code == 0 and said.out.startswith("count: pass (")
    assert json.loads((project.folder / "gears.json").read_text(encoding="utf-8")) == {
        "gears": 3,
        "ratio": 1.5,
    }
    (kept,) = results(project)
    assert (kept["check"], kept["verdict"]["outcome"]) == ("count", "pass")
    assert kept["verdict"]["by"].startswith("Python 3.") and "gears.json" in kept["verdict"]["wrote"]


def test_with_stale_only_what_has_no_result_or_an_old_one_is_run(project: Project, run: Run) -> None:
    assert run("check", SET, "--stale").out.startswith("count: pass (")
    again = run("check", SET, "--stale")
    assert (again.code, again.out) == (0, f"{SET}: nothing to run\n") and len(results(project)) == 1
    project.change_the_script()
    assert run("check", SET, "--stale").out.startswith("count: pass (") and len(results(project)) == 2


def test_the_checks_of_one_claim_are_run_and_a_claim_by_hand_has_none(project: Project, run: Run) -> None:
    by_hand = run("check", SET, "--claim", "C2")
    assert (by_hand.code, by_hand.out, results(project)) == (0, f"{SET}: nothing to run\n", [])
    assert run("check", SET, "--claim", "C1").out.startswith("count: pass (")
    assert run("check", SET, "--claim", "C1", "--stale").out == f"{SET}: nothing to run\n"
    assert len(results(project)) == 1


def test_a_check_that_fails_ends_with_1_and_says_why(project: Project, run: Run) -> None:
    script = project.folder / "count.py"
    script.write_text(
        script.read_text(encoding="utf-8").replace('"gears": 3', '"gears": 4'), encoding="utf-8"
    )
    said = run("check", SET, "count")
    assert said.code == 1 and said.out.startswith("count: fail (")
    assert "  - gears.json: gears is 4, not 3\n" in said.out
    assert not (project.folder / "gears.json").exists()
    ran = run("check", SET, "--json").json
    assert ran["claim_set"] == SET
    assert [(one["check"], one["verdict"]["outcome"]) for one in ran["results"]] == [("count", "fail")]
    assert "  count: fail (20" in run("checks").out


def test_a_check_or_a_claim_that_is_not_there_is_refused_and_nothing_is_run(
    project: Project, run: Run
) -> None:
    unknown = run("check", SET, "gears")
    assert (unknown.code, unknown.out) == (2, "")
    assert unknown.err == f"refused: {SET} declares no check 'gears' (it declares: count)\n"
    assert (
        run("check", SET, "--claim", "C9").err == f"refused: {SET} holds no claim 'C9' (it holds: C1, C2)\n"
    )
    assert results(project) == []
