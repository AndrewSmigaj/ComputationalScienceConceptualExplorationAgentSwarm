"""Guards: tracing numbers on disk. Texts, tables and checks are read as they stand; the real texts hold."""

from __future__ import annotations

import json
from pathlib import Path

from suite.checks.standin import StandIn
from suite.domain.checks import ScriptCheck, Standing
from suite.domain.claims import Covers, Evidence, Kind
from suite.domain.numbers import FromFormula, FromOutput, Given, Sources
from suite.services.checking import Checking
from suite.services.tracing import Tracing
from suite.store.claimsets import FileClaimSets
from tests.support import NOON, a_claim, a_claim_set, a_folder, a_result, a_verdict

PROJECT = Path(__file__).resolve().parents[2]
SET = "tasks/made-up"
TABLE = ScriptCheck(
    kind="script", id="table", what="Makes the table.", script="count.py", seconds=5, writes=("gears.json",)
)
SOURCES = Sources(
    version=1,
    text="note.txt",
    numbers=(
        FromOutput(kind="output", number="2.5", file="gears.json", at=("ratio",)),
        FromFormula(kind="formula", number="1.5", formula="3/2"),
        Given(kind="given", number="14.3", why="the number of a theorem"),
    ),
)


def tracing(root: Path) -> Tracing:
    """The made-up claim set on disk with a text, the table its numbers come from and a check that has
    passed and left that table."""
    folder, store = a_folder(root), FileClaimSets(root, ("tasks",))
    (folder / "note.txt").write_text("The ratio is 2.5, at slope 1.5 (Thm 14.3).\n", encoding="utf-8")
    (folder / "gears.json").write_text('{"ratio": 2.4996}', encoding="utf-8")
    by_table = Evidence(kind=Kind.SCRIPT, covers=Covers.WHOLE, check="table")
    store.write(a_claim_set(claims=(a_claim(evidence=(by_table,)),), checks=(TABLE,)))
    store.write_sources(SET, "note", SOURCES)
    left = store.fingerprints(SET, ["gears.json"])
    checking = Checking(store, StandIn({"table": a_verdict(wrote=left)}), (), now=lambda: NOON)
    checking.run(SET, "table")
    return Tracing(store, checking.standing)


def problems(service: Tracing) -> tuple[str, ...]:
    (one,) = service.traces(SET)
    return one.problems


def test_a_text_is_traced_through_the_files_as_they_stand(tmp_path: Path) -> None:
    (one,) = tracing(tmp_path).traces(SET)
    assert (one.sources, one.text, one.problems) == ("findings/note.sources.json", "note.txt", ())
    assert (one.decimals, one.rests_on) == (3, ("table",))


def test_a_claim_set_without_declared_sources_has_no_traces(tmp_path: Path) -> None:
    a_folder(tmp_path)
    store = FileClaimSets(tmp_path, ("tasks",))

    def never(claim_set_id: str) -> list[Standing]:
        raise AssertionError("no check is looked at when there is nothing to trace")

    assert Tracing(store, never).traces(SET) == []


def test_a_changed_text_or_table_shows_at_once(tmp_path: Path) -> None:
    service = tracing(tmp_path)
    changed = "The ratio is 2.5 or 0.7, at slope 1.5 (Thm 14.3).\n"
    (tmp_path / SET / "note.txt").write_text(changed, encoding="utf-8")
    assert problems(service) == ("0.7 has no declared source",)


def test_a_table_changed_after_its_check_no_longer_supports_a_number(tmp_path: Path) -> None:
    service = tracing(tmp_path)
    (tmp_path / SET / "gears.json").write_text('{"ratio": 2.5}', encoding="utf-8")
    assert problems(service) == ("2.5: it rests on the check 'table', which stands as: pass, stale",)


def test_a_changed_script_makes_its_table_stale(tmp_path: Path) -> None:
    service = tracing(tmp_path)
    (tmp_path / SET / "count.py").write_text("print(4)\n", encoding="utf-8")
    assert problems(service) == ("2.5: it rests on the check 'table', which stands as: pass, stale",)


def test_a_table_that_is_not_json_or_not_there_is_said(tmp_path: Path) -> None:
    service = tracing(tmp_path)
    said = "2.5: gears.json is not there, or is not a JSON file"
    (tmp_path / SET / "gears.json").write_text("{not json", encoding="utf-8")
    assert said in problems(service)
    (tmp_path / SET / "gears.json").unlink()
    assert said in problems(service)


def test_a_text_that_is_gone_is_the_one_problem(tmp_path: Path) -> None:
    service = tracing(tmp_path)
    (tmp_path / SET / "note.txt").unlink()
    assert problems(service) == ("note.txt is not there, or is not text",)


def test_every_decimal_of_the_real_texts_has_a_source_that_gives_it() -> None:
    """Against the real texts and tables as they are stored. Whether the checks that wrote the tables still
    hold is not asked here (`suite numbers` asks it): each is taken as having passed."""
    store = FileClaimSets(PROJECT, ("tasks",))

    def all_passed(claim_set_id: str) -> list[Standing]:
        return [
            Standing(check=one.id, last=a_result(check=one.id)) for one in store.load(claim_set_id).checks
        ]

    service = Tracing(store, all_passed)
    finding, rebuilt, with_sources = service.traces("tasks/475edf736ec8")
    (note,) = service.traces("tasks/184b0b566a05")
    assert (finding.text, finding.problems) == ("draft-hub-finding.txt", ())
    assert (note.text, note.problems) == ("draft-hub-note.txt", ())
    assert finding.rests_on == ("mk",) and finding.given == ()
    # The text rebuilt from the claims (the first hand-in trial), as repaired in its step 6: four checks
    # hold its numbers.
    assert (rebuilt.text, rebuilt.problems, rebuilt.given) == ("hand-in/trial-1/text.txt", (), ())
    assert rebuilt.rests_on == ("mk", "round-1-amplitude", "round-1-first-checks", "yardstick-by-depth")
    assert rebuilt.decimals == 15
    # The text brought up to date with the opened sources (the second hand-in trial): the numbers that tie
    # ours to the sources' come from the check written for them.
    assert (with_sources.text, with_sources.problems, with_sources.given) == (
        "hand-in/trial-2/text.txt",
        (),
        (),
    )
    assert with_sources.rests_on == ("mk", "sources-bridge", "yardstick-by-depth")
    assert with_sources.decimals == 13
    assert (finding.decimals, note.decimals) == (24, 1)
    # The note's gate counts are in a table no declared check makes: listed as given until one does.
    assert len(note.given) == 4 and note.rests_on == ()
    scaling = json.loads((PROJECT / "tasks/475edf736ec8/mk.json").read_text(encoding="utf-8"))["scaling"]
    assert round(scaling["x=0.25,k=14"]["ratio"], 1) == 197.2
