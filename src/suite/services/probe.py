"""The clean-start test: ask a model what it was shown at start-up, and judge the answer."""

from __future__ import annotations

from dataclasses import dataclass

from suite.domain import cleanstart
from suite.domain.asking import RunRecord, Status
from suite.services.door import Door


@dataclass(frozen=True)
class CleanStart:
    """The outcome of the clean-start test for one model."""

    record: RunRecord
    account: cleanstart.Shown | None
    findings: tuple[str, ...]  # the door's findings, then those from the model's own account

    @property
    def clean(self) -> bool:
        return self.record.status is Status.ANSWERED and not self.findings


def check_clean_start(door: Door, model_key: str, yes_id: str, *, dry_run: bool = False) -> CleanStart:
    """Ask a model what it was shown at start-up, and judge the answer."""
    return judge_clean_start(door, door.ask(cleanstart.question(model_key), yes_id, dry_run=dry_run))


def judge_clean_start(door: Door, record: RunRecord) -> CleanStart:
    """Judge a clean-start record, new or stored, by the rules as they stand. Nothing is sent."""
    if record.answer is None or record.status is not Status.ANSWERED:
        return CleanStart(record, None, door.findings(record))
    account = cleanstart.read(record.answer)
    return CleanStart(
        record, account, (*door.findings(record), *cleanstart.findings(account, door.runner.carrier))
    )
