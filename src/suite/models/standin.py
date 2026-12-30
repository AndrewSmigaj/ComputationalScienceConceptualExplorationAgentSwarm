"""A stand-in for a model: it gives the answers it was handed and remembers what it was asked. It reads
what was printed as whatever reading it was handed for that text."""

from __future__ import annotations

from collections.abc import Sequence

from suite.domain.asking import NO_RESULT, Answer, Carrier, Question


class StandIn:
    def __init__(self, answers: Sequence[Answer], carrier: Carrier | None = None) -> None:
        self._answers = list(answers)
        self.carrier = carrier or Carrier()
        self.asked: list[tuple[Question, str]] = []
        self.readings: dict[str, Answer] = {}

    def ask(self, question: Question, model_name: str) -> Answer:
        self.asked.append((question, model_name))
        if not self._answers:
            return Answer(raw="", error="the stand-in has no answer left to give")
        return self._answers.pop(0)

    def read(self, printed: str) -> Answer:
        return self.readings.get(printed, Answer(raw=printed, error=NO_RESULT))
