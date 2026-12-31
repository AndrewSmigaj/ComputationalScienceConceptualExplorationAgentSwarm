"""Guards: status and show. Each claim's four answers beside the typed label; a changed file shows stale."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from tests.project import OBJECTED, SET, Project

Run = Callable[..., Any]


def test_status_gives_each_claim_its_four_answers_beside_what_is_typed_by_hand(run: Run) -> None:
    said = run("status")
    assert (said.code, said.err) == (0, "")
    assert said.out == (
        f"{SET}: 2 claims; 1 differs from what is typed by hand\n"
        "  C1: checked; never run; untested; not looked\n"
        "    support: script for the whole statement\n"
        "    checks: count: never run\n"
        "    typed by hand: Checked by script\n"
        "  C2: by hand; nothing to run; untested; not found in the sources opened\n"
        "    support: by hand for the whole statement\n"
        "    typed by hand: By hand; one case counted\n"
        "    differs: idea I-2 is typed 'checked'; the evidence recorded for C2 comes to 'by hand'\n"
    )


def test_a_changed_file_shows_as_stale_until_the_stale_checks_are_run(project: Project, run: Run) -> None:
    def freshness() -> str:
        return str(run("status", "--json").json["claim_sets"][SET][0]["freshness"])

    assert freshness() == "never run"
    assert run("check", SET, "--stale").code == 0 and freshness() == "fresh"
    project.change_the_script()
    assert freshness() == "stale"
    assert "  C1: checked; stale; untested; not looked\n" in run("status").out
    assert "    checks: count: pass, stale\n" in run("status").out
    assert run("check", SET, "--stale").code == 0 and freshness() == "fresh"


def test_status_in_json_is_every_claims_status_as_it_is_worked_out(run: Run) -> None:
    counted, bounded = run("status", SET, "--json").json["claim_sets"][SET]
    assert counted == {
        "claim": "C1",
        "label": "Checked by script",
        "support": "script for the whole statement",
        "in_a_word": "checked",
        "freshness": "never run",
        "checks": {"count": "never run"},
        "attack": "untested",
        "objections": [],
        "earlier_looks": 0,
        "known": "not looked",
        "differs": [],
    }
    assert (bounded["in_a_word"], bounded["freshness"]) == ("by hand", "nothing to run")
    assert bounded["differs"] == [
        "idea I-2 is typed 'checked'; the evidence recorded for C2 comes to 'by hand'"
    ]


def test_an_objection_shows_against_its_claim(project: Project, run: Run) -> None:
    project.review(OBJECTED)
    said = run("status")
    assert "  C2: by hand; nothing to run; an open objection; not found in the sources opened\n" in said.out
    objection = "open: step 2: A part can be added without a gear. (critic, 20260102-120000-critic-small)"
    assert f"    objection, {objection}\n" in said.out
    assert f"      - {objection}\n" in run("show", SET, "C2").out


def test_a_claim_set_without_claims_and_one_that_is_not_there(project: Project, run: Run) -> None:
    (project.root / "tasks" / "bare").mkdir()
    assert "tasks/bare: no claims\n" in run("status").out
    nowhere = run("status", "tasks/nowhere")
    assert (nowhere.code, nowhere.out, nowhere.err) == (
        2,
        "",
        "refused: there is no claim set 'tasks/nowhere'\n",
    )


def test_show_gives_one_claim_with_what_it_rests_on_and_how_it_stands(run: Run) -> None:
    run("check", SET)
    counted = run("show", SET, "C1")
    assert counted.code == 0 and counted.out.startswith(f"{SET} C1: The gear count\n")
    for line in (
        "  statement: The widget of size 3 has 3 gears.\n",
        "  written down in: log.md, under 'The gear count'\n",
        "  typed by hand: Checked by script\n",
        "  from the ideas: I-1\n",
        "  proof: not written as numbered steps\n",
        "    - script, the whole statement (the check 'count')\n",
        "    support: script for the whole statement (in a word: checked)\n",
        "    freshness: fresh\n      count: pass (20",
        "    attack: untested\n    known: not looked\n",
    ):
        assert line in counted.out
    bounded = run("show", SET, "C2").out
    assert "  proof:\n    1. A widget of size 1 has one gear.\n    2. Adding a part adds a gear.\n" in bounded
    assert "    - by hand, the whole statement\n" in bounded
    assert "  looked for, and not found, in: the handbook of mechanisms\n" in bounded
    assert "    freshness: nothing to run\n    attack: untested\n" in bounded
    assert "    differs: idea I-2 is typed 'checked'" in bounded


def test_show_in_json_holds_the_claim_its_status_and_its_checks(run: Run) -> None:
    shown = run("show", SET, "C1", "--json").json
    assert (shown["claim_set"], shown["claim"]["id"], shown["claim"]["title"]) == (
        SET,
        "C1",
        "The gear count",
    )
    assert shown["trust"]["in_a_word"] == "checked"
    assert [(one["check"], one["stands"]) for one in shown["checks"]] == [("count", "never run")]


def test_show_refuses_a_claim_that_is_not_there_and_says_which_are(run: Run) -> None:
    said = run("show", SET, "C9")
    assert (said.code, said.out) == (2, "")
    assert said.err == f"refused: {SET} holds no claim 'C9' (it holds: C1, C2)\n"
