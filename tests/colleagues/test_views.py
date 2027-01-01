"""Guards: what a colleague is shown of an opening. Its log, its ideas in words, the library's index only."""

from __future__ import annotations

from suite.colleagues.views import Shown, ideas_in_words, index_of, shown
from tests.project import IDEAS, LIBRARY


def test_the_ideas_are_put_in_words_with_every_field_that_says_something_of_an_idea() -> None:
    words = ideas_in_words(IDEAS)
    assert words.startswith(
        "2 ideas of run 1 (2026-01-02) on: Widgets\nDomains the owner gave: clockwork and its gears\n"
    )
    assert (
        "Status words, typed by hand: checked, partly checked, by hand, cited, idea only, dead end\n" in words
    )
    assert "\n\nI-2. Bound the gears\n  status: checked; candidate, rank 2 (made up)\n" in words
    assert "\n  made by: run 1, step 1\n" in words and "\n  made by: run 1, step 2\n" in words
    assert "\n  statement: Bound the gears\n" in words and "\n  statement: Count the gears\n" in words
    for line in (
        "  operators: an operator",
        "  frames: clockwork (a frame)",
        "  result: Done.",
        "  trust: as typed",
        "  known: not looked up",
        "  evidence: count.py",
        "  next check (none): none",
    ):
        assert words.count(f"\n{line}") == 2
    # What the file says of itself and not of an idea is left out.
    assert "none\nDomains" not in words and "version" not in words


def test_the_index_is_the_librarys_page_from_its_index_on() -> None:
    index = index_of(LIBRARY)
    assert index.startswith("| Entry | Reach for it when |") and index.endswith("small enough to count |")
    assert "How an agent uses it" not in index
    assert index_of("# A page\n\nNo index here.\n") == ""
    assert index_of("# A page\n\nSee the part headed ## Index\nbelow.\n") == ""


def test_a_colleague_is_shown_the_logs_the_ideas_and_the_index_and_what_is_missing_is_empty() -> None:
    whole = shown(("# A log\n\nSome words.\n", "# A second log\n"), IDEAS, LIBRARY)
    assert whole == Shown(
        log="# A log\n\nSome words.\n\n# A second log",
        ideas=ideas_in_words(IDEAS),
        techniques=index_of(LIBRARY),
    )
    assert shown((), None, None) == Shown()
