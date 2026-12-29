"""Guards: the layout. Each test says what it guards and lives in tests/; the generated pages are current."""

from __future__ import annotations

import json
import shutil
import tomllib
from pathlib import Path

import testmap

ROOT = Path(__file__).resolve().parents[2]
OTHER_TEST_FOLDERS = {"meta", "slow", "e2e", "fixtures"}


def suite_parts() -> set[str]:
    table = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    return {part for part in table["tool"]["suite"]["layers"] if not part.startswith("_")}


def made_up_project(root: Path, files: dict[str, str]) -> Path:
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return root


SMALL_PROJECT = {
    "docs/testing.md": f"# The map\n\n{testmap.START}\n{testmap.END}\n\nAfter the catalogue.\n",
    "tests/domain/test_claims.py": '"""Guards: a claim keeps its numbered steps."""\n',
    "tools/probe.py": '"""Measures one thing."""\n',
}


def test_every_first_line_is_there_and_the_generated_pages_are_current() -> None:
    assert testmap.problems(ROOT) == []


def test_no_test_file_lives_outside_tests() -> None:
    strays = [
        path.relative_to(ROOT).as_posix()
        for folder in ("src", "tools")
        for pattern in ("test_*.py", "*_test.py")
        for path in (ROOT / folder).rglob(pattern)
    ]
    assert strays == []


def test_the_folders_of_tests_mirror_the_parts_of_the_suite() -> None:
    folders = {path.name for path in (ROOT / "tests").iterdir() if path.is_dir()}
    assert folders - OTHER_TEST_FOLDERS - suite_parts() == set()


def test_the_testing_settings_name_real_files() -> None:
    settings = json.loads((ROOT / ".claude" / "testing.json").read_text(encoding="utf-8"))
    named = [*settings["code"], settings["testMap"], settings["reportsDir"], settings["activeRunLog"]]
    assert [name for name in named if not (ROOT / name).exists()] == []
    for tier in ("step", "plan", "release"):
        assert "tools/verify.py" in settings["commands"][tier]
    assert (ROOT / "tools" / "verify.py").exists()


def test_writing_the_pages_leaves_nothing_to_report(tmp_path: Path) -> None:
    project = made_up_project(tmp_path, SMALL_PROJECT)
    assert len(testmap.problems(project)) == 2  # neither page has been written yet
    for name, text in testmap.pages(project).items():
        (project / name).write_text(text, encoding="utf-8")
    assert testmap.problems(project) == []
    test_map = (project / "docs/testing.md").read_text(encoding="utf-8")
    assert "| `tests/domain/test_claims.py` | a claim keeps its numbered steps. |" in test_map
    assert test_map.endswith("\n\nAfter the catalogue.\n")
    assert "| `tools/probe.py` | Measures one thing. |" in (project / "tools/README.md").read_text(
        encoding="utf-8"
    )


def test_a_test_or_a_tool_without_its_first_line_is_reported(tmp_path: Path) -> None:
    project = made_up_project(tmp_path, SMALL_PROJECT)
    for name, text in testmap.pages(project).items():
        (project / name).write_text(text, encoding="utf-8")
    made_up_project(project, {"tests/store/test_files.py": "import json\n", "tools/tuner.py": "import sys\n"})
    assert testmap.problems(project) == [
        "tests/store/test_files.py: its first line does not say what it guards (three quotes, 'Guards: ...')",
        "tools/tuner.py: its first line does not say what the tool does (a docstring)",
    ]


def test_a_new_test_makes_the_catalogue_out_of_date(tmp_path: Path) -> None:
    project = made_up_project(tmp_path, SMALL_PROJECT)
    for name, text in testmap.pages(project).items():
        (project / name).write_text(text, encoding="utf-8")
    made_up_project(
        project, {"tests/store/test_files.py": '"""Guards: a record is read back as written."""\n'}
    )
    assert testmap.problems(project) == ["docs/testing.md is out of date: run python3 tools/testmap.py"]


def test_a_test_map_without_its_markers_is_reported(tmp_path: Path) -> None:
    project = made_up_project(tmp_path, {**SMALL_PROJECT, "docs/testing.md": "# The map\n"})
    assert "docs/testing.md: missing, or without the two catalogue markers" in testmap.problems(project)
    shutil.rmtree(project / "docs")
    assert "docs/testing.md: missing, or without the two catalogue markers" in testmap.problems(project)
