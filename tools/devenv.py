"""Knows where this project's Python environment and caches live, and runs programs from there.

The project's folder is on the Windows drive, where each file access is many times slower than on the Linux
side. So the environment (thousands of small files) and every cache live at ~/.local/state/suite/pnp/, and
this file is the one place that says so.

    python3 tools/devenv.py sync               create or update the environment from uv.lock
    python3 tools/devenv.py run <program> ...  run a program of the environment (suite, python, pytest, ...)

Everything in tools/ is started by the system's Python (3.10 or later) and uses the standard library only.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOME = Path(os.environ.get("SUITE_HOME") or Path.home() / ".local" / "state" / "suite" / "pnp")
VENV = HOME / "venv"
CACHE = HOME / "cache"


def environ() -> dict[str, str]:
    """The variables a program of this project runs with: where the environment and each cache are."""
    env = dict(os.environ)
    env.update(
        SUITE_ROOT=str(ROOT),
        SUITE_HOME=str(HOME),
        UV_PROJECT_ENVIRONMENT=str(VENV),
        PYTHONPYCACHEPREFIX=str(CACHE / "pycache"),
        RUFF_CACHE_DIR=str(CACHE / "ruff"),
        MYPY_CACHE_DIR=str(CACHE / "mypy"),
    )
    pytest_cache = f"-o cache_dir={CACHE / 'pytest'}"
    env["PYTEST_ADDOPTS"] = " ".join(
        part for part in (os.environ.get("PYTEST_ADDOPTS"), pytest_cache) if part
    )
    return env


def program(name: str) -> str:
    """The full path of one of the environment's programs; stops with the remedy when it is not there."""
    path = VENV / "bin" / name
    if not path.exists():
        raise SystemExit(
            f"{name} is not in the environment at {VENV}. Create it: python3 tools/devenv.py sync"
        )
    return str(path)


def main(argv: list[str]) -> int:
    if argv[:1] == ["sync"] and len(argv) == 1:
        return subprocess.call(["uv", "sync"], cwd=ROOT, env=environ())
    if argv[:1] == ["run"] and len(argv) > 1:
        path = program(argv[1])
        os.execve(path, [path, *argv[2:]], environ())
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
