"""The clean-start test: ask a model what it was shown at start-up, and judge the answer."""

from __future__ import annotations

from dataclasses import dataclass

from suite.domain import cleanstart
from suite.domain.asking import RunRecord, Status
from suite.services.door import Door

CLEAN = "clean"
NOT_CLEAN = "not clean"
UNCONFIRMED = "clean by the run's own record; the model's account does not confirm it"
NO_ANSWER = "no answer"


@dataclass(frozen=True)
class CleanStart:
    """The outcome of the clean-start test for one model. It rests on two kinds of evidence: what the run
    itself reports (the tools and servers it started with, the tokens it read), and the model's own account
    of what it was shown, which a model may decline to give."""

    record: RunRecord
    account: cleanstart.Shown | None
    by_the_run: tuple[str, ...]  # the door's findings
    by_its_account: tuple[str, ...] = ()  # those from the model's own account

    @property
    def findings(self) -> tuple[str, ...]:
        return (*self.by_the_run, *self.by_its_account)

    @property
    def clean(self) -> bool:
        return self.verdict == CLEAN

    @property
    def verdict(self) -> str:
        if self.record.status is not Status.ANSWERED:
            return NO_ANSWER
        if self.by_the_run:
            return NOT_CLEAN
        return UNCONFIRMED if self.by_its_account else CLEAN


def check_clean_start(door: Door, model_key: str, yes_id: str, *, dry_run: bool = False) -> CleanStart:
    """Ask a model what it was shown at start-up, and judge the answer."""
    return judge_clean_start(door, door.ask(cleanstart.question(model_key), yes_id, dry_run=dry_run))


def judge_clean_start(door: Door, record: RunRecord) -> CleanStart:
    """Judge a clean-start record, new or stored, by the rules as they stand. Nothing is sent."""
    if record.answer is None or record.status is not Status.ANSWERED:
        return CleanStart(record, None, door.findings(record))
    account = cleanstart.read(record.answer)
    return CleanStart(
        record, account, door.findings(record), cleanstart.findings(account, door.runner.carrier)
    )
