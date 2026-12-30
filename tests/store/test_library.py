"""Guards: the technique library on disk. Its one page that lists the techniques is read; none is none."""

from __future__ import annotations

from pathlib import Path

from suite.colleagues.views import index_of
from suite.store.library import FileLibrary

PROJECT = Path(__file__).resolve().parents[2]


def test_the_page_is_read_when_it_is_there_and_is_none_when_it_is_not(tmp_path: Path) -> None:
    assert FileLibrary(tmp_path / "techniques").page() is None
    (tmp_path / "techniques").mkdir()
    assert FileLibrary(tmp_path / "techniques").page() is None
    (tmp_path / "techniques" / "README.md").write_text("# Techniques\n", encoding="utf-8")
    assert FileLibrary(tmp_path / "techniques").page() == "# Techniques\n"


def test_the_real_library_has_an_index_a_colleague_can_be_shown() -> None:
    page = FileLibrary(PROJECT / "docs" / "techniques").page()
    assert page is not None
    index = index_of(page)
    assert index.startswith("| Entry | Origin | Trust | Reach for it when |")
    # Every technique's own page is a line of it, and what tells our agents how to use the library is not.
    entries = [path.stem for path in (PROJECT / "docs" / "techniques").glob("*.md") if path.stem != "README"]
    assert entries and all(f"({name}.md)" in index for name in entries)
    assert "How an agent uses it" not in index and "What is not here yet" in index
