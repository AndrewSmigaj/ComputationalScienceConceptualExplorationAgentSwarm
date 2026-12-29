"""Guards: the script check. It runs on a copy of the declared files only, and leaves its files on a pass."""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path
from typing import Any

from suite.checks.commands import Commands
from suite.checks.script import ScriptRunner
from suite.domain.checks import Outcome, ScriptCheck, Verdict, fingerprint, inputs

SET = "tasks/made-up"
WRITES_GEARS = """\
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "gears.json"), "w") as out:
    json.dump({"gears": %s, "sizes": [1, 2]}, out)
print("counted")
"""
THREE = {"file": "gears.json", "at": ["gears"], "equals": 3}


def a_set(root: Path, **files: str) -> Path:
    folder = root / SET
    for name, text in files.items():
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / name).write_text(text, encoding="utf-8")
    return folder


def a_check(**changes: Any) -> ScriptCheck:
    fields = {"kind": "script", "id": "count", "what": "Counts.", "script": "count.py", "seconds": 20}
    return ScriptCheck.model_validate(fields | changes)


def run(root: Path, check: ScriptCheck, python: str = sys.executable) -> Verdict:
    timeout = shutil.which("timeout")
    assert timeout is not None
    files = [path.relative_to(root / SET).as_posix() for path in (root / SET).rglob("*") if path.is_file()]
    return ScriptRunner(root, Commands(timeout=timeout), python).run(SET, check, inputs(check, files))


def test_a_script_that_produces_what_is_expected_passes_and_leaves_its_file(tmp_path: Path) -> None:
    folder = a_set(tmp_path, **{"count.py": WRITES_GEARS % 3})
    sizes = {"file": "gears.json", "at": ["sizes"], "count": 2}
    verdict = run(tmp_path, a_check(writes=["gears.json"], expects=[THREE, sizes]))
    assert (verdict.outcome, verdict.reasons) == (Outcome.PASSED, ())
    assert json.loads((folder / "gears.json").read_text(encoding="utf-8"))["gears"] == 3
    assert verdict.wrote == {"gears.json": fingerprint((folder / "gears.json").read_bytes())}
    assert verdict.by.startswith("Python 3.") and verdict.seconds >= 0
    assert sorted(path.name for path in folder.iterdir()) == ["count.py", "gears.json"]


def test_a_value_that_is_not_as_expected_fails_and_the_earlier_file_stays(tmp_path: Path) -> None:
    folder = a_set(tmp_path, **{"count.py": WRITES_GEARS % 4, "gears.json": '{"gears": 3}'})
    verdict = run(tmp_path, a_check(writes=["gears.json"], expects=[THREE]))
    assert (verdict.outcome, verdict.reasons) == (Outcome.FAILED, ("gears.json: gears is 4, not 3",))
    assert verdict.wrote == {}
    assert (folder / "gears.json").read_text(encoding="utf-8") == '{"gears": 3}'


def test_a_script_that_ends_with_an_error_fails_with_its_last_words(tmp_path: Path) -> None:
    a_set(tmp_path, **{"count.py": "print('counting')\nraise AssertionError('claim 1 fails: n=3')\n"})
    verdict = run(tmp_path, a_check())
    assert verdict.outcome is Outcome.FAILED
    assert verdict.reasons[0] == "it ended with exit code 1"
    assert verdict.reasons[-1] == "AssertionError: claim 1 fails: n=3"
    assert '  File "count.py", line 2, in <module>' in verdict.reasons
    assert not [line for line in verdict.reasons if "suite-check-" in line]


def test_a_script_that_runs_past_its_time_limit_gives_no_verdict(tmp_path: Path) -> None:
    a_set(tmp_path, **{"count.py": "import time\ntime.sleep(30)\n"})
    verdict = run(tmp_path, a_check(seconds=1))
    assert verdict.outcome is Outcome.COULD_NOT_RUN
    assert verdict.reasons == ("it was stopped at its time limit of 1 s",)
    assert 1 <= verdict.seconds < 10


def test_a_file_the_check_does_not_declare_is_not_there_when_it_runs(tmp_path: Path) -> None:
    reads = "import json, os\njson.load(open(os.path.join(os.path.dirname(__file__), 'sizes.json')))\n"
    uses = "import helper\n"
    a_set(tmp_path, **{"count.py": reads, "uses.py": uses, "helper.py": "", "sizes.json": "[1, 2]"})

    undeclared = run(tmp_path, a_check())
    assert undeclared.outcome is Outcome.FAILED and "FileNotFoundError" in undeclared.reasons[-1]
    assert run(tmp_path, a_check(reads=["sizes.json"])).outcome is Outcome.PASSED

    assert run(tmp_path, a_check(script="uses.py")).outcome is Outcome.PASSED
    narrowed = run(tmp_path, a_check(script="uses.py", code=["count.py"]))
    assert narrowed.outcome is Outcome.FAILED and "No module named 'helper'" in narrowed.reasons[-1]


def test_a_script_owes_every_file_it_says_it_writes_and_json_where_values_are_expected(
    tmp_path: Path,
) -> None:
    a_set(tmp_path, **{"count.py": "print('nothing written')\n"})
    silent = run(tmp_path, a_check(writes=["gears.json"], expects=[THREE]))
    assert (silent.outcome, silent.reasons) == (Outcome.FAILED, ("it did not write gears.json",))

    a_set(
        tmp_path, **{"count.py": "open(__file__.replace('count.py', 'gears.json'), 'w').write('3 gears')\n"}
    )
    words = run(tmp_path, a_check(writes=["gears.json"], expects=[THREE]))
    assert (words.outcome, words.reasons) == (Outcome.FAILED, ("gears.json cannot be read as JSON",))
    assert not (tmp_path / SET / "gears.json").exists()
    assert run(tmp_path, a_check(writes=["gears.json"])).outcome is Outcome.PASSED
    assert (tmp_path / SET / "gears.json").read_text(encoding="utf-8") == "3 gears"


def test_arguments_reach_the_script_and_a_script_may_live_in_a_folder(tmp_path: Path) -> None:
    prints = "import sys\nraise SystemExit(0 if sys.argv[1:] == ['deep', '5'] else 'wrong arguments')\n"
    a_set(tmp_path, **{"tools/count.py": prints})
    assert run(tmp_path, a_check(script="tools/count.py", args=["deep", "5"])).outcome is Outcome.PASSED
    assert run(tmp_path, a_check(script="tools/count.py")).outcome is Outcome.FAILED


def test_a_missing_python_is_a_check_that_could_not_run(tmp_path: Path) -> None:
    a_set(tmp_path, **{"count.py": "print(3)\n"})
    verdict = run(tmp_path, a_check(), python="a-python-that-is-not-there")
    assert verdict.outcome is Outcome.COULD_NOT_RUN
    assert verdict.reasons == ("the program 'a-python-that-is-not-there' is not on the PATH",)
