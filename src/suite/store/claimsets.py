"""Claim sets as folders of files."""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from pathlib import Path

from suite.domain.checks import ChecksFile, Result, fingerprint
from suite.domain.claims import ClaimsFile
from suite.domain.claimsets import ClaimSet
from suite.domain.explorations import Exploration, log_steps
from suite.domain.ideas import Ideas
from suite.domain.keys import Key
from suite.domain.numbers import Sources
from suite.domain.openings import Opening
from suite.domain.readings import Readings
from suite.domain.references import Reference, ReferencesFile
from suite.domain.reviews import Review, ReviewsFile
from suite.domain.rounds import Round
from suite.domain.shapes import Broken, Record, line, read_as, written
from suite.domain.texts import Text
from suite.store.files import write_whole

CLAIMS, CHECKS, IDEAS, REVIEWS = "claims.json", "checks.json", "ideas.json", "reviews.json"
KEY = "key.json"
# What an opening is called.
OPENING = "opening.json"
# The sources that were opened, with the passages kept from each.
REFERENCES = "references.json"
# Claude's plain words about the opening, each tied to what it reads.
READINGS = "readings.json"
RESULTS = "checks/results.jsonl"
# The declared sources of the numbers of a text: findings/<name>.sources.json
FINDINGS, SOURCES = "findings/", ".sources.json"
# One colleague round a file: colleagues/<id>.json
ROUNDS = "colleagues/"
# One run of the exploration a file: exploration/run-<n>.json
RUNS, RUN = "exploration/", "run-{n}.json"
# One text on its way out a folder: hand-in/<name>/text.json
TEXTS, TEXT = "hand-in/", "/text.json"
NOT_RECORDS = "__pycache__"


def headings_of(markdown: str) -> tuple[str, ...]:
    lines = (line.strip() for line in markdown.splitlines())
    return tuple(line.lstrip("#").strip() for line in lines if line.startswith("#"))


def _is_a_round(name: str) -> bool:
    return name.startswith(ROUNDS) and name.endswith(".json") and "/" not in name[len(ROUNDS) :]


def _is_a_run(name: str) -> bool:
    return name.startswith(RUNS) and name.endswith(".json") and "/" not in name[len(RUNS) :]


def _is_a_text(name: str) -> bool:
    return name.startswith(TEXTS) and name.endswith(TEXT) and "/" not in name[len(TEXTS) : -len(TEXT)]


class FileClaimSets:
    """The claim sets of a project: every folder directly under one of `parents`, and each folder that is
    `named`. Each is known by its path from the project's folder."""

    def __init__(self, root: Path, parents: Sequence[str], named: Sequence[str] = ()) -> None:
        self.root = root
        self.parents = tuple(parents)
        self.named = tuple(named)

    def ids(self) -> list[str]:
        under = (
            folder
            for parent in self.parents
            if (self.root / parent).is_dir()
            for folder in (self.root / parent).iterdir()
        )
        folders = {*under, *(self.root / name for name in self.named)}
        return sorted(folder.relative_to(self.root).as_posix() for folder in folders if folder.is_dir())

    def load(self, claim_set_id: str) -> ClaimSet:
        folder = self.root / claim_set_id
        if claim_set_id not in self.ids():
            raise Broken(f"there is no claim set '{claim_set_id}'")
        files = frozenset(
            path.relative_to(folder).as_posix()
            for path in folder.rglob("*")
            if path.is_file() and NOT_RECORDS not in path.parts and not path.name.startswith(".")
        )
        claims = self._read(ClaimsFile, folder, CLAIMS)
        checks = self._read(ChecksFile, folder, CHECKS)
        reviews = self._read(ReviewsFile, folder, REVIEWS)
        references = self._read(ReferencesFile, folder, REFERENCES)
        runs = sorted((self._run(folder, name) for name in files if _is_a_run(name)), key=lambda one: one.run)
        return ClaimSet(
            id=claim_set_id,
            claims=() if claims is None else claims.claims,
            checks=() if checks is None else checks.checks,
            results=self._results(claim_set_id),
            ideas=self._read(Ideas, folder, IDEAS),
            explorations=tuple(runs),
            told={run.run: self._told(folder, run) for run in runs if run.log in files},
            opening=self._read(Opening, folder, OPENING),
            reviews=() if reviews is None else reviews.reviews,
            rounds=tuple(self._round(folder, name) for name in sorted(files) if _is_a_round(name)),
            texts=tuple(self._text(folder, name) for name in sorted(files) if _is_a_text(name)),
            key=self._read(Key, folder, KEY),
            readings=self._read(Readings, folder, READINGS),
            references=() if references is None else references.references,
            sources={
                name: read_as(Sources, (folder / name).read_text(encoding="utf-8"), f"{claim_set_id}/{name}")
                for name in sorted(files)
                if name.startswith(FINDINGS) and name.endswith(SOURCES)
            },
            files=files,
            headings={
                name: headings_of((folder / name).read_text(encoding="utf-8"))
                for name in sorted(files)
                if name.endswith(".md")
            },
        )

    def write(self, claim_set: ClaimSet) -> None:
        """Write the claims and the declared checks of a claim set. Its ideas are written on their own
        (write_ideas)."""
        folder = self.root / claim_set.id
        write_whole(folder / CLAIMS, written(ClaimsFile(version=1, claims=claim_set.claims)))
        write_whole(folder / CHECKS, written(ChecksFile(version=1, checks=claim_set.checks)))

    def write_sources(self, claim_set_id: str, name: str, sources: Sources) -> None:
        """Write the declared sources of one text as findings/<name>.sources.json."""
        write_whole(self.root / claim_set_id / f"{FINDINGS}{name}{SOURCES}", written(sources))

    def write_references(self, claim_set_id: str, references: Sequence[Reference]) -> None:
        """Write the opened sources of a claim set as references.json."""
        held = ReferencesFile(version=1, references=tuple(references))
        write_whole(self.root / claim_set_id / REFERENCES, written(held))

    def write_ideas(self, claim_set_id: str, ideas: Ideas) -> None:
        """Write the record of ideas of a claim set as ideas.json."""
        write_whole(self.root / claim_set_id / IDEAS, written(ideas))

    def write_exploration(self, claim_set_id: str, run: Exploration) -> None:
        """Write the record of one run of the exploration as exploration/run-<its number>.json."""
        write_whole(self.root / claim_set_id / f"{RUNS}{RUN.format(n=run.run)}", written(run))

    def write_reviews(self, claim_set_id: str, reviews: Sequence[Review]) -> None:
        """Write the reviews of a claim set as reviews.json."""
        held = ReviewsFile(version=2, reviews=tuple(reviews))
        write_whole(self.root / claim_set_id / REVIEWS, written(held))

    def write_round(self, claim_set_id: str, held: Round) -> None:
        """Write one colleague round as colleagues/<its id>.json."""
        write_whole(self.root / claim_set_id / f"{ROUNDS}{held.id}.json", written(held))

    def write_text(self, claim_set_id: str, text: Text) -> None:
        """Write the record of one text on its way out as hand-in/<its name>/text.json."""
        write_whole(self.root / claim_set_id / f"{TEXTS}{text.name}{TEXT}", written(text))

    def text(self, claim_set_id: str, name: str) -> str | None:
        path = self.root / claim_set_id / name
        try:
            return path.read_text(encoding="utf-8") if path.is_file() else None
        except UnicodeDecodeError:
            return None

    def fingerprints(self, claim_set_id: str, names: Iterable[str]) -> dict[str, str]:
        folder = self.root / claim_set_id
        there = (name for name in names if (folder / name).is_file())
        return {name: fingerprint((folder / name).read_bytes()) for name in sorted(there)}

    def add_result(self, claim_set_id: str, result: Result) -> None:
        path = self.root / claim_set_id / RESULTS
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8", newline="\n") as results:
            results.write(line(result))

    def _results(self, claim_set_id: str) -> tuple[Result, ...]:
        path = self.root / claim_set_id / RESULTS
        if not path.exists():
            return ()
        lines = enumerate(path.read_text(encoding="utf-8").splitlines(), start=1)
        return tuple(
            read_as(Result, text, f"{claim_set_id}/{RESULTS}, line {number}")
            for number, text in lines
            if text.strip()
        )

    def _round(self, folder: Path, name: str) -> Round:
        held = self._read(Round, folder, name)
        assert held is not None  # the file was just listed
        if f"{ROUNDS}{held.id}.json" != name:
            where = f"{folder.relative_to(self.root).as_posix()}/{name}"
            raise Broken(f"{where} holds the round '{held.id}'; a round's file is named by its id")
        return held

    def _run(self, folder: Path, name: str) -> Exploration:
        held = self._read(Exploration, folder, name)
        assert held is not None  # the file was just listed
        if f"{RUNS}{RUN.format(n=held.run)}" != name:
            where = f"{folder.relative_to(self.root).as_posix()}/{name}"
            raise Broken(f"{where} holds run {held.run}; a run's file is named by its number")
        return held

    @staticmethod
    def _told(folder: Path, run: Exploration) -> dict[int, str]:
        """What a run's log tells of each of its steps; nothing where the file is no text."""
        try:
            return log_steps((folder / run.log).read_text(encoding="utf-8"), run.log_section)
        except UnicodeDecodeError:
            return {}

    def _text(self, folder: Path, name: str) -> Text:
        held = self._read(Text, folder, name)
        assert held is not None  # the file was just listed
        if f"{TEXTS}{held.name}{TEXT}" != name:
            where = f"{folder.relative_to(self.root).as_posix()}/{name}"
            raise Broken(f"{where} holds the text '{held.name}'; a text's folder is named by its name")
        return held

    def _read[Shape: Record](self, shape: type[Shape], folder: Path, name: str) -> Shape | None:
        path = folder / name
        if not path.exists():
            return None
        return read_as(
            shape, path.read_text(encoding="utf-8"), f"{folder.relative_to(self.root).as_posix()}/{name}"
        )
