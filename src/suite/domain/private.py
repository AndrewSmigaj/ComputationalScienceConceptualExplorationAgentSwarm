"""The owner's private strings: finding them in a text and taking them out before anything is written down.

The list itself is never in the project. It is handed in from outside it, and nothing here prints an entry:
a private string is named by its number in the list."""

from __future__ import annotations

from collections.abc import Sequence

from suite.domain.shapes import Record, map_strings

MARK = "[private]"


def hits(text: str, private: Sequence[str]) -> list[tuple[int, int]]:
    """Where `text` contains a private string: (its number in the list from 1, the character position)."""
    lowered = text.lower()
    return [
        (number, lowered.index(entry.lower()))
        for number, entry in enumerate(private, start=1)
        if entry and entry.lower() in lowered
    ]


def redact(text: str, private: Sequence[str]) -> str:
    """`text` with every private string replaced, whatever its capitals."""
    for entry in sorted((e for e in private if e), key=len, reverse=True):
        lowered, needle, kept, at = text.lower(), entry.lower(), [], 0
        while (found := lowered.find(needle, at)) >= 0:
            kept += [text[at:found], MARK]
            at = found + len(needle)
        text = "".join([*kept, text[at:]])
    return text


def redacted[Shape: Record](record: Shape, private: Sequence[str]) -> Shape:
    """The record as it may be written down: no private string anywhere in it."""
    cleaned = map_strings(record.model_dump(mode="json"), lambda text: redact(text, private))
    return type(record).model_validate(cleaned)
