"""Guards: the look command. A look that was asked is a problem until recorded; it counts for one wording."""

from __future__ import annotations

import json
from collections.abc import Callable
from typing import Any

from suite.domain.experiments import Asked
from tests.project import AN_ATTACK, LOOK, SET, Project

Run = Callable[..., Any]
BOUND = Asked(recipe="attack", claim_set=SET, claim="C2", model="small")
NAME = f"'attack' on C2 of {SET} by 'small'"
FINDS_NOTHING = AN_ATTACK | {"verdict": "sound", "objection": ""}


def ask(project: Project, run: Run) -> str:
    """Put the experiment's one question, an attack on C2, and say which run answered it."""
    project.experiment(BOUND)
    asked = run("experiment", LOOK, "--ask-next", "--yes", "made-up-yes", "--json")
    assert asked.code == 0
    return str(asked.json["run"])


def reword(project: Project, claim_id: str, statement: str) -> None:
    """Write a claim's statement anew, as a repair of the claim would."""
    path = project.folder / "claims.json"
    held = json.loads(path.read_text(encoding="utf-8"))
    for claim in held["claims"]:
        if claim["id"] == claim_id:
            claim["statement"] = statement
    path.write_text(json.dumps(held, indent=2) + "\n", encoding="utf-8")


def test_a_look_that_was_asked_is_a_problem_of_the_records_until_it_is_recorded(
    project: Project, run: Run
) -> None:
    # The made-up records hold together once their one check has written its table.
    assert (run("check", SET).code, run("validate").code) == (0, 0)
    run_id = ask(project, run)
    missing = run("validate")
    assert missing.code == 1
    assert (
        f"  - the look {NAME} (run {run_id}) is in no review; record it with: suite look {SET} C2 {run_id}\n"
        in missing.out
    )

    recorded = run("look", SET, "C2", run_id)
    assert (recorded.code, recorded.err) == (0, "")
    assert recorded.out == (
        f"claim_set: {SET}\nclaim: C2\nrun: {run_id}\nof: the whole statement, with its proof\n"
        "objections, open until each is answered in reviews.json:\n  - A part can be added without a gear.\n"
    )
    assert run("validate").code == 0
    assert "  C2: by hand; nothing to run; an open objection; " in run("status").out

    again = run("look", SET, "C2", run_id)
    assert (again.code, again.out) == (2, "")
    assert again.err == f"refused: the run '{run_id}' is already a review of C2\n"


def test_a_recorded_look_counts_until_the_statement_is_worded_anew(project: Project, run: Run) -> None:
    project.reply(FINDS_NOTHING)
    run("check", SET)
    run_id = ask(project, run)
    recorded = run("look", SET, "C2", run_id, "--json").json
    assert (recorded["claim"], recorded["run"]) == ("C2", run_id)
    assert "  C2: by hand; nothing to run; attacked, nothing open; " in run("status").out

    reword(project, "C2", "Every widget of size n has at most n + 1 gears.")
    after = run("status").out
    assert "  C2: by hand; nothing to run; looked at in an earlier wording only; " in after
    assert "    looks at an earlier wording, which count for nothing now: 1\n" in after
    assert "      looks at an earlier wording, which count for nothing now: 1\n" in run("show", SET, "C2").out
    assert run("validate").code == 0
