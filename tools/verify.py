"""Runs one tier of this project's checks and records the result (the development protocol, section 2).

    python3 tools/verify.py --tier commit|step|plan|release

    commit   privacy, format, lint, types, the meta tests; the git pre-commit hook runs it
    step     the same, with the whole fast suite (it takes seconds, so it is never narrowed to an area)
    plan     the step tier, then the slow suite (real Lean compiles), the command-line tests, and the real
             records: they hold together, every declared check stands, every number has its source, every
             passage kept from an opened source is in the kept copy of that source
    release  the same as plan: no build leaves this computer yet

Every check of the tier runs even after one fails. The result goes to test-results/verify/<tier>.json and
<tier>.log. A step, plan or release tier that passes stamps the state of the code for the protocol's stop
gate. A check that uses real CPU goes through `mlock heavy`, each on its own, where this computer has it.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import time
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path

import devenv

ROOT = devenv.ROOT
RESULTS = ROOT / "test-results" / "verify"
STAMP = Path.home() / ".claude" / "skills" / "dev-protocol" / "hooks" / "stamp.py"
CODE = ("src", "tests", "tools")

PASSED, FAILED, EMPTY = "passed", "FAILED", "no tests yet"


@dataclass(frozen=True)
class Check:
    """One check: a program of the environment with its arguments."""

    program: str
    arguments: tuple[str, ...]
    heavy: bool = False  # uses real CPU for more than a moment, so it goes through `mlock heavy`
    tests: str = ""  # a folder that must hold tests for the check to mean anything


CHECKS: dict[str, Check] = {
    "privacy": Check("python", ("tools/privacy.py",)),
    "format": Check("ruff", ("format", "--check", *CODE)),
    "lint": Check("ruff", ("check", *CODE)),
    "types": Check("mypy", ("src", "tests"), heavy=True),
    "types of the tools": Check("mypy", ("--python-version", "3.10", "tools"), heavy=True),
    "meta tests": Check("pytest", ("tests/meta",), heavy=True),
    "fast tests": Check("pytest", ("tests", "--ignore=tests/slow", "--ignore=tests/e2e"), heavy=True),
    # Not heavy as a whole: each Lean compile in it takes `mlock heavy` by itself, so each hold stays short.
    "slow tests": Check("pytest", ("tests/slow",), tests="tests/slow"),
    "command-line tests": Check("pytest", ("tests/e2e",), heavy=True, tests="tests/e2e"),
    # The real records, read and not changed. A check that is stale here is run with `suite check --stale`.
    "records": Check("suite", ("validate",)),
    "research checks": Check("suite", ("checks",)),
    "numbers": Check("suite", ("numbers",)),
    "sources": Check("suite", ("sources",)),
}

STATIC = ("privacy", "format", "lint", "types", "types of the tools")
RECORDS = ("records", "research checks", "numbers", "sources")
PLAN = (*STATIC, "fast tests", "slow tests", "command-line tests", *RECORDS)
TIERS: dict[str, tuple[str, ...]] = {
    "commit": (*STATIC, "meta tests"),
    "step": (*STATIC, "fast tests"),
    "plan": PLAN,
    "release": PLAN,
}
STAMPED = ("step", "plan", "release")


@dataclass(frozen=True)
class Outcome:
    name: str
    status: str
    seconds: float
    command: str
    output: str


def run(name: str) -> Outcome:
    check = CHECKS[name]
    if check.tests and not any((ROOT / check.tests).rglob("test_*.py")):
        return Outcome(name, EMPTY, 0.0, "", "")
    command = [devenv.program(check.program), *check.arguments]
    if check.heavy and shutil.which("mlock"):
        command = ["mlock", "heavy", "--why", f"{ROOT.name}: {name}", "--", *command]
    started = time.monotonic()
    done = subprocess.run(
        command, cwd=ROOT, env=devenv.environ(), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
    )
    status = PASSED if done.returncode == 0 else FAILED
    return Outcome(name, status, round(time.monotonic() - started, 1), " ".join(command), done.stdout)


def record(tier: str, outcomes: list[Outcome], passed: bool) -> None:
    RESULTS.mkdir(parents=True, exist_ok=True)
    summary = {
        "tier": tier,
        "at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "passed": passed,
        "checks": [{k: v for k, v in asdict(o).items() if k != "output"} for o in outcomes],
    }
    (RESULTS / f"{tier}.json").write_text(json.dumps(summary, indent=2) + "\n")
    log = "".join(f"== {o.name}: {o.status} ({o.command})\n{o.output}\n" for o in outcomes)
    (RESULTS / f"{tier}.log").write_text(log)


def stamp(tier: str) -> str:
    if not STAMP.exists():
        return "not stamped: the development protocol's skill is not installed here"
    done = subprocess.run(
        [sys.executable, str(STAMP), "pass", "--tier", tier, "--repo", str(ROOT)],
        capture_output=True,
        text=True,
    )
    return (done.stdout or done.stderr).strip()


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Run one tier of this project's checks.")
    parser.add_argument("--tier", required=True, choices=sorted(TIERS))
    tier = parser.parse_args(argv).tier

    outcomes = [run(name) for name in TIERS[tier]]
    passed = all(o.status != FAILED for o in outcomes)
    record(tier, outcomes, passed)

    for o in outcomes:
        if o.status == FAILED:
            print(f"== {o.name} ==\n{o.output.rstrip()}\n")
    print(f"verify {tier}: {'passed' if passed else 'FAILED'}")
    for o in outcomes:
        print(f"  {o.name:<20} {o.status:<13} {o.seconds:>6.1f} s")
    if passed and tier in STAMPED:
        print(stamp(tier))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
