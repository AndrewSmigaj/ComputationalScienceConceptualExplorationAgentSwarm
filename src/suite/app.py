"""The one place where the suite's parts are joined to real files and real programs."""

from __future__ import annotations

import os
import shutil
import tempfile
from datetime import datetime
from functools import cached_property
from pathlib import Path

from suite.checks.commands import Commands
from suite.checks.lean import LeanRunner
from suite.checks.runner import Runners
from suite.checks.script import ScriptRunner
from suite.models.claude_code import ClaudeCode
from suite.ports import CheckedClaimSets
from suite.services.checking import Checking, Standings
from suite.services.critique import Critique
from suite.services.desk import ClaudesDesk, OwnersDesk
from suite.services.desk import line as desk_line
from suite.services.door import Door
from suite.services.lab import Lab
from suite.services.looks import Looks
from suite.services.rounds import Rounds
from suite.services.searching import Searching
from suite.services.sourcing import Sourcing
from suite.services.status import Status
from suite.services.texts import Keeper, Texts
from suite.services.tracing import Tracing
from suite.store import settings
from suite.store.claimsets import FileClaimSets
from suite.store.desk import FileDesk
from suite.store.experiments import FileExperiments
from suite.store.hub import FileHubLooks
from suite.store.kept import FileKept
from suite.store.ledger import FileLedger
from suite.store.library import FileLibrary
from suite.store.manual import FileManual, RememberedManual
from suite.store.remembered import RememberedClaimSets, RememberedHubLooks
from suite.store.runs import FileRuns, RememberedRuns
from suite.store.waiting import FileWaiting, RememberedWaiting
from suite.views.pages import Pages

LAUNCHER = "python3 tools/devenv.py run suite"
# Every folder directly under one of these is a claim set: the openings.
CLAIM_SET_PARENTS = ("tasks",)
# These folders are claim sets themselves: the critic lab's items, and apart from them their answer key with
# its checks. The lab's other folder is not one: it holds the lab's experiments, one file each.
LAB_CLAIM_SETS = ("critic-lab/planted", "critic-lab/keys")
EXPERIMENTS = "critic-lab/experiments"
# Every question that was put to a model: one file a question.
RUNS = "runs"
# The technique library: one page a technique, and one page that lists them all.
LIBRARY = "docs/techniques"
# The owner's manual of exploration techniques: the search's techniques are read from it, by their codes.
MANUAL = "docs/conceptual_exploration_field_manual.md"
# The copies of the sources that were opened: other people's work, kept here and left out of the history.
KEPT_SOURCES = "data/sources"
# What each look at the hub found. Looking is Claude's to do; the suite only keeps what was found.
HUB_LOOKS = "hub/looks.json"
# The owner's desk: what they keep, send, stop and take back on the pages. It lies in the suite's own folder
# on the Linux side, never in the project's, which is a public repository.
DESK = "desk"
# What waits for the owner's word, in Claude's wording: the questions, never the owner's answers.
QUESTIONS = "desk/questions.json"
# How long one look at an opening's folder answers the pages for, in seconds: one page asks an opening a
# dozen things, and a look at every file of a folder on the Windows drive takes a sixteenth of a second.
SETTLED = 1.0
# What a model's title begins with in config/models.toml; the pages name a model without it.
MAKER = "Claude "
# A Lean compile against the whole library takes about two minutes here; this is where it is given up.
LEAN_SECONDS = 900


class NotSetUp(Exception):
    """The suite was started without what it needs; the message says how to start it."""


def places() -> tuple[Path, Path]:
    """The project's folder and the suite's own folder on the Linux side, as the launcher hands them over."""
    try:
        return Path(os.environ["SUITE_ROOT"]), Path(os.environ["SUITE_HOME"])
    except KeyError as missing:
        raise NotSetUp(f"{missing.args[0]} is not set. Start the suite with: {LAUNCHER} ...") from None


def now() -> datetime:
    return datetime.now().astimezone()


def door(root: Path, home: Path) -> Door:
    config = root / "config"
    programs = settings.programs(config / "programs.toml")
    claude = shutil.which(programs["claude"])
    if claude is None:
        raise NotSetUp(f"the program '{programs['claude']}' (config/programs.toml) is not on the PATH")
    return Door(
        runner=ClaudeCode(
            program=claude,
            home=str(Path.home()),
            # Not under the home folder: nothing in the path a model could be shown names the owner.
            clean_room=Path(tempfile.gettempdir()) / "suite-clean-room",
        ),
        ledger=FileLedger(root / RUNS),
        models=settings.models(config / "models.toml"),
        yeses=settings.yeses(config / "yes.toml"),
        private=settings.private_strings(home / "private-strings.txt"),
        now=lambda: datetime.now().astimezone(),
    )


def checking(root: Path, home: Path, claim_sets: CheckedClaimSets) -> Checking:
    programs = settings.programs(root / "config" / "programs.toml")
    timeout = shutil.which(programs["timeout"])
    if timeout is None:
        raise NotSetUp(f"the program '{programs['timeout']}' (config/programs.toml) is not on the PATH")
    commands = Commands(timeout=timeout, mlock=shutil.which(programs["mlock"]))
    return Checking(
        claim_sets=claim_sets,
        # A check whose own program is missing is reported as one that could not run, when it is run.
        runner=Runners(
            lean=LeanRunner(root, commands, og=programs["og"], seconds=LEAN_SECONDS),
            script=ScriptRunner(root, commands, python=programs["python"]),
        ),
        private=settings.private_strings(home / "private-strings.txt"),
        now=lambda: datetime.now().astimezone(),
    )


class Suite:
    """What a face works with. Each part is made when it is first asked for, so a command that only reads
    records needs none of the programs a question to a model needs."""

    def __init__(self, root: Path, home: Path) -> None:
        self.root, self.home = root, home

    @cached_property
    def door(self) -> Door:
        return door(self.root, self.home)

    @cached_property
    def claim_sets(self) -> FileClaimSets:
        return FileClaimSets(self.root, CLAIM_SET_PARENTS, LAB_CLAIM_SETS)

    @cached_property
    def checking(self) -> Checking:
        return checking(self.root, self.home, self.claim_sets)

    @cached_property
    def tracing(self) -> Tracing:
        return Tracing(self.claim_sets, self.checking.standing)

    @cached_property
    def sourcing(self) -> Sourcing:
        return Sourcing(self.claim_sets, FileKept(self.root / KEPT_SOURCES))

    @cached_property
    def status(self) -> Status:
        return Status(self.claim_sets, self.checking.standing)

    @cached_property
    def critique(self) -> Critique:
        return Critique(self.claim_sets, self.door)

    @cached_property
    def rounds(self) -> Rounds:
        return Rounds(self.claim_sets, FileLibrary(self.root / LIBRARY), self.door)

    @cached_property
    def experiments(self) -> FileExperiments:
        return FileExperiments(self.root / EXPERIMENTS)

    @cached_property
    def lab(self) -> Lab:
        return Lab(self.experiments, self.claim_sets, self.critique)

    @cached_property
    def looks(self) -> Looks:
        # The kept runs are read straight from their folder, not through the door: saying which looks are
        # recorded needs none of the programs a question to a model needs.
        return Looks(self.claim_sets, self.experiments, FileLedger(self.root / RUNS))

    @cached_property
    def hub_looks(self) -> FileHubLooks:
        return FileHubLooks(self.root / HUB_LOOKS, HUB_LOOKS)

    @cached_property
    def desk_store(self) -> FileDesk:
        return FileDesk(
            self.home / DESK, self.root, line=lambda on_desk: desk_line(on_desk, f"{LAUNCHER} desk")
        )

    @cached_property
    def questions(self) -> FileWaiting:
        return FileWaiting(self.root / QUESTIONS, QUESTIONS)

    @cached_property
    def owners_desk(self) -> OwnersDesk:
        """The owner's side, for the pages. No command of the command line is handed it."""
        return OwnersDesk(self.desk_store, now)

    @cached_property
    def claudes_desk(self) -> ClaudesDesk:
        """Claude's side, for the command line. No page is handed it."""
        return ClaudesDesk(self.desk_store, now)

    @cached_property
    def private(self) -> tuple[str, ...]:
        return tuple(settings.private_strings(self.home / "private-strings.txt"))

    @cached_property
    def texts(self) -> Texts:
        """The texts on their way out, for the command line: everything is read afresh at each question."""
        return Texts(
            openings=self.claim_sets,
            standings=Standings(self.claim_sets).of,
            hub_looks=self.hub_looks,
            desk=self.desk_store,
            private=self.private,
            now=now,
        )

    @cached_property
    def searching(self) -> Searching:
        """The runs of the search, for the command line: Claude begins and writes their steps here."""
        return Searching(
            openings=self.claim_sets,
            desk=self.desk_store,
            manual=FileManual(self.root / MANUAL),
            today=lambda: now().date(),
        )

    @cached_property
    def text_keeper(self) -> Keeper:
        """What Claude writes down about a text, for the command line. No page is handed it."""
        return Keeper(self.claim_sets, now)

    @cached_property
    def pages(self) -> Pages:
        # A page reads, and records the owner's word: so the pages are handed only what reads (the
        # openings as their folders hold them, where their checks stand, the looks at the hub, the desk
        # as it lies) and the owner's side of the desk. Neither the door to other models, nor anything
        # that runs a check, nor Claude's side of the desk is made for them. What is read from the
        # project's folder is kept in mind between two requests.
        files = FileClaimSets(self.root, CLAIM_SET_PARENTS)
        openings = RememberedClaimSets(files, self.root, standings=Standings(files).of, settled=SETTLED)
        hub_looks = RememberedHubLooks(self.hub_looks, self.root / HUB_LOOKS)
        texts = Texts(
            openings=openings,
            standings=openings.standings,
            hub_looks=hub_looks,
            desk=self.desk_store,
            private=self.private,
            now=now,
        )
        questions = RememberedWaiting(self.questions, self.root / QUESTIONS)
        # Of the log of questions to other models the pages are handed a reader that takes from each
        # record when it was asked, of which model and in which role, and opens nothing a model printed.
        models = settings.models(self.root / "config" / "models.toml")
        return Pages(
            openings=openings,
            hub_looks=hub_looks,
            texts=texts,
            desk=self.owners_desk,
            questions=questions,
            standings=openings.standings,
            runs=RememberedRuns(FileRuns(self.root / RUNS, RUNS), self.root / RUNS),
            titles={one.name: one.title.removeprefix(MAKER) for one in models.values()},
            manual=RememberedManual(FileManual(self.root / MANUAL), self.root / MANUAL),
        )
