"""Guards: the experiment command. One question a call, through the door; the scores and a scoreboard."""

from __future__ import annotations

import json
from collections.abc import Callable
from typing import Any

from suite.critics import attack
from suite.domain.experiments import Asked, Experiment, Reading
from suite.domain.keys import Entry
from tests.project import LOOK, SET, Project
from tests.support import a_key, a_planted

Run = Callable[..., Any]
BOUND = Asked(recipe="attack", claim_set=SET, claim="C2", model="small")
NAME = f"'attack' on C2 of {SET} by 'small'"


def stored(project: Project) -> Experiment:
    path = project.root / "critic-lab" / "experiments" / f"{LOOK}.json"
    return Experiment.model_validate_json(path.read_text(encoding="utf-8"))


def test_before_anything_is_asked_it_lists_the_questions_and_an_empty_scoreboard(
    project: Project, run: Run
) -> None:
    project.experiment(BOUND)
    said = run("experiment", LOOK)
    assert (said.code, said.err) == (0, "")
    assert said.out == (
        f"{LOOK}: Whether a critic finds the gear.\n"
        "0 of 1 questions asked\n"
        f"  1. {NAME}: not asked\n"
        "scoreboard, by recipe and model: nothing asked yet\n"
        "problems: none\n"
    )


def test_a_dry_run_of_the_next_question_shows_it_and_sends_and_writes_nothing(
    project: Project, run: Run
) -> None:
    path = project.experiment(BOUND)
    before = path.read_text(encoding="utf-8")
    said = run("experiment", LOOK, "--ask-next", "--dry-run")
    assert (said.code, project.handed()) == (0, None)
    assert f"--- the system text ---\n{attack.SYSTEM}\n" in said.out
    assert "Step 2. Adding a part adds a gear." in said.out and "covered_by_a_yes: False" in said.out
    assert path.read_text(encoding="utf-8") == before and not list(project.root.glob("runs/*.json"))


def test_without_a_yes_the_next_question_is_not_sent(project: Project, run: Run) -> None:
    project.experiment(BOUND)
    said = run("experiment", LOOK, "--ask-next")
    assert (said.code, said.out) == (2, "")
    assert said.err.startswith("refused: no yes of the owner's is named for this question")
    assert project.handed() is None and stored(project).next == BOUND


def test_the_next_question_is_asked_once_and_its_answer_is_scored_from_the_records(
    project: Project, run: Run
) -> None:
    project.experiment(BOUND)
    asked = run("experiment", LOOK, "--ask-next", "--yes", "made-up-yes", "--json")
    handed = project.handed()
    assert asked.code == 0 and handed is not None and "THE CLAIM\nEvery widget" in handed["stdin"]
    run_id = asked.json["run"]
    assert stored(project).questions[0].run == run_id and asked.json["status"] == "answered"

    # No key speaks of the claim, so there is nothing to hold the objection against.
    said = run("experiment", LOOK)
    assert said.code == 0
    assert f"1 of 1 questions asked\n  1. {NAME}: not scored\n" in said.out
    # How long the answer took is printed too; it is the one thing here that differs from run to run.
    assert "     it objects at step 2; 900 tokens read, 120 written, " in said.out
    assert f" s; {run_id}\n" in said.out
    assert "  attack, small: 1 asked. not scored: 1. 1,020 tokens (900 read, 120 written), " in said.out

    # With a key, the objection waits to be read against it; once read, it counts.
    planted = Entry(item="C2", drawn_from="a made-up claim", planted=a_planted(steps=(2,)))
    project.key(a_key(planted, to=SET))
    assert f"1. {NAME}: to be read\n" in run("experiment", LOOK).out
    settled = {"reading": Reading.THE_MISTAKE, "settled_by": "the check 'count'"}
    project.experiment(stored(project).questions[0].model_copy(update=settled))
    said = run("experiment", LOOK)
    assert f"1. {NAME}: caught\n" in said.out
    assert "     read as: the planted mistake (the check 'count')\n" in said.out
    assert "  attack, small: 1 asked (1 with a planted mistake, 0 sound). caught: 1. 1,020 " in said.out

    again = run("experiment", LOOK, "--ask-next", "--yes", "made-up-yes")
    assert (again.code, again.err) == (
        2,
        f"refused: every question of the experiment '{LOOK}' has been asked\n",
    )


def test_in_json_it_gives_each_score_and_the_scoreboard(project: Project, run: Run) -> None:
    project.experiment(BOUND)
    run("experiment", LOOK, "--ask-next", "--yes", "made-up-yes")
    report = run("experiment", LOOK, "--json").json
    assert (report["experiment"], report["problems"]) == (LOOK, [])
    (score,) = report["questions"]
    assert (score["outcome"], score["read"], score["written"]) == ("not scored", 900, 120)
    assert score["said"] == {"objects": True, "step": 2, "text": "A part can be added without a gear."}
    (line,) = report["scoreboard"]
    assert (line["recipe"], line["model"], line["asked"]) == ("attack", "small", 1)
    assert line["outcomes"] == {"not scored": 1}


def test_an_experiment_whose_records_do_not_fit_ends_with_one_and_says_what(
    project: Project, run: Run
) -> None:
    project.experiment(BOUND, BOUND.model_copy(update={"model": "huge"}))
    said = run("experiment", LOOK)
    assert said.code == 1
    assert f"problems:\n  - 'attack' on C2 of {SET} by 'huge': 'huge' is not a model in config" in said.out
    assert run("experiment", LOOK, "--json").json["problems"] != []


def test_an_experiment_that_is_not_there_or_cannot_be_read_is_refused(project: Project, run: Run) -> None:
    path = project.experiment(BOUND)
    missing = run("experiment", "another")
    assert (missing.code, missing.out) == (2, "")
    assert missing.err == f"refused: there is no experiment 'another' (there are: {LOOK})\n"
    path.write_text(json.dumps({"version": 1, "id": LOOK}), encoding="utf-8")
    assert run("experiment", LOOK).err.startswith(f"refused: {LOOK}.json: what: Field required")
    assert project.handed() is None
