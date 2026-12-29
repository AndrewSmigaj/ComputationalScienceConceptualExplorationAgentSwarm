"""The interfaces between the suite's rules and the outside: each has a real form and a stand-in for tests."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol

from suite.domain.asking import Answer, Carrier, Question, RunRecord


class ModelRunner(Protocol):
    """Carries one question to one model and brings back whatever came of it. It never raises for a failed
    question: the answer's `error` says what went wrong, and `raw` keeps what was printed."""

    @property
    def carrier(self) -> Carrier:
        """What this way of carrying a question adds to a clean start by its own doing."""
        ...

    def ask(self, question: Question, model_name: str) -> Answer: ...


class Ledger(Protocol):
    """The one log of questions to models."""

    def write(self, record: RunRecord) -> None: ...

    def records(self) -> Sequence[RunRecord]:
        """Every question that was really tried, oldest first; dry runs are not among them."""
        ...

    def taken(self, record_id: str) -> bool: ...
