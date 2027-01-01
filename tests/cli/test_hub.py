"""Guards: the hub command. It says how the last look found the hub, writes down a look, and never looks."""

from __future__ import annotations

import json
from collections.abc import Callable
from datetime import datetime
from typing import Any

from tests.project import Project

Run = Callable[..., Any]


def test_before_any_look_it_says_that_nobody_has_looked(project: Project, run: Run) -> None:
    said = run("hub", "--json")
    assert (said.code, said.json) == (0, {"hub": "nobody has looked"})
    assert not (project.root / "hub").exists()


def test_a_look_is_written_down_with_the_time_of_the_clock(project: Project, run: Run) -> None:
    before = datetime.now().astimezone().replace(microsecond=0)
    said = run("hub", "--found", "off", "--json")
    assert said.code == 0
    assert said.json["hub"] == "switched off"
    assert said.json["looked"] == said.json["found so at each look since"]
    looked = datetime.fromisoformat(said.json["looked"])
    assert before <= looked <= datetime.now().astimezone()
    kept = json.loads((project.root / "hub" / "looks.json").read_text(encoding="utf-8"))
    assert kept == {"version": 1, "looks": [{"at": looked.isoformat(), "found": "switched off"}]}


def test_asking_how_the_hub_stands_writes_nothing(project: Project, run: Run) -> None:
    run("hub", "--found", "on")
    path = project.root / "hub" / "looks.json"
    before = path.read_text(encoding="utf-8")
    said = run("hub")
    assert said.code == 0 and "hub: on" in said.out
    assert path.read_text(encoding="utf-8") == before


def test_a_record_of_looks_that_cannot_be_read_is_refused(project: Project, run: Run) -> None:
    path = project.root / "hub" / "looks.json"
    path.parent.mkdir()
    path.write_text('{"version": 7}', encoding="utf-8")
    for command in (("hub",), ("hub", "--found", "on")):
        said = run(*command)
        assert said.code == 2
        assert "hub/looks.json: version" in said.err
    assert path.read_text(encoding="utf-8") == '{"version": 7}'
