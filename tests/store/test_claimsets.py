"""Guards: claim sets on disk. Written and read back unchanged; every file optional; the real folders load."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from suite.domain.asking import Role
from suite.domain.checks import Outcome, fingerprint
from suite.domain.claimsets import problems
from suite.domain.numbers import FromFormula, Given, Sources
from suite.domain.readings import OfCheck, OfOpening, OfStatement, Readings
from suite.domain.readings import problems as problems_of_readings
from suite.domain.reviews import Review, ReviewsFile
from suite.domain.rounds import Asked, Novelty, Response, Round, Taken
from suite.domain.shapes import Broken, written
from suite.store.claimsets import FileClaimSets, headings_of
from tests.support import A_SCRIPT, WORDING, a_claim_set, a_folder, a_key, a_result, a_verdict

PROJECT = Path(__file__).resolve().parents[2]
REAL = ("tasks/184b0b566a05", "tasks/475edf736ec8", "tasks/ac06f268fe5f")


def test_a_claim_set_is_read_back_as_it_was_written(tmp_path: Path) -> None:
    a_folder(tmp_path)
    store = FileClaimSets(tmp_path, ("tasks",))
    store.write(a_claim_set())
    assert store.load("tasks/made-up") == a_claim_set()
    assert problems(store.load("tasks/made-up")) == ()


def test_every_file_of_a_claim_set_is_optional(tmp_path: Path) -> None:
    (tmp_path / "tasks" / "empty").mkdir(parents=True)
    a_folder(tmp_path, "tasks/a-log-and-a-script")
    store = FileClaimSets(tmp_path, ("tasks",))
    empty, some = store.load("tasks/empty"), store.load("tasks/a-log-and-a-script")
    assert (empty.claims, empty.checks, empty.ideas, empty.files) == ((), (), None, frozenset())
    assert (some.claims, some.checks, some.ideas) == ((), (), None)
    assert some.files == {"log.md", "count.py"}
    assert some.headings == {"log.md": ("A made-up log", "The statements")}


def test_claim_sets_are_the_folders_under_the_named_folders_and_nothing_else(tmp_path: Path) -> None:
    for name in ("tasks/b", "tasks/a", "lab/planted/one", "elsewhere/c"):
        (tmp_path / name).mkdir(parents=True)
    (tmp_path / "tasks" / "a-file.txt").write_text("not a folder\n", encoding="utf-8")
    store = FileClaimSets(tmp_path, ("tasks", "lab/planted", "a-folder-not-made-yet"))
    assert store.ids() == ["lab/planted/one", "tasks/a", "tasks/b"]
    with pytest.raises(Broken, match="there is no claim set 'elsewhere/c'"):
        store.load("elsewhere/c")


def test_a_folder_named_outright_is_a_claim_set_and_its_neighbours_are_not(tmp_path: Path) -> None:
    for name in ("tasks/a", "lab/items", "lab/keys", "lab/experiments"):
        (tmp_path / name).mkdir(parents=True)
    store = FileClaimSets(tmp_path, ("tasks",), ("lab/items", "lab/keys", "lab/not-made-yet"))
    assert store.ids() == ["lab/items", "lab/keys", "tasks/a"]
    assert store.load("lab/keys").id == "lab/keys"
    with pytest.raises(Broken, match="there is no claim set 'lab/experiments'"):
        store.load("lab/experiments")


def test_what_a_program_left_behind_is_not_counted_among_the_files(tmp_path: Path) -> None:
    folder = a_folder(tmp_path)
    (folder / "__pycache__").mkdir()
    (folder / "__pycache__" / "count.cpython-312.pyc").write_bytes(b"\x00")
    (folder / ".claims.json.writing").write_text("{", encoding="utf-8")
    (folder / "lean").mkdir()
    (folder / "lean" / "Gears.lean").write_text("theorem bound : True := trivial\n", encoding="utf-8")
    assert FileClaimSets(tmp_path, ("tasks",)).load("tasks/made-up").files == {
        "log.md",
        "count.py",
        "lean/Gears.lean",
    }


@pytest.mark.parametrize(
    ("name", "text", "said"),
    [
        ("claims.json", "{half a file", "tasks/made-up/claims.json: "),
        (
            "claims.json",
            '{"version": 7, "claims": []}',
            "tasks/made-up/claims.json: version: Input should be 1",
        ),
        (
            "checks.json",
            '{"version": 1, "checks": [], "note": "x"}',
            "tasks/made-up/checks.json: note: Extra",
        ),
        ("ideas.json", '{"opening": "made-up"}', "tasks/made-up/ideas.json: version: Field required"),
        (
            "ideas.json",
            '{"opening": "made-up", "run": 1, "shape": "a draft"}',
            "tasks/made-up/ideas.json: version: Field required",
        ),
    ],
)
def test_a_broken_file_is_refused_by_name(tmp_path: Path, name: str, text: str, said: str) -> None:
    (a_folder(tmp_path) / name).write_text(text, encoding="utf-8")
    with pytest.raises(Broken) as stop:
        FileClaimSets(tmp_path, ("tasks",)).load("tasks/made-up")
    assert said in str(stop.value)


def test_fingerprints_are_of_the_files_that_are_there_and_change_with_their_content(tmp_path: Path) -> None:
    folder, store = a_folder(tmp_path), FileClaimSets(tmp_path, ("tasks",))
    before = store.fingerprints("tasks/made-up", ["count.py", "log.md", "not-there.py"])
    assert before == {name: fingerprint((folder / name).read_bytes()) for name in ("count.py", "log.md")}
    (folder / "count.py").write_text("print(4)\n", encoding="utf-8")
    after = store.fingerprints("tasks/made-up", ["count.py", "log.md"])
    assert after["count.py"] != before["count.py"] and after["log.md"] == before["log.md"]


def test_results_are_added_one_line_each_and_read_back_in_order(tmp_path: Path) -> None:
    folder, store = a_folder(tmp_path), FileClaimSets(tmp_path, ("tasks",))
    assert store.load("tasks/made-up").results == ()
    first = a_result(verdict=a_verdict(outcome=Outcome.FAILED, reasons=("it ended with exit code 1",)))
    second = a_result(verdict=a_verdict(wrote={"gears.json": fingerprint(b"{}")}))
    store.add_result("tasks/made-up", first)
    one_line = (folder / "checks" / "results.jsonl").read_text(encoding="utf-8")
    store.add_result("tasks/made-up", second)
    assert store.load("tasks/made-up").results == (first, second)
    both = (folder / "checks" / "results.jsonl").read_text(encoding="utf-8")
    assert both.startswith(one_line) and both.count("\n") == 2
    assert json.loads(one_line)["check"] == A_SCRIPT.id


def test_a_result_that_cannot_be_read_is_refused_by_its_line(tmp_path: Path) -> None:
    folder, store = a_folder(tmp_path), FileClaimSets(tmp_path, ("tasks",))
    store.add_result("tasks/made-up", a_result())
    with (folder / "checks" / "results.jsonl").open("a", encoding="utf-8") as results:
        results.write('{"check": "count"}\n')
    with pytest.raises(Broken, match=r"tasks/made-up/checks/results.jsonl, line 2: at: Field required"):
        store.load("tasks/made-up")


SOURCES = Sources(
    version=1,
    text="note.txt",
    numbers=(
        FromFormula(kind="formula", number="1.5", formula="3/2", times=2),
        Given(kind="given", number="9", where="needs 9 gates", why="from a table"),
    ),
)


def test_declared_sources_are_read_back_as_they_were_written(tmp_path: Path) -> None:
    folder, store = a_folder(tmp_path), FileClaimSets(tmp_path, ("tasks",))
    assert store.load("tasks/made-up").sources == {}
    store.write_sources("tasks/made-up", "note", SOURCES)
    assert store.load("tasks/made-up").sources == {"findings/note.sources.json": SOURCES}
    on_disk = json.loads((folder / "findings" / "note.sources.json").read_text(encoding="utf-8"))
    assert on_disk["numbers"][0] == {"number": "1.5", "times": 2, "kind": "formula", "formula": "3/2"}


def test_only_the_files_named_as_sources_are_read_as_sources(tmp_path: Path) -> None:
    folder, store = a_folder(tmp_path), FileClaimSets(tmp_path, ("tasks",))
    (folder / "findings").mkdir()
    for name in ("note.sources.json", "findings/note.json", "findings/note.txt"):
        (folder / name).write_text("not a record", encoding="utf-8")
    assert store.load("tasks/made-up").sources == {}


def test_broken_sources_are_refused_by_name(tmp_path: Path) -> None:
    folder, store = a_folder(tmp_path), FileClaimSets(tmp_path, ("tasks",))
    (folder / "findings").mkdir()
    (folder / "findings" / "note.sources.json").write_text(
        '{"version": 1, "text": "n.txt", "numbers": [{"kind": "formula", "number": "1.5", "formula": "x"}]}',
        encoding="utf-8",
    )
    said = r"tasks/made-up/findings/note.sources.json: numbers.0.formula.formula: .*'x' cannot be read"
    with pytest.raises(Broken, match=said):
        store.load("tasks/made-up")


def test_the_text_of_a_file_is_read_and_what_is_not_text_or_not_there_is_none(tmp_path: Path) -> None:
    folder, store = a_folder(tmp_path), FileClaimSets(tmp_path, ("tasks",))
    (folder / "table.bin").write_bytes(b"\xff\xfe\x00")
    assert store.text("tasks/made-up", "count.py") == "print(3)\n"
    assert store.text("tasks/made-up", "table.bin") is None
    assert store.text("tasks/made-up", "nothing.txt") is None
    assert store.text("tasks/made-up", "findings") is None


def test_reviews_are_read_when_they_are_there_and_broken_ones_refused_by_name(tmp_path: Path) -> None:
    folder, store = a_folder(tmp_path), FileClaimSets(tmp_path, ("tasks",))
    assert store.load("tasks/made-up").reviews == ()
    review = Review(claim="C1", by=Role.CRITIC, run="20260102-120000-critic-small", wording=WORDING)
    (folder / "reviews.json").write_text(written(ReviewsFile(version=2, reviews=(review,))), encoding="utf-8")
    assert store.load("tasks/made-up").reviews == (review,)
    store.write_reviews("tasks/made-up", (review, review.model_copy(update={"claim": "C2"})))
    assert [one.claim for one in store.load("tasks/made-up").reviews] == ["C1", "C2"]
    (folder / "reviews.json").write_text('{"version": 2, "reviews": [{"claim": "C1"}]}', encoding="utf-8")
    with pytest.raises(Broken, match=r"tasks/made-up/reviews.json: reviews.0.by: Field required"):
        store.load("tasks/made-up")


def test_an_answer_key_is_read_when_it_is_there_and_a_broken_one_refused_by_name(tmp_path: Path) -> None:
    folder, store = a_folder(tmp_path, "lab/keys"), FileClaimSets(tmp_path, ("tasks", "lab"))
    assert store.load("lab/keys").key is None
    (folder / "key.json").write_text(written(a_key()), encoding="utf-8")
    assert store.load("lab/keys").key == a_key()
    (folder / "key.json").write_text('{"version": 1, "to": "tasks/made-up"}', encoding="utf-8")
    with pytest.raises(Broken, match=r"lab/keys/key.json: entries: Field required"):
        store.load("lab/keys")


def test_colleague_rounds_are_read_back_as_written_each_from_the_file_named_by_its_id(tmp_path: Path) -> None:
    folder = a_folder(tmp_path)
    store = FileClaimSets(tmp_path, ("tasks",))
    answer = Response(point="small/try/1", taken=Taken.YES, why="One case is thin.", novelty=Novelty.NEW)
    first = Round(version=1, id="round-1", what="A first look.", questions=(Asked(model="small"),))
    second = first.model_copy(update={"id": "round-2", "responses": (answer,)})
    store.write_round("tasks/made-up", second)
    store.write_round("tasks/made-up", first)
    assert (folder / "colleagues" / "round-2.json").exists()
    assert store.load("tasks/made-up").rounds == (first, second)
    # Only a file directly in the folder of rounds is one.
    (folder / "colleagues" / "kept").mkdir()
    (folder / "colleagues" / "kept" / "notes.json").write_text("{}", encoding="utf-8")
    (folder / "colleagues" / "notes.txt").write_text("not a round\n", encoding="utf-8")
    assert store.load("tasks/made-up").rounds == (first, second)


def test_a_round_in_a_file_of_another_name_and_a_broken_round_are_refused_by_name(tmp_path: Path) -> None:
    folder = a_folder(tmp_path)
    store = FileClaimSets(tmp_path, ("tasks",))
    held = Round(version=1, id="round-1", what="A first look.", questions=(Asked(model="small"),))
    (folder / "colleagues").mkdir()
    (folder / "colleagues" / "first.json").write_text(written(held), encoding="utf-8")
    with pytest.raises(Broken, match="tasks/made-up/colleagues/first.json holds the round 'round-1'"):
        store.load("tasks/made-up")
    (folder / "colleagues" / "first.json").write_text('{"version": 1, "id": "first"}', encoding="utf-8")
    with pytest.raises(Broken, match=r"tasks/made-up/colleagues/first.json: what: Field required"):
        store.load("tasks/made-up")


def test_headings_are_read_without_their_marks() -> None:
    assert headings_of("# One\ntext # not one\n\n### Three deep  \n#No space\n") == (
        "One",
        "Three deep",
        "No space",
    )


def test_the_real_task_folders_load_and_hold_together() -> None:
    store = FileClaimSets(PROJECT, ("tasks",))
    assert set(REAL) <= set(store.ids())
    loaded = {name: store.load(name) for name in REAL}
    assert {name: problems(claim_set) for name, claim_set in loaded.items()} == dict.fromkeys(REAL, ())
    assert [claim.id for claim in loaded["tasks/184b0b566a05"].claims] == ["W-1", "W-2", "W-3", "W-4"]
    assert [claim.id for claim in loaded["tasks/475edf736ec8"].claims] == [f"S{n}" for n in range(1, 18)]
    assert (loaded["tasks/ac06f268fe5f"].claims, loaded["tasks/ac06f268fe5f"].checks) == ((), ())


def test_writing_the_real_claim_sets_again_changes_no_byte(tmp_path: Path) -> None:
    real, copy = FileClaimSets(PROJECT, ("tasks",)), FileClaimSets(tmp_path, ("tasks",))
    for name in REAL[:2]:
        copy.write(real.load(name))
        for file in ("claims.json", "checks.json"):
            assert (tmp_path / name / file).read_bytes() == (PROJECT / name / file).read_bytes()


def test_writing_the_real_declared_sources_again_changes_no_byte(tmp_path: Path) -> None:
    real, copy = FileClaimSets(PROJECT, ("tasks",)), FileClaimSets(tmp_path, ("tasks",))
    held = {name: real.load(name).sources for name in REAL}
    assert [len(sources) for sources in held.values()] == [1, 3, 0]
    for name, file in ((name, file) for name, sources in held.items() for file in sources):
        stem = file.removeprefix("findings/").removesuffix(".sources.json")
        copy.write_sources(name, stem, held[name][file])
        assert (tmp_path / name / file).read_bytes() == (PROJECT / name / file).read_bytes()


def test_the_real_ideas_file_is_read_whole_and_is_written_back_as_it_stands(tmp_path: Path) -> None:
    ideas = FileClaimSets(PROJECT, ("tasks",)).load("tasks/475edf736ec8").ideas
    on_disk = (PROJECT / "tasks/475edf736ec8/ideas.json").read_text(encoding="utf-8")
    assert ideas is not None and ideas.version == 1
    # Read whole: the shape refuses a field it does not know, and what it read says all the file says.
    again = json.loads(ideas.model_dump_json())
    assert all(again[key] == value for key, value in json.loads(on_disk).items() if key != "ideas")
    # Written back as it stands: a change to one idea changes that idea's lines and no others.
    store = FileClaimSets(tmp_path, ("tasks",))
    a_folder(tmp_path)
    store.write_ideas("tasks/made-up", ideas)
    assert (tmp_path / "tasks/made-up/ideas.json").read_text(encoding="utf-8") == on_disk


def test_each_real_idea_was_made_by_the_step_the_log_gives_it() -> None:
    """The record was converted once from the log: idea R-n is what step n of the run ended with."""
    ideas = FileClaimSets(PROJECT, ("tasks",)).load("tasks/475edf736ec8").ideas
    log = (PROJECT / "tasks/475edf736ec8/exploration-log.md").read_text(encoding="utf-8")
    steps = log.split("## The steps (step 5)", 1)[1].split("\n## ", 1)[0]
    made = {
        f"R-{idea}": int(step)
        for step, idea in re.findall(r"^(\d+)\. .*?→\s+R-(\d+)", steps, flags=re.MULTILINE | re.DOTALL)
    }
    assert ideas is not None and len(ideas.ideas) == len(made) == 14
    assert {one.id: one.made_by.step for one in ideas.ideas} == made
    assert {one.made_by.run for one in ideas.ideas} == {1} and [run.n for run in ideas.runs] == [1]
    # The domains are the three the owner gave; none was added.
    assert [one.name for one in ideas.domains] == ["machine learning", "biology", "aerodynamics"]


def test_what_an_opening_is_called_is_read_from_its_folder(tmp_path: Path) -> None:
    folder = a_folder(tmp_path)
    store = FileClaimSets(tmp_path, ("tasks",))
    assert store.load("tasks/made-up").opening is None
    (folder / "opening.json").write_text('{"version": 1, "title": "Gears of a widget"}', encoding="utf-8")
    opening = store.load("tasks/made-up").opening
    assert opening is not None and opening.brief == "Gears of a widget"
    (folder / "opening.json").write_text('{"version": 1}', encoding="utf-8")
    with pytest.raises(Broken, match=r"tasks/made-up/opening\.json: title"):
        store.load("tasks/made-up")


def test_every_real_opening_says_what_it_is_called() -> None:
    store = FileClaimSets(PROJECT, ("tasks",))
    assert store.ids() == list(REAL)
    assert all(store.load(one).opening is not None for one in REAL)


def test_claudes_plain_words_lines_and_the_two_stage_words_are_read_from_the_folder(tmp_path: Path) -> None:
    folder = a_folder(tmp_path)
    store = FileClaimSets(tmp_path, ("tasks",))
    store.write(a_claim_set())
    assert store.load("tasks/made-up").readings is None
    lines = Readings(
        version=1,
        opening=OfOpening(text="answer", of="a-mark", plain="It is answered.", found="About 3."),
        statements=(
            OfStatement(id="C1", of=WORDING, name="The gear bound", says="No more gears than parts."),
        ),
        checks=(OfCheck(id="count", of="as declared then", name="Every small widget"),),
    )
    (folder / "readings.json").write_text(written(lines), encoding="utf-8")
    held = store.load("tasks/made-up")
    assert held.readings == lines and problems(held) == ()
    # Writing the claim set again leaves the lines where they are: they are Claude's to write.
    store.write(a_claim_set())
    assert store.load("tasks/made-up").readings == lines
    (folder / "readings.json").write_text('{"version": 2}', encoding="utf-8")
    with pytest.raises(Broken, match=r"tasks/made-up/readings\.json: version"):
        store.load("tasks/made-up")
    (folder / "readings.json").unlink()
    (folder / "opening.json").write_text(
        '{"version": 1, "title": "Gears", "chosen": "picked with you", "read": "the whole thread"}',
        encoding="utf-8",
    )
    opening = store.load("tasks/made-up").opening
    assert opening is not None and (opening.chosen, opening.read) == ("picked with you", "the whole thread")


def test_the_real_openings_lines_are_about_things_that_are_there() -> None:
    store = FileClaimSets(PROJECT, ("tasks",))
    with_lines = [one for one in REAL if store.load(one).readings is not None]
    assert "tasks/475edf736ec8" in with_lines
    for one in with_lines:
        held = store.load(one)
        assert held.readings is not None
        ideas = held.ideas.ideas if held.ideas else ()
        assert problems_of_readings(held.readings, held.claims, held.checks, ideas) == []
