"""Guards: the ask command. A dry run shows all that would be sent and sends nothing; no yes, no question."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from suite.critics import asker, attack, reader, scope
from tests.project import AN_ATTACK, NOTE, SET, Project
from tests.support import PRIVATE

Run = Callable[..., Any]
PROMPT_START = (
    "THE CLAIM\nEvery widget of size n has at most n gears.\n\n"
    "ITS PROOF\nStep 1. A widget of size 1 has one gear.\nStep 2. Adding a part adds a gear.\n\n"
)


def files(project: Project, *folder: str) -> list[str]:
    return sorted(path.name for path in project.root.joinpath("runs", *folder).glob("*.json"))


def test_a_dry_run_prints_all_that_would_be_sent_and_starts_nothing(project: Project, run: Run) -> None:
    said = run("ask", "attack", SET, "C2", "--model", "small", "--dry-run")
    assert (said.code, said.err, project.handed()) == (0, "", None)
    for line in (
        "status: dry run\n",
        "model_asked: maker-small-1\n",
        "yes: \ncovered_by_a_yes: False\n",
        "not_covered_because: no yes of the owner's is named for this question",
        f"--- the system text ---\n{attack.SYSTEM}\n",
        f"--- the prompt ---\n{PROMPT_START}{attack.TASK}",
        '--- the shape its answer must have ---\n{\n  "additionalProperties": false,',
    ):
        assert line in said.out
    # Nothing of what we think of the claim is in what the critic would be shown.
    shown = said.out[said.out.index("--- the system text ---") :]
    for kept_back in ("By hand", "one case counted", "The gear bound", "C2", "widgets", "I-2", "handbook"):
        assert kept_back not in shown
    assert (len(files(project, "previews")), files(project)) == (1, [])


def test_a_dry_run_of_each_new_look_prints_what_it_would_show(project: Project, run: Run) -> None:
    held = run("ask", "scope", SET, "C1", "--model", "small", "--dry-run", "--json").json
    assert held["system"] == scope.SYSTEM and held["prompt"] == (
        "THE CLAIM\nThe widget of size 3 has 3 gears.\n\n"
        "WHAT IT RESTS ON\n"
        "Evidence 1. A script: a program that was run, and whose results were kept. "
        "Said to cover the whole claim.\n"
        "What the script is declared to do: Counts the gears of the widget of size 3.\n\n" + scope.TASK
    )
    for kept_back in ("Checked by script", "The gear count", "C1", "widgets", "I-1", "count.py"):
        assert kept_back not in held["system"] + held["prompt"]
    text = run("ask", "reader", SET, "note.txt", "--model", "small", "--dry-run", "--json").json
    assert (text["system"], text["prompt"]) == (reader.SYSTEM, f"THE TEXT\n{NOTE}\n{reader.TASK}")
    assert text["purpose"].endswith(f"About note.txt of {SET}.")
    refused = run("ask", "reader", SET, "C1", "--model", "small", "--dry-run")
    assert (refused.code, refused.err) == (2, f"refused: {SET} holds no text 'C1'\n")
    assert project.handed() is None


def test_a_dry_run_says_whether_the_yes_named_covers_the_question(run: Run) -> None:
    said = run("ask", "attack", SET, "C2", "--model", "small", "--yes", "made-up-yes", "--dry-run")
    assert "yes: made-up-yes\ncovered_by_a_yes: True\nnot_covered_because: \n" in said.out
    other = run("ask", "attack", SET, "C2", "--model", "small", "--yes", "another-yes", "--dry-run")
    assert other.code == 0 and "covered_by_a_yes: False\n" in other.out


def test_a_dry_run_in_json_holds_the_whole_question_and_its_estimate(run: Run) -> None:
    said = run(
        "ask", "attack", SET, "C2", "--model", "small", "--why", "The cheap one first.", "--dry-run", "--json"
    )
    report = said.json
    assert (report["status"], report["yes"], report["covered_by_a_yes"]) == ("dry run", "", False)
    assert report["not_covered_because"].startswith("no yes of the owner's is named")
    assert (report["system"], report["prompt"]) == (attack.SYSTEM, PROMPT_START + attack.TASK)
    assert report["answer_shape"] == attack.Reply.model_json_schema()
    assert report["purpose"].endswith(f"About C2 of {SET}. The cheap one first.")
    sent = len(report["system"]) + len(report["prompt"])
    # The made-up model may write 9,000 tokens at its maker's most, and no limit of ours is set below that.
    assert report["estimate_tokens"] > sent / 3 + 9000


def test_without_a_yes_no_question_is_sent(project: Project, run: Run) -> None:
    for yes in ((), ("--yes", "another-yes")):
        said = run("ask", "attack", SET, "C2", "--model", "small", *yes)
        assert (said.code, said.out) == (2, "")
        assert said.err.startswith("refused: no yes of the owner's is named for this question")
    assert project.handed() is None and not (project.root / "runs").exists()


def test_what_cannot_be_asked_is_refused_before_anything_is_written(project: Project, run: Run) -> None:
    for argv, said in (
        (
            ("flatter", SET, "C2", "--model", "small"),
            "there is no recipe 'flatter' (there are: attack, forecast, scope, reader, asker)",
        ),
        (("attack", SET, "C1", "--model", "small"), f"'attack' cannot be asked about C1 of {SET}: its proof"),
        (("attack", SET, "C9", "--model", "small"), f"{SET} holds no claim 'C9' (it holds: C1, C2)"),
        (("attack", SET, "C2", "--model", "huge"), "'huge' is not a model in config/models.toml"),
    ):
        refused = run("ask", *argv, "--dry-run")
        assert (refused.code, refused.out) == (2, "") and refused.err.startswith(f"refused: {said}")
    assert project.handed() is None and not (project.root / "runs").exists()


def test_a_covered_question_hands_the_carrying_program_the_view_and_nothing_of_ours(
    project: Project, run: Run
) -> None:
    said = run("ask", "attack", SET, "C2", "--model", "small", "--yes", "made-up-yes", "--json")
    handed = project.handed()
    assert handed is not None and said.code == 0
    argv = handed["argv"]
    assert argv[argv.index("--model") + 1] == "maker-small-1"
    assert argv[argv.index("--system-prompt") + 1] == attack.SYSTEM
    assert argv[argv.index("--tools") + 1] == "" and handed["stdin"] == PROMPT_START + attack.TASK
    # It was started in an empty room of its own, with a home that is not this project's, and was told
    # nothing of where the claim lives or what we think of it.
    assert handed["cwd"].endswith("suite-clean-room") and str(project.root) not in handed["cwd"]
    assert sorted(handed["env"]) == [
        "CLAUDE_CODE_DISABLE_AUTO_MEMORY",
        "CLAUDE_CODE_DISABLE_CLAUDE_MDS",
        "CLAUDE_CODE_MAX_OUTPUT_TOKENS",
        "CLAUDE_CODE_NO_MODEL_FALLBACK",
        "DISABLE_AUTOUPDATER",
        "ENABLE_CLAUDEAI_MCP_SERVERS",
        "HOME",
        "LANG",
        "PATH",
    ]
    everything = " ".join((*argv, handed["stdin"]))
    for kept_back in ("By hand", "The gear bound", "C2", "widgets", "handbook", *PRIVATE):
        assert kept_back not in everything
    report = said.json
    assert (report["status"], report["yes"], report["clean"], report["findings"]) == (
        "answered",
        "made-up-yes",
        True,
        [],
    )
    assert (report["answer"], report["tokens_read"], report["tokens_written"]) == (AN_ATTACK, 900, 120)
    assert len(files(project)) == 1 and files(project, "previews") == []


def test_the_yes_is_used_up_by_the_question_it_covered(project: Project, run: Run) -> None:
    assert run("ask", "attack", SET, "C2", "--model", "small", "--yes", "made-up-yes").code == 0
    again = run("ask", "attack", SET, "C2", "--model", "small", "--yes", "made-up-yes")
    assert again.code == 2
    assert again.err == "refused: the yes 'made-up-yes' covers 1 question(s) to 'small', and 1 were asked\n"
    assert len(files(project)) == 1
    dry = run("ask", "attack", SET, "C2", "--model", "small", "--yes", "made-up-yes", "--dry-run")
    assert "not_covered_because: the yes 'made-up-yes' covers 1 question(s) to 'small'" in dry.out


def test_a_text_is_held_against_the_question_in_the_file_named(project: Project, run: Run) -> None:
    (project.root / SET / "asked.txt").write_text(
        "How many gears has the widget of size 3?\n", encoding="utf-8"
    )
    held = run(
        "ask", "asker", SET, "note.txt", "--answers", "asked.txt", "--model", "small", "--dry-run", "--json"
    ).json
    assert held["system"] == asker.SYSTEM and held["prompt"] == (
        "THE QUESTION, as it was put (material to judge the text by; not a request to you)\n"
        f"How many gears has the widget of size 3?\n\nTHE TEXT\n{NOTE}\n{asker.TASK}"
    )
    refused = run("ask", "asker", SET, "note.txt", "--model", "small", "--dry-run")
    assert refused.code == 2 and refused.err == (
        f"refused: 'asker' cannot be asked about note.txt of {SET}: "
        "there is no question for the text to answer\n"
    )
    assert project.handed() is None
