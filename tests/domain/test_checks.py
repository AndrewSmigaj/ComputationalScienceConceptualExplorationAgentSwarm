"""Guards: the rules of checks. What a check reads, when a value is as expected, when a result is stale."""

from __future__ import annotations

from typing import Any

import pytest
from pydantic import ValidationError

from suite.domain.checks import (
    ChecksFile,
    Expect,
    LeanCheck,
    Missing,
    Outcome,
    ScriptCheck,
    declaration,
    fingerprint,
    inputs,
    out_of_date,
    shown,
    standing,
    unmet,
    value_at,
)
from suite.domain.shapes import read_as, written
from tests.support import A_PROOF, A_SCRIPT, a_result, a_verdict

DOCUMENT = {
    "gears": 3,
    "ratio": 2.5,
    "whole": 4.0,
    "sound": True,
    "name": "widget",
    "sizes": [1, 2, {"deep": "down"}],
    "3": "a name that looks like a position",
}
FILES = ("count.py", "helper.py", "lean/Gears.lean", "log.md", "sizes.json")
NOW = {"count.py": fingerprint(b"print(3)\n"), "helper.py": "h1", "sizes.json": "s1", "gears.json": "g1"}


def a_script(**changes: Any) -> ScriptCheck:
    return ScriptCheck.model_validate(A_SCRIPT.model_dump() | changes)


def expecting(**what: Any) -> Expect:
    return Expect.model_validate({"file": "gears.json"} | what)


def test_a_value_is_found_by_names_and_positions() -> None:
    assert value_at(DOCUMENT, ("gears",)) == 3
    assert value_at(DOCUMENT, ("sizes", 2, "deep")) == "down"
    assert value_at(DOCUMENT, ("3",)) == "a name that looks like a position"
    assert value_at(DOCUMENT, ()) is DOCUMENT
    assert (shown(("sizes", 2, "deep")), shown(())) == ("sizes[2].deep", "the whole file")


@pytest.mark.parametrize(
    ("at", "said"),
    [
        (("teeth",), "there is nothing at teeth"),
        (("sizes", 3), "there is nothing at sizes[3]"),
        (("sizes", -1), "there is nothing at sizes[-1]"),
        (("sizes", "2"), "there is nothing at sizes.2"),
        ((3,), "there is nothing at [3]"),
        (("gears", "of", "it"), "there is nothing at gears.of"),
    ],
)
def test_nothing_at_an_address_says_how_far_it_got(at: tuple[str | int, ...], said: str) -> None:
    with pytest.raises(Missing, match=f"^{said.replace('[', r'\[').replace(']', r'\]')}$"):
        value_at(DOCUMENT, at)


@pytest.mark.parametrize(
    ("what", "reason"),
    [
        ({"at": ["gears"], "equals": 3}, None),
        ({"at": ["gears"], "equals": 3.0}, None),
        ({"at": ["whole"], "equals": 4}, None),
        ({"at": ["gears"], "equals": 4}, "gears.json: gears is 3, not 4"),
        ({"at": ["sound"], "equals": True}, None),
        ({"at": ["sound"], "equals": 1}, "gears.json: sound is True, not 1"),
        ({"at": ["gears"], "equals": "3"}, "gears.json: gears is 3, not '3'"),
        ({"at": ["name"], "equals": "widget"}, None),
        ({"at": ["ratio"], "within": [2.5, 2.6]}, None),
        ({"at": ["ratio"], "within": [2.4, 2.5]}, None),
        ({"at": ["ratio"], "within": [2.51, 2.6]}, "gears.json: ratio is 2.5, outside 2.51 to 2.6"),
        ({"at": ["gears"], "within": [2, 4]}, None),
        ({"at": ["name"], "within": [0, 1]}, "gears.json: name is 'widget', not a number"),
        ({"at": ["sound"], "within": [0, 1]}, "gears.json: sound is True, not a number"),
        ({"at": ["sizes"], "count": 3}, None),
        ({"at": [], "count": 7}, None),
        ({"at": ["sizes"], "count": 2}, "gears.json: sizes has 3 entries, not 2"),
        ({"at": ["gears"], "count": 3}, "gears.json: gears is 3, which has no entries to count"),
        ({"at": ["teeth"], "equals": 3}, "gears.json: there is nothing at teeth"),
        ({"at": ["sizes"], "equals": 3}, "gears.json: sizes is [1, 2, {'deep': 'down'}], not 3"),
    ],
)
def test_a_value_is_as_expected_or_the_reason_says_what_was_found(what: dict[str, Any], reason: str) -> None:
    assert unmet(expecting(**what), DOCUMENT) == reason


def test_a_long_value_is_not_repeated_whole_in_the_reason() -> None:
    reason = unmet(expecting(at=["rows"], equals=1), {"rows": list(range(500))})
    assert reason is not None and len(reason) < 140 and reason.endswith("..., not 1")


@pytest.mark.parametrize(
    "what",
    [
        {"at": ["gears"]},
        {"at": ["gears"], "equals": 3, "count": 3},
        {"at": ["gears"], "equals": 3, "within": [2, 4]},
        {"at": ["gears"], "within": [4, 2]},
    ],
)
def test_an_expected_value_says_exactly_one_thing(what: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        expecting(**what)


@pytest.mark.parametrize("name", ["../count.py", "/etc/count.py", "a/../../b.py", "a\\b.py", "a//b.py", ""])
def test_a_check_cannot_name_a_file_outside_its_claim_set(name: str) -> None:
    for field in ("script", "code", "reads", "writes"):
        with pytest.raises(ValidationError, match="not a plain path"):
            a_script(**{field: name if field == "script" else [name]})
    with pytest.raises(ValidationError, match="not a plain path"):
        LeanCheck.model_validate(A_PROOF.model_dump() | {"file": name})
    with pytest.raises(ValidationError, match="not a plain path"):
        expecting(file=name, at=[], count=1)


@pytest.mark.parametrize("name", ["Gears.bound\n#eval 1", "Gears. bound", "", "Gears..bound", "1st"])
def test_a_theorem_name_is_a_lean_name_and_nothing_more(name: str) -> None:
    with pytest.raises(ValidationError, match="not a Lean name"):
        LeanCheck.model_validate(A_PROOF.model_dump() | {"theorems": [name]})
    assert LeanCheck.model_validate(A_PROOF.model_dump() | {"theorems": ["Gears.bound'", "top_level"]})


def test_a_script_check_states_its_time_limit_and_expects_values_only_where_it_writes() -> None:
    without = {key: value for key, value in A_SCRIPT.model_dump().items() if key != "seconds"}
    with pytest.raises(ValidationError, match="seconds"):
        ScriptCheck.model_validate(without)
    with pytest.raises(ValidationError, match="seconds"):
        a_script(seconds=0)
    with pytest.raises(ValidationError, match="expected in gears.json, which the check does not write"):
        a_script(expects=[{"file": "gears.json", "at": ["gears"], "equals": 3}])
    assert a_script(writes=["gears.json"], expects=[{"file": "gears.json", "at": ["gears"], "equals": 3}])


def test_declared_checks_are_written_and_read_back_unchanged() -> None:
    expects = [
        {"file": "gears.json", "at": ["sizes", 0], "equals": 1},
        {"file": "gears.json", "at": ["3"], "equals": "a name"},
        {"file": "gears.json", "at": ["ratio"], "within": [2.4, 2.6]},
        {"file": "gears.json", "at": ["sound"], "equals": True},
        {"file": "gears.json", "at": ["sizes"], "count": 3},
    ]
    full = a_script(code=["helper.py"], reads=["sizes.json"], writes=["gears.json"], expects=expects)
    file = ChecksFile(version=1, checks=(full, A_PROOF))
    again = read_as(ChecksFile, written(file), "checks.json")
    assert again == file and written(again) == written(file)
    kept = again.checks[0]
    assert isinstance(kept, ScriptCheck)
    assert [type(step) for step in kept.expects[0].at] == [str, int]
    assert kept.expects[1].at == ("3",) and kept.expects[3].equals is True


def test_a_script_reads_every_python_file_unless_it_says_which() -> None:
    assert inputs(A_PROOF, FILES) == ("lean/Gears.lean",)
    assert inputs(A_SCRIPT, FILES) == ("count.py", "helper.py")
    assert inputs(a_script(reads=["sizes.json"]), FILES) == ("count.py", "helper.py", "sizes.json")
    narrowed = a_script(code=["helper.py"], reads=["sizes.json"])
    assert inputs(narrowed, (*FILES, "unrelated.py")) == ("count.py", "helper.py", "sizes.json")
    assert inputs(A_SCRIPT, (*FILES, "unrelated.py")) == ("count.py", "helper.py", "unrelated.py")


def test_a_declaration_is_what_is_run_not_how_it_is_described() -> None:
    assert declaration(a_script(what="The same check in other words.")) == declaration(A_SCRIPT)
    assert declaration(a_script(code=[], args=[])) == declaration(A_SCRIPT)
    changed = [
        a_script(args=["deep"]),
        a_script(seconds=21),
        a_script(code=["helper.py"]),
        a_script(writes=["gears.json"]),
        a_script(writes=["gears.json"], expects=[{"file": "gears.json", "at": [], "count": 1}]),
    ]
    assert len({declaration(check) for check in (A_SCRIPT, *changed)}) == len(changed) + 1
    more = LeanCheck.model_validate(A_PROOF.model_dump() | {"theorems": ["Gears.bound", "Gears.other"]})
    assert declaration(more) != declaration(A_PROOF)


@pytest.mark.parametrize(
    ("check", "files", "now", "changes"),
    [
        (A_SCRIPT, ("count.py",), NOW, ()),
        (a_script(what="In other words."), ("count.py",), NOW, ()),
        (A_SCRIPT, ("count.py",), NOW | {"count.py": "other"}, ("count.py has changed",)),
        (A_SCRIPT, (), {}, ("count.py is gone",)),
        (A_SCRIPT, ("count.py", "helper.py"), NOW, ("helper.py is new among the files it reads",)),
        (a_script(seconds=21), ("count.py",), NOW, ("the check's declaration has changed",)),
        (
            a_script(reads=["sizes.json"]),
            ("count.py", "sizes.json"),
            NOW,
            ("the check's declaration has changed", "sizes.json is new among the files it reads"),
        ),
    ],
)
def test_a_result_is_out_of_date_when_what_it_rests_on_has_changed(
    check: ScriptCheck, files: tuple[str, ...], now: dict[str, str], changes: tuple[str, ...]
) -> None:
    assert out_of_date(check, a_result(), files, now) == changes


def test_a_result_is_out_of_date_when_a_file_it_left_is_no_longer_as_it_left_it() -> None:
    check = a_script(writes=["gears.json"])
    result = a_result(declared=declaration(check), verdict=a_verdict(wrote={"gears.json": "g1"}))
    assert out_of_date(check, result, ("count.py", "gears.json"), NOW) == ()
    edited = NOW | {"gears.json": "g2"}
    assert out_of_date(check, result, ("count.py", "gears.json"), edited) == (
        "gears.json is not as the check left it",
    )
    gone = {name: mark for name, mark in NOW.items() if name != "gears.json"}
    assert out_of_date(check, result, ("count.py",), gone) == ("gears.json is not as the check left it",)


def test_a_check_stands_by_its_latest_result_and_holds_only_while_a_pass_is_fresh() -> None:
    failed = a_result(verdict=a_verdict(outcome=Outcome.FAILED, reasons=("it ended with exit code 1",)))
    could_not = a_result(verdict=a_verdict(outcome=Outcome.COULD_NOT_RUN))
    other = a_result(check="another-check")
    files = ("count.py",)

    never = standing(A_SCRIPT, (other,), files, NOW)
    assert (never.word, never.fresh, never.holds, never.last) == ("never run", False, False, None)
    passed = standing(A_SCRIPT, (failed, a_result(), other), files, NOW)
    assert (passed.word, passed.fresh, passed.holds) == ("pass", True, True)
    stale = standing(A_SCRIPT, (a_result(),), files, NOW | {"count.py": "other"})
    assert (stale.word, stale.fresh, stale.holds) == ("pass, stale", False, False)
    assert stale.changed == ("count.py has changed",)
    latest_failed = standing(A_SCRIPT, (a_result(), failed), files, NOW)
    assert (latest_failed.word, latest_failed.fresh, latest_failed.holds) == ("fail", True, False)
    not_run = standing(A_SCRIPT, (a_result(), could_not), files, NOW)
    assert (not_run.word, not_run.holds) == ("could not run", False)
