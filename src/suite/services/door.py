"""The one door to other models: asking, writing down, and cleaning what was written."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import datetime

from suite.domain.asking import (
    Model,
    Question,
    RunRecord,
    Status,
    Yes,
    estimate,
    read_again,
    start_findings,
    uncovered,
    unsendable,
)
from suite.domain.private import redacted
from suite.ports import Ledger, ModelRunner


class Refused(Exception):
    """The door will not send a question. The message says why, and never repeats a private string."""


@dataclass(frozen=True)
class Door:
    """The one way a question reaches another model. It refuses what no yes of the owner's covers and what
    holds a private string, writes every question down, and judges whether each start was clean."""

    runner: ModelRunner
    ledger: Ledger
    models: Mapping[str, Model]
    yeses: Mapping[str, Yes]
    private: tuple[str, ...]
    now: Callable[[], datetime]

    def ask(self, question: Question, yes_id: str = "", *, dry_run: bool = False) -> RunRecord:
        """Send one question and write down what came of it. A dry run sends nothing and writes the question
        where it can be read first; it needs no yes, because it is what a yes is asked for with."""
        if not self.private:
            raise Refused(
                "the list of private strings is missing or empty, so nothing can be checked against it"
            )
        model = self.models.get(question.model)
        reason = unsendable(question, model, self.private)
        if reason is None and not dry_run:
            reason = self.uncovered(question, yes_id)
        if reason or model is None:
            raise Refused(reason)
        at = self.now()
        record = RunRecord(
            id=self._free_id(f"{at:%Y%m%d-%H%M%S}-{question.role.value}-{question.model}"),
            at=at.isoformat(timespec="seconds"),
            status=Status.DRY_RUN,
            question=question,
            model_name=model.name,
            yes=yes_id,
            estimate=estimate(question, self.runner.carrier),
        )
        if not dry_run:
            answer = self.runner.ask(question, model.name)
            record = record.model_copy(
                update={
                    "status": Status.FAILED if answer.error else Status.ANSWERED,
                    "answer": redacted(answer, self.private),
                }
            )
        self.ledger.write(record)
        return record

    def read_again(self, run_id: str) -> RunRecord:
        """Read a stored run anew from what the program printed for it, by the rules as they stand, and
        write the record down in the place of the old one. Nothing is sent. Only where that output was
        kept, which is on the computer the question was asked from."""
        record = next((one for one in self.ledger.records() if one.id == run_id), None)
        if record is None:
            raise Refused(f"there is no run '{run_id}' in the log of questions")
        if record.answer is None or not record.answer.raw:
            raise Refused(
                f"the run '{run_id}' cannot be read again:"
                " what the program printed for it is not on this computer"
            )
        reading = redacted(self.runner.read(record.answer.raw), self.private)
        again = read_again(record, reading)
        self.ledger.write(again)
        return again

    def uncovered(self, question: Question, yes_id: str) -> str | None:
        """Why this question would not be sent as things stand, or None when the yes named covers it."""
        return uncovered(question, self.yeses.get(yes_id), self.ledger.records(), self.runner.carrier)

    def findings(self, record: RunRecord) -> tuple[str, ...]:
        """Why this record's start was not clean, by the rules as they stand; empty for a clean start."""
        return start_findings(record, self.runner.carrier)

    def _free_id(self, wanted: str) -> str:
        candidates = (wanted if n == 1 else f"{wanted}-{n}" for n in range(1, 1000))
        return next(candidate for candidate in candidates if not self.ledger.taken(candidate))


def remove_private_strings(ledger: Ledger, private: tuple[str, ...]) -> list[str]:
    """Rewrite every record whose answer holds a private string, for when the list has grown since it was
    written. Gives the ids of the records it rewrote."""
    rewritten = []
    for record in ledger.records():
        if record.answer is None:
            continue
        cleaned = redacted(record.answer, private)
        if cleaned != record.answer:
            ledger.write(record.model_copy(update={"answer": cleaned}))
            rewritten.append(record.id)
    return rewritten
