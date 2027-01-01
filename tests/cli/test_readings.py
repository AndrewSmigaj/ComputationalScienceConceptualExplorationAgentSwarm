"""Guards: `suite readings`. It says of each plain-words line whether it still fits what it reads."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from suite.domain.checks import declaration
from suite.domain.claims import wording
from suite.domain.claimsets import ClaimSet
from suite.domain.readings import OfCheck, OfIdea, OfStatement, Readings
from suite.domain.shapes import written
from tests.project import BOUNDED, COUNT, COUNTED, IDEAS, SET, Project

Run = Callable[..., Any]
FIRST, SECOND = IDEAS.ideas
LINES = Readings(
    version=1,
    statements=(OfStatement(id="C1", of=COUNTED.wording, name="Three gears", says="Counted."),),
    checks=(OfCheck(id="count", of=declaration(COUNT), name="The gears, counted"),),
    ideas=(OfIdea(id="I-1", of=wording(FIRST.statement), name="Counting", says="Count them."),),
)


def test_without_lines_every_row_says_so_and_what_a_line_would_have_to_carry(run: Run) -> None:
    ran = run("readings", SET)
    assert ran.code == 1
    assert ran.out == (
        "tasks/widgets: 0 of 5 lines fit what they read\n"
        f"  statement C1: no line yet · now {COUNTED.wording}\n"
        f"  statement C2: no line yet · now {BOUNDED.wording}\n"
        f"  check count: no line yet · now {declaration(COUNT)}\n"
        f"  idea I-1: no line yet · now {wording(FIRST.statement)}\n"
        f"  idea I-2: no line yet · now {wording(SECOND.statement)}\n"
    )


def test_a_line_fits_until_what_it_reads_is_worded_anew(project: Project, run: Run) -> None:
    (project.folder / "readings.json").write_text(written(LINES), encoding="utf-8")
    rows = run("readings", SET, "--json").json["claim_sets"][SET]
    assert [(row["kind"], row["id"], row["fits"]) for row in rows] == [
        ("statement", "C1", "fits"),
        ("statement", "C2", "no line yet"),
        ("check", "count", "fits"),
        ("idea", "I-1", "fits"),
        ("idea", "I-2", "no line yet"),
    ]
    reworded = COUNTED.model_copy(update={"statement": "The widget of size 3 has exactly 3 gears."})
    project.store.write(ClaimSet(id=SET, claims=(reworded, BOUNDED), checks=(COUNT,)))
    ran = run("readings", SET)
    assert ran.code == 1 and "2 of 5 lines fit what they read" in ran.out
    assert f"  statement C1: written for an earlier wording · now {reworded.wording}\n" in ran.out
    # Nothing was written: the line is Claude's to bring in step, by hand.
    assert (project.folder / "readings.json").read_text(encoding="utf-8") == written(LINES)


def test_when_every_line_fits_it_ends_with_0(project: Project, run: Run) -> None:
    whole = LINES.model_copy(
        update={
            "statements": (*LINES.statements, OfStatement(id="C2", of=BOUNDED.wording, name="n", says="s")),
            "ideas": (*LINES.ideas, OfIdea(id="I-2", of=wording(SECOND.statement), name="n", says="s")),
        }
    )
    (project.folder / "readings.json").write_text(written(whole), encoding="utf-8")
    ran = run("readings")
    assert (ran.code, ran.out.splitlines()[0]) == (0, "tasks/widgets: 5 of 5 lines fit what they read")
