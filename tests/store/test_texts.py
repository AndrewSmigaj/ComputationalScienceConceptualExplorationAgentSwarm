"""Guards: a text's record on disk. Read back as written, from the folder of its name; the real ones load."""

from __future__ import annotations

from pathlib import Path

import pytest

from suite.domain.claimsets import problems
from suite.domain.shapes import Broken
from suite.domain.texts import cut, exact, mark_of
from suite.store.claimsets import FileClaimSets
from tests.project import SET, a_project
from tests.texts import FILE, NAME, WORDS, a_text, on_disk

PROJECT = Path(__file__).resolve().parents[2]
REAL = "tasks/475edf736ec8"


def test_a_texts_record_is_read_back_as_it_was_written(tmp_path: Path) -> None:
    project = a_project(tmp_path)
    before = project.store.load(SET)
    assert before.texts == ()
    text = on_disk(project)
    project.store.write_text(SET, a_text(name="draft", set_aside="never approved"))
    loaded = project.store.load(SET)
    assert [one.name for one in loaded.texts] == [NAME, "draft"]  # in the order of their names
    assert loaded.text(NAME) == text and problems(loaded) == problems(before)
    assert project.store.text(SET, FILE) == WORDS + "\n"


def test_a_record_in_a_folder_of_another_name_and_a_broken_one_are_refused_by_name(tmp_path: Path) -> None:
    project = a_project(tmp_path)
    on_disk(project)
    record = project.folder / "hand-in" / NAME / "text.json"
    elsewhere = project.folder / "hand-in" / "other" / "text.json"
    elsewhere.parent.mkdir()
    elsewhere.write_text(record.read_text(encoding="utf-8"), encoding="utf-8")
    with pytest.raises(Broken, match=r"hand-in/other/text\.json"):
        project.store.load(SET)
    elsewhere.unlink()
    record.write_text(record.read_text(encoding="utf-8").replace('"version": 1', '"version": 7'), "utf-8")
    with pytest.raises(Broken, match=r"hand-in/answer/text\.json: version"):
        project.store.load(SET)


def test_a_text_that_names_what_its_folder_lacks_is_a_problem_of_the_claim_set(tmp_path: Path) -> None:
    project = a_project(tmp_path)
    before = problems(project.store.load(SET))
    text = on_disk(project)
    (project.folder / FILE).unlink()
    stray = text.sentences[1].model_copy(update={"claims": ("C9",)})
    project.store.write_text(SET, a_text(sentences=(text.sentences[0], stray, *text.sentences[2:])))
    assert problems(project.store.load(SET)) == (
        *before,
        "text answer: 'hand-in/answer/text.txt' is not in the folder",
        "text answer: sentence 1 names the claim 'C9', which is not there",
    )


def test_the_real_texts_load_and_writing_them_again_changes_no_byte(tmp_path: Path) -> None:
    real, copy = FileClaimSets(PROJECT, ("tasks",)), FileClaimSets(tmp_path, ("tasks",))
    texts = real.load(REAL).texts
    assert [(text.name, text.in_hand) for text in texts] == [
        ("draft-finding", False),
        ("trial-1", False),
        ("trial-2", True),
    ]
    for text in texts:
        copy.write_text(REAL, text)
        record = f"{REAL}/hand-in/{text.name}/text.json"
        assert (tmp_path / record).read_bytes() == (PROJECT / record).read_bytes()


def test_the_real_text_in_hand_is_cut_by_its_lines_and_its_yes_is_for_it_as_it_stands() -> None:
    real = FileClaimSets(PROJECT, ("tasks",))
    text = real.load(REAL).text("trial-2")
    words = exact(real.text(REAL, text.file) or "")
    assert "".join(piece.words for piece in cut(text, words)) == words
    assert len(words) <= text.limit == 2000
    assert text.yes is not None and text.yes.of == mark_of(words)
    assert text.says is not None and text.says.of == mark_of(words)
