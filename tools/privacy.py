"""Checks that no file git would take holds one of the owner's private strings; the repository is public.

    python3 tools/privacy.py        list each file and line that holds one (by its number in the list, never
                                    the string itself); ends with code 1 if there is any

The list is the door's own, ~/.local/state/suite/pnp/private-strings.txt, and is in no repository. Where it is
missing (another person's copy of the project) the check says so and passes: it has nothing to compare with.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import devenv

# The owner's own document, under their own name.
EXEMPT = frozenset({"docs/conceptual_exploration_field_manual.md"})


def private_strings(path: Path) -> list[str]:
    if not path.exists():
        return []
    lines = (line.strip() for line in path.read_text(encoding="utf-8").splitlines())
    return [line for line in lines if line and not line.startswith("#")]


def files_git_would_take(root: Path) -> list[str]:
    listed = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
        cwd=root,
        capture_output=True,
        text=True,
        check=True,
    )
    return sorted(name for name in listed.stdout.split("\0") if name)


def hits(root: Path, names: list[str], private: list[str]) -> list[str]:
    """Each place a private string occurs, as `file:line: private string number N`, capitals ignored."""
    found = []
    wanted = [(number, entry.lower()) for number, entry in enumerate(private, start=1)]
    for name in names:
        path = root / name
        if name in EXEMPT or not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="replace").lower()
        for line_number, line in enumerate(text.splitlines(), start=1):
            found += [
                f"{name}:{line_number}: private string number {n}" for n, entry in wanted if entry in line
            ]
    return found


def main(argv: list[str]) -> int:
    if argv:
        print(__doc__, file=sys.stderr)
        return 2
    private = private_strings(devenv.HOME / "private-strings.txt")
    if not private:
        print(f"privacy: no list of private strings at {devenv.HOME}; nothing to compare with")
        return 0
    found = hits(devenv.ROOT, files_git_would_take(devenv.ROOT), private)
    for line in found:
        print(line, file=sys.stderr)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
