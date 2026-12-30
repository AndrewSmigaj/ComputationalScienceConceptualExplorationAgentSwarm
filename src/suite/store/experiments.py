"""The critic lab's experiments as files: one experiment a file, <id>.json, in one folder."""

from __future__ import annotations

from pathlib import Path

from suite.domain.experiments import Experiment
from suite.domain.shapes import Broken, read_as, written
from suite.store.files import write_whole


class FileExperiments:
    def __init__(self, folder: Path) -> None:
        self.folder = folder

    def ids(self) -> list[str]:
        return sorted(path.stem for path in self.folder.glob("*.json")) if self.folder.is_dir() else []

    def load(self, experiment_id: str) -> Experiment:
        path = self._file(experiment_id)
        if experiment_id not in self.ids():
            raise Broken(f"there is no experiment '{experiment_id}' (there are: {', '.join(self.ids())})")
        experiment = read_as(Experiment, path.read_text(encoding="utf-8"), path.name)
        if experiment.id != experiment_id:
            raise Broken(f"{path.name} holds the experiment '{experiment.id}'; a file is named by its id")
        return experiment

    def write(self, experiment: Experiment) -> None:
        write_whole(self._file(experiment.id), written(experiment))

    def _file(self, experiment_id: str) -> Path:
        return self.folder / f"{experiment_id}.json"
