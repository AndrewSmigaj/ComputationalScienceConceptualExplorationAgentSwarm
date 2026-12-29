"""The ideas of an exploration run, as ideas.json holds them.

Its shape is a draft that waits for the owner's decision, so the file carries no version and is read as it
stands (version 0): nothing here changes it."""

from __future__ import annotations

from suite.domain.shapes import Record


class Idea(Record):
    id: str
    title: str
    operators: tuple[str, ...]
    frames: tuple[str, ...]
    statement: str
    result: str
    status: str  # typed by hand: one of the file's status words
    trust: tuple[str, ...]
    known: str
    evidence: tuple[str, ...]
    next_check: str
    next_cost: str
    rank: int
    rank_reason: str


class Ideas(Record):
    """ideas.json."""

    opening: str
    hub: str
    title: str
    run: int
    date: str
    shape: str
    frames: tuple[str, ...]
    status_words: tuple[str, ...]
    ranking: str
    ideas: tuple[Idea, ...]
