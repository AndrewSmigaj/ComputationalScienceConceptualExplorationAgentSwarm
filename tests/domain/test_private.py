"""Guards: private strings are found whatever their capitals and are gone from anything written down."""

from __future__ import annotations

from suite.domain.private import MARK, hits, redact, redacted
from tests.support import PRIVATE, a_start, an_answer


def test_a_private_string_is_found_by_its_number_in_the_list() -> None:
    assert hits("Sent by JEXAMPLE@example.org from here.", PRIVATE) == [(2, 8)]
    assert hits("Nothing here.", PRIVATE) == []


def test_private_strings_are_replaced_whatever_their_capitals() -> None:
    text = "From JORDAN EXAMPLE (jexample@example.org), in /home/jexample/x and /HOME/JEXAMPLE/y."
    assert redact(text, PRIVATE) == f"From {MARK} ({MARK}), in {MARK}/x and {MARK}/y."
    assert redact("Nothing here.", PRIVATE) == "Nothing here."


def test_an_answer_is_written_down_without_private_strings_anywhere_in_it() -> None:
    answer = an_answer(
        raw='{"cwd": "/home/jexample/room"}',
        text="Dear Jordan Example,",
        structured={"notes": ["see /home/jexample/a"], "/home/jexample": 1},
        start=a_start(plugins=("/home/jexample/plugin",)),
    )
    written = redacted(answer, PRIVATE)
    assert hits(written.model_dump_json(), PRIVATE) == []
    assert written.text == f"Dear {MARK},"
    assert written.structured == {"notes": [f"see {MARK}/a"], MARK: 1}
    assert redacted(an_answer(), PRIVATE) == an_answer()
