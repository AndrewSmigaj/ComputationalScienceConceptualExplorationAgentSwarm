"""Guards: `suite text`. Claude asks whether a text may go, and writes down the question read and the post."""

from __future__ import annotations

from collections.abc import Callable

from suite.app import Suite
from suite.domain.desk import Kind
from suite.domain.texts import HOLD, on_the_desk
from tests.cli.conftest import Ran
from tests.project import SET, Project
from tests.support import a_press
from tests.texts import MARK, NAME, WORDS, a_text, on_disk


def test_with_no_text_recorded_it_says_so(run: Callable[..., Ran]) -> None:
    ran = run("text")
    assert (ran.code, ran.out.strip()) == (0, "no text is recorded")
    assert run("text", "--json").json == []
    refused = run("text", SET)
    assert refused.code == 2 and "has no text on its way out" in refused.err


def test_it_lists_every_text_and_says_of_one_why_it_may_not_go(
    project: Project, run: Callable[..., Ran]
) -> None:
    on_disk(project)
    project.store.write_text(SET, a_text(name="draft", set_aside="never approved"))

    listed = run("text")
    assert listed.code == 0
    assert f"{SET} {NAME}: approved, and not ready (8 of 10 conditions met)" in listed.out
    assert f"{SET} draft: set aside\n" in listed.out

    one = run("text", SET)  # the one on its way, when none is named
    assert one.code == 1  # it may not go
    assert "may it go now: no" in one.out and "conditions met: 8 of 10" in one.out
    # The check its counted sentence rests on was never run, and nobody has looked at the hub.
    assert "1. not met · sentence 1 says 'computed', and no statement it names is known so now" in one.out
    assert "9. waits for the hub" in one.out and "10. met" in one.out

    report = run("text", SET, NAME, "--json").json
    assert (report["text"], report["stands for the exact text"]) == (NAME, MARK)
    assert report["characters"] == len(WORDS)
    assert report["how it stands"] == "approved, and not ready"
    assert run("text", SET, "no-such-text").code == 2


def test_a_text_with_every_condition_met_may_go_and_the_command_ends_with_0(
    project: Project, run: Callable[..., Ran]
) -> None:
    on_disk(project, a_text(reread=None))
    assert run("check", SET).code == 0  # its one check is run and passes
    assert run("hub", "--found", "on").code == 0

    waiting = run("text", SET)
    assert waiting.code == 1
    assert "9. not met · the hub is back; the question is read again before anything goes" in waiting.out

    read = run("text", SET, "--question-read", "as-it-was")
    assert read.code == 0 and "may it go now: yes" in read.out and "conditions met: 10 of 10" in read.out
    assert run("text", SET).code == 0

    posted = run("text", SET, NAME, "--posted", "f-123")
    assert posted.code == 0 and "how it stands: posted" in posted.out
    assert project.store.load(SET).text(NAME).posted is not None
    assert run("text").out.strip() == f"{SET} {NAME}: posted"
    assert run("text", SET).code == 2  # none is on its way any more


def test_a_stop_of_the_owners_shows_and_the_text_may_not_go(
    project: Project, run: Callable[..., Ran]
) -> None:
    text = on_disk(project)
    owner = Suite(project.root, project.home).owners_desk
    about = on_the_desk(SET, text)
    held = owner.keep(
        a_press(Kind.STOP, about=about, what=about.model_copy(update={"id": HOLD}), note="Between us.")
    )

    ran = run("text", SET)
    assert ran.code == 1
    assert "how it stands: the yes is on hold" in ran.out and "10. waits for the owner" in ran.out
    assert (
        f"the owner's stop: {held.id} · The answer on gears · pressed " in ran.out and "in force" in ran.out
    )
    assert "Between us." not in ran.out  # their words are read on the desk, where reading is recorded

    owner.take_back(held.id)
    lifted = run("text", SET)
    assert "the yes stands again, and counts from the owner's next message" in lifted.out
    assert "lifted on the page" in lifted.out and "it holds until the owner writes to you" in lifted.out


def test_the_two_writes_are_one_at_a_time_and_name_their_claim_set(
    project: Project, run: Callable[..., Ran]
) -> None:
    on_disk(project)
    both = run("text", SET, "--question-read", "as-it-was", "--posted", "f-1")
    assert both.code == 2 and "two steps" in both.err
    nameless = run("text", "--posted", "f-1")
    assert nameless.code == 2 and "name the claim set" in nameless.err
    assert project.store.load(SET).text(NAME) == a_text()
