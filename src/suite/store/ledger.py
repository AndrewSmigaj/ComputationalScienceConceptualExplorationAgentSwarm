"""The log of questions to models: one file a question in `runs/`.

Two things are kept apart and out of the project's history. A dry run (`runs/previews/`) is something to read
before sending, not a record of anything done, and never counts toward what a yes has used. What the carrying
program printed word for word (`runs/raw/`) holds session ids and account details, so it stays on this
computer; the record has everything read out of it.
"""

from __future__ import annotations

from pathlib import Path

from suite.domain.asking import RunRecord, Status
from suite.store.files import write_whole

PREVIEWS, RAW = "previews", "raw"


class FileLedger:
    def __init__(self, folder: Path) -> None:
        self.folder = folder

    def write(self, record: RunRecord) -> None:
        folder = self.folder / PREVIEWS if record.status is Status.DRY_RUN else self.folder
        if record.answer is not None and record.answer.raw:
            write_whole(self._raw(record.id), record.answer.raw)
        text = record.model_dump_json(indent=2, exclude={"answer": {"raw"}})
        write_whole(folder / f"{record.id}.json", text + "\n")

    def records(self) -> list[RunRecord]:
        files = sorted(self.folder.glob("*.json")) if self.folder.exists() else []
        return [
            self._with_raw(RunRecord.model_validate_json(path.read_text(encoding="utf-8"))) for path in files
        ]

    def record(self, record_id: str) -> RunRecord | None:
        path = self.folder / f"{record_id}.json"
        if not path.is_file():
            return None
        return self._with_raw(RunRecord.model_validate_json(path.read_text(encoding="utf-8")))

    def taken(self, record_id: str) -> bool:
        return any(
            (folder / f"{record_id}.json").exists() for folder in (self.folder, self.folder / PREVIEWS)
        )

    def _raw(self, record_id: str) -> Path:
        return self.folder / RAW / f"{record_id}.txt"

    def _with_raw(self, record: RunRecord) -> RunRecord:
        raw = self._raw(record.id)
        if record.answer is None or not raw.exists():
            return record
        answer = record.answer.model_copy(update={"raw": raw.read_text(encoding="utf-8")})
        return record.model_copy(update={"answer": answer})
