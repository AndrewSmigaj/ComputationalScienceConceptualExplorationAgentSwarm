"""Guards: `suite desk`. Claude reads what was sent or stopped, and answers; it cannot speak for the owner."""

from __future__ import annotations

import argparse
from collections.abc import Callable

import pytest

from suite import cli
from suite.app import Suite
from suite.domain.desk import Kind
from suite.services.desk import OwnersDesk
from tests.cli.conftest import Ran
from tests.project import Project
from tests.support import a_press


def the_owner(project: Project) -> OwnersDesk:
    """The owner's side of the same desk, as a page would be handed it."""
    return Suite(project.root, project.home).owners_desk


def test_an_empty_desk_says_so(run: Callable[..., Ran]) -> None:
    ran = run("desk")

    assert ran.code == 0
    assert "the owner last wrote to you: no message is recorded" in ran.out
    assert "stops that hold: none" in ran.out
    assert "kept by the owner and not sent: 0 (not shown to you)" in ran.out


def test_claude_reads_what_was_sent_or_stopped(project: Project, run: Callable[..., Ran]) -> None:
    owner = the_owner(project)
    owner.keep(a_press(note="Between us: the pale one."))
    owner.send()
    owner.keep(a_press(Kind.STOP))
    owner.keep(a_press(Kind.NOTE, note="Still thinking about this."))

    first = run("desk")

    assert first.code == 0
    assert 'd-1 NEW · answer · Which colour?: Blue · their words: "Between us: the pale one."' in first.out
    assert "d-2 NEW · stop · the post of the note on widgets: My yes is taken back" in first.out
    assert "kept by the owner and not sent: 1 (not shown to you)" in first.out
    # What the owner has not sent is theirs alone.
    assert "Still thinking" not in first.out
    assert "NEW" not in run("desk").out  # shown once, it is picked up

    entries = run("desk", "--json").json["entries"]
    assert [(entry["id"], entry["stands"], entry["holds"]) for entry in entries] == [
        ("d-1", "picked up", False),
        ("d-2", "picked up", True),
    ]


def test_claude_answers_an_entry(project: Project, run: Callable[..., Ran]) -> None:
    owner = the_owner(project)
    owner.keep(a_press())
    owner.send()
    run("desk")

    ran = run("desk", "--answer", "d-1", "--says", "Done: it is blue now.")

    assert (ran.code, ran.err) == (0, "")
    assert "your answer: Done: it is blue now." in run("desk").out
    (shown,) = owner.sheet().shown
    assert shown.entry.reply is not None and shown.entry.reply.says == "Done: it is blue now."


def test_what_cannot_be_done_is_refused(project: Project, run: Callable[..., Ran]) -> None:
    the_owner(project).keep(a_press())

    assert (
        run("desk", "--answer", "d-9", "--says", "Done.").err
        == "refused: there is no entry d-9 on the desk\n"
    )
    # An entry the owner has not sent cannot be answered, and the refusal says nothing of it.
    unsent = run("desk", "--answer", "d-1", "--says", "Done.")
    assert (unsent.code, unsent.err) == (2, "refused: d-1 has not been picked up: read the desk first\n")
    assert run("desk", "--answer", "d-1").code == 2
    assert run("desk", "--says", "Done.").code == 2


def test_the_command_line_has_no_way_to_give_the_owner_s_word() -> None:
    (commands,) = (
        action for action in cli.parser()._actions if isinstance(action, argparse._SubParsersAction)
    )
    options = {option for action in commands.choices["desk"]._actions for option in action.option_strings}

    assert options == {"-h", "--help", "--answer", "--says", "--json"}


def test_a_desk_inside_the_project_is_refused(project: Project, capsys: pytest.CaptureFixture[str]) -> None:
    code = cli.main(["desk"], Suite(project.root, project.root / "kept-here"))

    assert code == 2
    assert "the desk may not be kept inside the project's folder" in capsys.readouterr().err
    assert not (project.root / "kept-here").exists()
