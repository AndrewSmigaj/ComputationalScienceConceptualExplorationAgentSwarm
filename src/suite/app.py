"""The one place where the suite's parts are joined to real files and real programs."""

from __future__ import annotations

import os
import shutil
import tempfile
from datetime import datetime
from functools import cached_property
from pathlib import Path

from suite.models.claude_code import ClaudeCode
from suite.services.door import Door
from suite.store import settings
from suite.store.claimsets import FileClaimSets
from suite.store.ledger import FileLedger

LAUNCHER = "python3 tools/devenv.py run suite"
# The folders of the project whose sub-folders are claim sets.
CLAIM_SET_FOLDERS = ("tasks",)


class NotSetUp(Exception):
    """The suite was started without what it needs; the message says how to start it."""


def places() -> tuple[Path, Path]:
    """The project's folder and the suite's own folder on the Linux side, as the launcher hands them over."""
    try:
        return Path(os.environ["SUITE_ROOT"]), Path(os.environ["SUITE_HOME"])
    except KeyError as missing:
        raise NotSetUp(f"{missing.args[0]} is not set. Start the suite with: {LAUNCHER} ...") from None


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
        ledger=FileLedger(root / "runs"),
        models=settings.models(config / "models.toml"),
        yeses=settings.yeses(config / "yes.toml"),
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
        return FileClaimSets(self.root, CLAIM_SET_FOLDERS)
