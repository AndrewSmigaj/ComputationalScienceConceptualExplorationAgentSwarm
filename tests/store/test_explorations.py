"""Guards: a run's record on disk. Read back as written, named by its number; run 1 against its real log."""

from __future__ import annotations

from pathlib import Path

import pytest

from suite.domain.claimsets import ClaimSet, problems
from suite.domain.explorations import FRAME_COLLISION, OPENING, Exploration, Link, Step, code_of
from suite.domain.shapes import Broken, written
from suite.store.claimsets import FileClaimSets
from suite.store.manual import FileManual
from tests import search
from tests.opening import on_disk
from tests.project import SET, Project, a_project
from tests.search import DRIFT, IN_HAND, SECTION, TOLD, a_run, going

PROJECT = Path(__file__).resolve().parents[2]
REAL = "tasks/475edf736ec8"


def of_search(held: ClaimSet) -> list[str]:
    """The problems of a claim set that are about its runs. The made-up project has one of its own: no
    check has run, so the table its text's number comes from is not there."""
    return [one for one in problems(held) if not one.startswith("sources ")]


@pytest.fixture
def project(tmp_path: Path) -> Project:
    made = a_project(tmp_path)
    on_disk(made)
    return made


def test_a_run_is_read_back_as_it_was_written_with_what_its_log_tells_of_each_step(project: Project) -> None:
    run = search.on_disk(project)
    held = project.store.load(SET)
    assert held.explorations == (run,) and held.told == {1: TOLD}
    assert of_search(held) == []
    path = project.folder / "exploration" / "run-1.json"
    assert path.read_text(encoding="utf-8") == written(run)
    # What is as its shape says by default is left out of the file: a step from the opening names no start.
    assert '"start"' not in written(a_run(steps=search.STEPS[:1])) and '"going"' not in written(run)


def test_an_opening_without_a_run_has_none_and_needs_none(project: Project) -> None:
    held = project.store.load(SET)
    assert held.explorations == () and held.told == {} and of_search(held) == []


def test_runs_are_read_in_the_order_of_their_numbers(project: Project) -> None:
    search.on_disk(project)
    for number in (10, 2):
        step = Step(n=1, start="I-4", chain=(Link(technique=DRIFT),))
        project.store.write_exploration(SET, Exploration(version=1, run=number, on=a_run().on, steps=(step,)))
    assert [run.run for run in project.store.load(SET).explorations] == [1, 2, 10]


def test_a_runs_file_is_named_by_its_number_and_a_broken_one_is_refused(project: Project) -> None:
    search.on_disk(project)
    folder = project.folder / "exploration"
    (folder / "run-2.json").write_text(written(a_run()), encoding="utf-8")
    with pytest.raises(
        Broken, match="exploration/run-2.json holds run 1; a run's file is named by its number"
    ):
        project.store.load(SET)
    (folder / "run-2.json").write_text('{"version": 1, "run": 2}', encoding="utf-8")
    with pytest.raises(Broken, match="exploration/run-2.json"):
        project.store.load(SET)


def test_only_a_record_directly_in_the_runs_folder_is_a_run(project: Project) -> None:
    search.on_disk(project)
    folder = project.folder / "exploration"
    (folder / "notes").mkdir()
    (folder / "notes" / "run-3.json").write_text("not a record", encoding="utf-8")
    (folder / "run-1.md").write_text("words about the run", encoding="utf-8")
    assert [run.run for run in project.store.load(SET).explorations] == [1]


def test_a_run_whose_log_does_not_tell_a_written_step_is_a_problem(project: Project) -> None:
    search.on_disk(project, going(IN_HAND).model_copy(update={"log": "log.md", "log_section": SECTION}))
    # Four steps are written and the log tells each; the fifth is in hand, and a log tells it when it ends.
    assert of_search(project.store.load(SET)) == []
    fifth = Step(n=5, start="I-4", chain=(Link(technique=DRIFT),))
    project.store.write_exploration(
        SET, a_run(steps=(*search.STEPS, fifth), log="log.md", log_section=SECTION)
    )
    assert of_search(project.store.load(SET)) == [
        "run 1, step 5: 'log.md' tells nothing of it under 'The steps'"
    ]
    project.store.write_exploration(SET, a_run(log="no-such-log.md", log_section=SECTION))
    held = project.store.load(SET)
    assert held.told == {} and of_search(held) == ["run 1: its log 'no-such-log.md' is not in the folder"]


def test_a_run_that_disagrees_with_the_record_of_ideas_is_a_problem_of_the_opening(project: Project) -> None:
    search.on_disk(project)
    first = search.STEPS[0].model_copy(update={"domains": ("weather",)})
    project.store.write_exploration(SET, a_run(steps=(first, *search.STEPS[1:])))
    assert of_search(project.store.load(SET)) == [
        "run 1, step 1: its domains are not those I-1 borrowed its pictures from"
    ]


# ---------- the real record of run 1, converted once from the opening's log ----------


@pytest.fixture(scope="module")
def real() -> tuple[ClaimSet, dict[str, str]]:
    held = FileClaimSets(PROJECT, ("tasks",)).load(REAL)
    manual = FileManual(PROJECT / "docs" / "conceptual_exploration_field_manual.md")
    return held, {one.code: one.name for one in manual.techniques()}


def test_run_1_holds_together_with_the_ideas_and_the_log_tells_every_step(
    real: tuple[ClaimSet, dict[str, str]],
) -> None:
    held, _ = real
    (run,) = held.explorations
    assert list(problems(held)) == []
    assert [step.n for step in run.steps] == sorted(held.told[1]) == list(range(1, 15))
    assert not run.going and run.others == ()


def test_run_1_says_of_each_step_what_the_log_says_where_it_started_and_what_it_made(
    real: tuple[ClaimSet, dict[str, str]],
) -> None:
    held, _ = real
    for step in held.explorations[0].steps:
        words = held.told[1][step.n]
        assert all(f"→ {idea}" in words for idea in step.made), step.n
        # A step that starts from an idea is told as going in with it; a step from the opening with none.
        assert (f"In: {step.start}" in words) if step.start != OPENING else ("In: R-" not in words), step.n


def test_run_1_writes_a_technique_as_the_runs_own_only_where_its_log_or_its_ideas_name_it(
    real: tuple[ClaimSet, dict[str, str]],
) -> None:
    held, names = real
    assert held.ideas is not None and len(names) == 26 and names[FRAME_COLLISION] == "Frame Collision"
    operators = {idea.id: {code_of(one) for one in idea.operators} for idea in held.ideas.ideas}
    readings, not_in_the_log = [], []
    for step in held.explorations[0].steps:
        told = held.told[1][step.n]
        recorded = set().union(*(operators[idea] for idea in step.made))
        for link in step.chain:
            assert link.technique in names, (step.n, link.technique)
            in_the_log = names[link.technique] in told
            # Written as the run's own: the log's line or the record of the idea names it. A reading of
            # Claude's: neither does, and it is never written in as if one did.
            assert link.written == (in_the_log or link.technique in recorded), (step.n, link.technique)
            if not link.written:
                readings.append((step.n, link.technique))
            elif not in_the_log:
                not_in_the_log.append((step.n, link.technique))
    assert readings == [(n, FRAME_COLLISION) for n in (1, 3, 5, 7, 10, 11, 12, 13)]
    # One technique the record of the idea names and the log's line does not. It is the record's, from the
    # day of the run, and no reading made later; it is listed here so that a second one is noticed.
    assert not_in_the_log == [(6, "CEO-L3-03")]
