"""Guards: `suite ideas`. It lists the ideas by where each stands, and writes one change at a time or none."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import pytest

from suite.domain.ideas import Where
from tests.project import SET, Project
from tests.support import A_REASON
from tests.views.test_ideas import wider

Run = Callable[..., Any]


@pytest.fixture
def held(project: Project) -> Project:
    """The made-up project with six ideas: three to work on (one below the line), two in a text, one aside."""
    project.store.write_ideas(SET, wider(below=1))
    return project


def stands(project: Project) -> dict[str, tuple[str, int | None]]:
    record = project.store.load(SET).ideas
    assert record is not None
    return {one.id: (one.stands.where.value, one.stands.rank) for one in record.ideas}


def test_the_ideas_are_listed_by_where_each_stands_and_nothing_is_written(held: Project, run: Run) -> None:
    path = held.folder / "ideas.json"
    before = path.read_text(encoding="utf-8")
    ran = run("ideas", SET)
    assert ran.code == 0
    assert ran.out.splitlines()[:4] == ["ideas: 6", "candidates: 4", "below the line: 1", "set aside: 1"]
    assert "  - 5. I-5 Idea 5 (below the line)" in ran.out and f"  - I-6 Idea 6 ({A_REASON})" in ran.out
    whole = run("ideas", SET, "--json")
    assert whole.code == 0 and [one["id"] for one in whole.json["ideas"]] == [f"I-{n}" for n in range(1, 7)]
    assert path.read_text(encoding="utf-8") == before


@pytest.mark.parametrize(
    ("change", "then"),
    [
        (("I-4", "--above", "I-3"), {"I-4": ("candidate", 3), "I-3": ("candidate", 4)}),
        (("I-3", "--beneath", "I-4"), {"I-4": ("candidate", 3), "I-3": ("candidate", 4)}),
        (("I-5", "--candidate"), {"I-5": ("candidate", 5)}),
        (
            ("I-4", "--below", "--why", "It waits on I-3."),
            {"I-4": ("below the line", 4), "I-5": ("below the line", 5)},
        ),
        (
            ("I-6", "--candidate", "--why", "A new way in."),
            {"I-6": ("candidate", 5), "I-5": ("below the line", 6)},
        ),
        (("I-3", "--aside", "--reason", A_REASON, "--why", "It led nowhere."), {"I-3": ("set aside", None)}),
        (
            (
                "I-3",
                "--aside",
                "--add-reason",
                "Stopped by the owner",
                "--reason",
                "Stopped by the owner",
                "--why",
                "Set aside on the owner's word.",
            ),
            {"I-3": ("set aside", None), "I-4": ("candidate", 3)},
        ),
    ],
)
def test_one_change_is_carried_out_in_the_record_and_the_rest_stands_as_it_did(
    held: Project, run: Run, change: tuple[str, ...], then: dict[str, tuple[str, int | None]]
) -> None:
    before = stands(held)
    ran = run("ideas", SET, *change)
    assert (ran.code, ran.err) == (0, "")
    after = stands(held)
    assert {name: after[name] for name in then} == then
    # The ranks are still 1, 2, 3 and so on, and an idea the change did not name keeps where it stands.
    ranks = sorted(rank for _, rank in after.values() if rank is not None)
    assert ranks == list(range(1, len(ranks) + 1))
    assert {name: where for name, (where, _) in after.items() if name not in then} == {
        name: where for name, (where, _) in before.items() if name not in then
    }
    assert f"ideas: {len(after)}" in ran.out


def test_what_claude_writes_as_the_why_is_kept_with_the_idea(held: Project, run: Run) -> None:
    run("ideas", SET, "I-3", "--aside", "--reason", A_REASON, "--why", "The count does not close.")
    record = held.store.load(SET).ideas
    assert record is not None
    aside = next(one for one in record.ideas if one.id == "I-3")
    assert (aside.stands.where, aside.stands.reason, aside.stands.why) == (
        Where.ASIDE,
        A_REASON,
        "The count does not close.",
    )


@pytest.mark.parametrize(
    ("asked", "says"),
    [
        (("I-4", "--above", "I-3", "--candidate"), "name one idea and one change"),
        (("--candidate",), "name one idea and one change"),
        (("I-4",), "name one idea and one change"),
        (("--add-reason", "Out of fashion"), "name one idea and one change"),
        (("I-9", "--candidate"), "I-9"),
        (("I-4", "--above", "I-9"), "I-9"),
        (("I-4", "--above", "I-4"), "one other idea"),
        (("I-3", "--candidate"), "I-3 is a candidate already"),
        (("I-5", "--below"), "I-5"),
        (("I-6", "--aside", "--reason", A_REASON, "--why", "Again."), "I-6"),
        (("I-3", "--aside", "--reason", "Out of fashion", "--why", "No."), "Out of fashion"),
        (("I-3", "--aside", "--reason", A_REASON), "why"),
        (("I-1", "--above", "I-6"), "I-6"),
    ],
)
def test_a_change_that_does_not_fit_the_record_is_refused_and_nothing_is_written(
    held: Project, run: Run, asked: tuple[str, ...], says: str
) -> None:
    path = held.folder / "ideas.json"
    before = path.read_text(encoding="utf-8")
    ran = run("ideas", SET, *asked)
    assert ran.code == 2 and ran.err.startswith("refused: ") and says in ran.err
    assert ran.out == "" and path.read_text(encoding="utf-8") == before


def test_an_opening_without_a_record_of_ideas_is_told_so(held: Project, run: Run) -> None:
    (held.folder / "ideas.json").unlink()
    ran = run("ideas", SET)
    assert (ran.code, ran.out) == (2, "") and "has no record of ideas" in ran.err
