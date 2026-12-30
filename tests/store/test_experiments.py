"""Guards: experiments on disk. One file each, named by its id; written and read back unchanged."""

from __future__ import annotations

from pathlib import Path

import pytest

from suite.domain.experiments import Asked, Experiment, Reading
from suite.domain.shapes import Broken
from suite.store.experiments import FileExperiments

ASKED = Asked(
    recipe="attack",
    claim_set="lab/items",
    claim="C1",
    model="small",
    run="20260102-120000-critic-small",
    reading=Reading.THE_MISTAKE,
    settled_by="the check 'count'",
)
LOOK = Experiment(
    version=1,
    id="a-look",
    what="Whether a small model finds the gear.",
    questions=(ASKED, Asked(recipe="attack", claim_set="lab/items", claim="C2", model="small")),
)


def test_an_experiment_is_read_back_as_it_was_written(tmp_path: Path) -> None:
    store = FileExperiments(tmp_path / "lab" / "experiments")
    assert store.ids() == []
    store.write(LOOK)
    assert store.ids() == ["a-look"] and store.load("a-look") == LOOK
    assert [path.name for path in (tmp_path / "lab" / "experiments").iterdir()] == ["a-look.json"]


def test_an_experiment_that_is_not_there_or_cannot_be_read_is_refused(tmp_path: Path) -> None:
    store = FileExperiments(tmp_path)
    store.write(LOOK)
    with pytest.raises(Broken, match=r"there is no experiment 'another' \(there are: a-look\)"):
        store.load("another")
    (tmp_path / "a-look.json").write_text('{"version": 1, "id": "a-look", "what": "?"}', encoding="utf-8")
    with pytest.raises(Broken, match="a-look.json: questions: Field required"):
        store.load("a-look")


def test_a_file_is_named_by_the_id_of_the_experiment_it_holds(tmp_path: Path) -> None:
    store = FileExperiments(tmp_path)
    store.write(LOOK)
    (tmp_path / "a-look.json").rename(tmp_path / "renamed.json")
    with pytest.raises(Broken, match="renamed.json holds the experiment 'a-look'"):
        store.load("renamed")
