"""Guards: the privacy check. A private string in a file git would take is found, and never repeated."""

from __future__ import annotations

from pathlib import Path

import privacy

PRIVATE = ["Jordan Example", "jexample@example.org"]


def a_project(root: Path, files: dict[str, str]) -> list[str]:
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return sorted(files)


def test_a_private_string_is_found_with_its_file_line_and_number_and_is_not_repeated(tmp_path: Path) -> None:
    names = a_project(
        tmp_path,
        {
            "docs/notes.md": "# Notes\n\nAsk JORDAN EXAMPLE first.\n",
            "runs/one.json": '{"text": "write to jexample@example.org or to jordan example"}\n',
            "src/clean.py": "print('nothing of anyone here')\n",
        },
    )
    found = privacy.hits(tmp_path, names, PRIVATE)
    assert found == [
        "docs/notes.md:3: private string number 1",
        "runs/one.json:1: private string number 1",
        "runs/one.json:1: private string number 2",
    ]
    assert not [line for line in found for entry in PRIVATE if entry.lower() in line.lower()]


def test_the_owners_own_document_is_left_alone_and_a_listed_file_that_is_gone_is_skipped(
    tmp_path: Path,
) -> None:
    exempt = next(iter(privacy.EXEMPT))
    names = a_project(tmp_path, {exempt: "By Jordan Example.\n"})
    assert privacy.hits(tmp_path, [*names, "deleted/but-still-listed.md"], PRIVATE) == []


def test_the_list_is_one_string_a_line_and_a_missing_list_is_empty(tmp_path: Path) -> None:
    path = tmp_path / "private-strings.txt"
    assert privacy.private_strings(path) == []
    path.write_text("# who\nJordan Example\n\n jexample@example.org \n", encoding="utf-8")
    assert privacy.private_strings(path) == PRIVATE
