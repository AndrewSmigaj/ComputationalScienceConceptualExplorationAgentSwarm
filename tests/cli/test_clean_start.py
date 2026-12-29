"""Guards: clean-start and clean-runs as commands. A start is judged, judged again unsent; records cleaned."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from suite.domain import cleanstart
from tests.project import Project

Run = Callable[..., Any]
# What a model started clean would say it was shown: our system text and its own message, no tool but the
# one the carrying program adds for a fixed answer shape.
ACCOUNT: dict[str, Any] = {
    "shown": [cleanstart.SYSTEM, cleanstart.THIS_MESSAGE],
    "tools": ["StructuredOutput"],
    "model": "Small 1",
    "knowledge_until": "2026-01",
    "sum": 42,
}


def test_a_dry_run_shows_the_estimate_and_starts_nothing(project: Project, run: Run) -> None:
    said = run("clean-start", "small", "--dry-run")
    assert (said.code, project.handed()) == (0, None)
    assert "status: dry run\nmodel_asked: maker-small-1\n" in said.out
    assert run("clean-start", "small", "--dry-run", "--json").json["estimate_tokens"] > 8000


def test_a_clean_start_is_judged_clean_and_ends_with_0(project: Project, run: Run) -> None:
    project.reply(ACCOUNT)
    report = run("clean-start", "small", "--yes", "made-up-probe-yes", "--json").json
    handed = project.handed()
    assert handed is not None and handed["stdin"] == cleanstart.PROMPT
    assert (report["status"], report["clean"], report["verdict"], report["findings"]) == (
        "answered",
        True,
        "clean",
        [],
    )
    assert (report["model_reported"], report["tokens_read"], report["fixed_shape_given"]) == (
        "maker-small-1",
        900,
        True,
    )


def test_a_start_the_models_account_does_not_confirm_ends_with_1(project: Project, run: Run) -> None:
    project.reply(
        ACCOUNT | {"tools": ["StructuredOutput", "Bash"], "shown": [*ACCOUNT["shown"], "Notes: be kind."]}
    )
    said = run("clean-start", "small", "--yes", "made-up-probe-yes")
    assert said.code == 1 and "clean: False\n" in said.out
    assert "verdict: clean by the run's own record; the model's account does not confirm it\n" in said.out
    assert "  - it says it was also shown (0% of it known): Notes: be kind.\n" in said.out
    assert "  - it says it could call: Bash\n" in said.out


def test_a_stored_answer_is_judged_again_and_nothing_is_sent(project: Project, run: Run) -> None:
    project.reply(ACCOUNT)
    first = run("clean-start", "small", "--yes", "made-up-probe-yes", "--json").json
    project.forget()
    again = run("clean-start", "--run", first["run"], "--json")
    assert (again.code, again.json, project.handed()) == (0, first, None)
    missing = run("clean-start", "--run", "no-such-run")
    assert (missing.code, missing.err) == (2, "refused: there is no record 'no-such-run' in runs/\n")


def test_without_a_model_or_without_a_yes_it_refuses(project: Project, run: Run) -> None:
    for argv in ((), ("small",), ("--yes", "made-up-probe-yes")):
        said = run("clean-start", *argv)
        assert (said.code, said.out) == (2, "")
        assert (
            said.err
            == "refused: give a model and --yes <id> to ask, or --run <id> to judge a stored answer\n"
        )
    wrong_yes = run("clean-start", "small", "--yes", "made-up-yes")
    assert wrong_yes.err == "refused: the yes 'made-up-yes' does not cover a probe's question\n"
    assert project.handed() is None


def test_stored_answers_are_cleaned_when_the_private_list_has_grown(project: Project, run: Run) -> None:
    project.reply(None, text="You were started by Robin Sample.")
    record = run("clean-start", "small", "--yes", "made-up-probe-yes", "--json").json["run"]
    stored = project.root / "runs" / f"{record}.json"
    assert "Robin Sample" in stored.read_text(encoding="utf-8")
    with (project.home / "private-strings.txt").open("a", encoding="utf-8") as private:
        private.write("Robin Sample\n")
    assert run("clean-runs").out == f"rewritten:\n  - {record}\n"
    assert "Robin Sample" not in stored.read_text(encoding="utf-8")
    assert run("clean-runs", "--json").json == {"rewritten": []}
