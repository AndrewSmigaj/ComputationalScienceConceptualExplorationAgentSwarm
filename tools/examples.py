"""Makes the made-up project that shows states which have not happened, and serves it.

    python3 tools/devenv.py run python tools/examples.py [--port <number>]

A page of the suite shows what the records hold, so a state no record holds cannot be seen: an opening on
its first day, a run going, a text that was posted, a point left open, a check out of date or failing, a
search of hundreds. This makes records for each of them in a folder of its own, outside the project: the
real opening copied, with one thing changed. Each copy is marked as an example in its own record, so every
page of it says at its top what is made up. Nothing is written into the project, and what is pressed on
these pages goes to a desk made for them, which is thrown away with the folder.

tools/capture.py takes its pictures of these states from the same records.
"""

from __future__ import annotations

import argparse
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
# The real opening every example but the first day is a copy of.
SOURCE = "tasks/475edf736ec8"
# What the pages read and no example changes: linked, never copied.
LINKED = ("runs", "config", "docs/conceptual_exploration_field_manual.md")
COPIED = ("hub/looks.json",)
QUESTIONS = "desk/questions.json"
READINGS = "readings.json"
# What the program needs from the suite's own folder to show a text as it really stands.
NEEDED_FROM_HOME = ("private-strings.txt",)
PORT = 8766
COPY = "The real opening, copied, with one thing made up: "
MADE_UP_TEXT = "hand-in/trial-2/text.json"
RUN = "exploration/run-1.json"
# The statement and the check the three cases of trouble are shown on, as the sketch drew them.
STATEMENT, CHECK, READ_BY_CHECK = "S3", "mk", "mk.py"
# Where a strip names that check: it is named as the pages name it, which only the copied records say.
THE_CHECK = "{the check}"
FRAME_COLLISION = "CEO-L3-01"
# The search of hundreds: how many ideas in all, how many candidates, how many kept below the line.
MANY, CANDIDATES, BELOW = 312, 6, 55
MORE_REASONS = (
    "Says the same as another idea",
    "Could not be written as something to check",
    "Ruled out by a statement already checked",
)


def read(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def a_run_going(folder: Path) -> None:
    """Run 1 is going again: a fifteenth step is in hand, started from an idea the run found."""
    run = read(folder / RUN)
    step = {
        "n": len(run["steps"]) + 1,
        "start": "R-4",
        "chain": [{"technique": FRAME_COLLISION}, {"technique": "CEO-L1-01"}],
        "domains": ["aerodynamics"],
        "in_hand": True,
    }
    write(folder / RUN, run | {"going": True, "steps": [*run["steps"], step]})


def posted(folder: Path) -> None:
    text = read(folder / MADE_UP_TEXT)
    write(folder / MADE_UP_TEXT, text | {"posted": {"at": "2027-01-02T09:14:00-08:00", "id": "example0post"}})


def a_point_open(folder: Path) -> None:
    """The last look at the statement left one point open, at a step of its proof."""
    reviews = read(folder / "reviews.json")
    last = [one for one in reviews["reviews"] if one["claim"] == STATEMENT][-1]
    last["objections"] = [
        *last.get("objections", []),
        {"text": "Made up for this example: step 4 does not follow from step 3 as it is written.", "step": 4},
    ]
    write(folder / "reviews.json", reviews)


def a_check_out_of_date(folder: Path) -> None:
    """A file the check reads is changed after the check last ran; nothing else is."""
    with (folder / READ_BY_CHECK).open("a", encoding="utf-8") as script:
        script.write("\n# Made up for this example: this line was added after the check last ran.\n")


def a_check_fails(folder: Path) -> None:
    """The check was run once more on the same files, and the value it must produce did not come out."""
    results = folder / "checks" / "results.jsonl"
    lines = results.read_text(encoding="utf-8").splitlines()
    last = next(one for one in (json.loads(line) for line in reversed(lines)) if one["check"] == CHECK)
    failed = last | {
        "at": "2027-01-02T10:00:00-08:00",
        "verdict": {
            "outcome": "fail",
            "reasons": ["Made up for this example: a value the check must produce did not come out."],
            "seconds": 0.3,
            "by": last["verdict"].get("by", ""),
        },
    }
    results.write_text("\n".join([*lines, json.dumps(failed)]) + "\n", encoding="utf-8")


def _where(number: int, rank: int, reasons: list[str], dice: random.Random) -> dict[str, Any]:
    """Where a made-up idea stands: the first few are kept below the line, the rest set aside."""
    if number <= BELOW:
        return {"where": "below the line", "rank": rank, "why": "Made up: kept, and not worked on now."}
    reason = dice.choice(reasons)
    return {"where": "set aside", "reason": reason, "why": f"Made up: set aside as “{reason.lower()}”."}


def hundreds(folder: Path) -> None:
    """The search has gone on: run 1 holds hundreds of steps, each made one idea, and most ideas are set
    aside behind a reason. Every idea and step after the real fourteen is made up and says so; none of them
    says anything about the mathematics. A made-up step starts from the opening or from an idea before it,
    chains one to three techniques of the real run, and with a frame collision takes one or two of the
    owner's own domains. No made-up step starts from a candidate that no real step started from, so the
    page has candidates left to start from."""
    dice = random.Random(312)
    record, run = read(folder / "ideas.json"), read(folder / RUN)
    ideas, steps = record["ideas"], run["steps"]
    names = {code: name for idea in ideas for name in idea["operators"] for code in [name.split()[0]]}
    others = sorted(code for code in names if code != FRAME_COLLISION)
    domains = [one["name"] for one in record["domains"]]
    reasons = [*record.get("reasons", []), *MORE_REASONS]
    kept = sorted((one for one in ideas if one["stands"]["where"] != "set aside"), key=_rank)
    real = len(steps)
    for place, idea in enumerate(kept, start=1):
        above = place <= CANDIDATES
        idea["stands"] = idea["stands"] | {"where": "candidate" if above else "below the line", "rank": place}
    started = {one.get("start", "") for one in steps}
    spared = {one["id"] for one in kept[:CANDIDATES]} - started
    starts = [one["id"] for one in ideas if one["id"] not in spared]
    for number in range(1, MANY - len(ideas) + 1):
        n, idea_id = len(steps) + 1, f"R-{len(ideas) + 1}"
        chain = dice.sample(others, dice.randint(1, 2))
        collides = dice.random() < 0.7
        took = sorted(dice.sample(domains, dice.randint(1, 2))) if collides else []
        start = "" if dice.random() < 0.35 else dice.choice(starts)
        starts.append(idea_id)
        codes = [FRAME_COLLISION, *chain] if collides else chain
        steps.append(
            {"n": n, "chain": [{"technique": code} for code in codes], "made": [idea_id]}
            | ({"start": start} if start else {})
            | ({"domains": took} if took else {})
        )
        ideas.append(
            {
                "id": idea_id,
                "title": f"Made-up idea {number}",
                "made_by": {"run": run["run"], "step": n},
                "operators": [names[code] for code in codes],
                "frames": [{"domain": name, "picture": "made up: no picture was borrowed"} for name in took],
                "statement": "",
                "result": "Made up to show how the pages hold a search of hundreds. It says nothing.",
                "status": "idea only",
                "trust": [],
                "known": "",
                "evidence": [],
                "next_check": "None: the idea is made up.",
                "next_cost": "small",
                "stands": _where(number, len(kept) + number, reasons, dice),
            }
        )
    write(folder / "ideas.json", record | {"reasons": reasons, "ideas": ideas})
    write(folder / RUN, run | {"steps": steps})
    _told(folder / run["log"], run["log_section"], steps[real:])


def _told(log: Path, section: str, steps: list[dict[str, Any]]) -> None:
    """A run's log tells every step it wrote: one numbered line for each made-up step, at the end of the
    part of the log that tells the steps."""
    words = log.read_text(encoding="utf-8")
    ends = words.index("\n## ", words.index(f"## {section}") + 1)
    told = "".join(f"{one['n']}. **Made up for this example.** It made {one['made'][0]}.\n" for one in steps)
    log.write_text(words[:ends].rstrip("\n") + "\n" + told + words[ends:], encoding="utf-8")


def _rank(idea: dict[str, Any]) -> int:
    return int(idea["stands"]["rank"])


@dataclass(frozen=True)
class Example:
    """One state that has not happened: the folder it is made in, what its pages say of it at their top,
    and the one change that makes it. Without a change it is no copy: only its own record is written."""

    name: str
    short: str
    says: str
    change: Callable[[Path], None] | None


EXAMPLES = (
    Example(
        "first-day",
        "Example: the first day",
        "An opening on its first day, a few minutes after its question was handed over: nearly everything "
        "is empty. The question and its title are made up, and none of this has happened.",
        None,
    ),
    Example(
        "run-going",
        "Example: a run going",
        COPY + "run 1 is going again, and a fifteenth step is in hand. No run is going.",
        a_run_going,
    ),
    Example(
        "posted",
        "Example: after posting",
        COPY + "the text that waits was posted on 2 Jan at 09:14. Nothing is posted.",
        posted,
    ),
    Example(
        "point-open",
        "Example: a point is open",
        COPY + f"the last look at {STATEMENT} left one point open, at step 4 of its proof. "
        f"{STATEMENT} has no open point.",
        a_point_open,
    ),
    Example(
        "check-out-of-date",
        "Example: a check out of date",
        COPY + f"a file that the check “{THE_CHECK}” reads was changed after the check last ran. "
        "Every check is up to date.",
        a_check_out_of_date,
    ),
    Example(
        "check-fails",
        "Example: a check fails",
        COPY + f"the check “{THE_CHECK}” was run once more and failed. Every check passes.",
        a_check_fails,
    ),
    Example(
        "hundreds",
        "Example: a search of hundreds",
        COPY + f"the search went on to {MANY} ideas. Every idea and step after the real fourteen is made "
        "up and says nothing about the mathematics; they show how the pages hold a search of that size.",
        hundreds,
    ),
)
FIRST_DAY = {
    "version": 1,
    "title": "A question handed over a few minutes ago (made up)",
    "chosen": "handed over by you",
}


def check_name(folder: Path) -> str:
    """The check the cases of trouble are shown on, by the name the pages of the opening in `folder` give
    it: Claude's few words for it, or the name it is declared by where there are none."""
    named = {one["id"]: one["name"] for one in read(folder / READINGS).get("checks", [])}
    return str(named.get(CHECK, CHECK))


def make(root: Path, source: Path = ROOT) -> None:
    """Write the made-up project into the empty folder `root`, from the project at `source`."""
    root.mkdir(parents=True, exist_ok=True)
    for name in LINKED:
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).symlink_to(source / name)
    for name in COPIED:
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / name, root / name)
    # Nothing waits for the owner here: the real questions belong to the real project.
    write(root / QUESTIONS, {"version": 1, "asks": [], "decided": [], "later": []})
    real = read(source / SOURCE / "opening.json")
    copies = 0
    for example in EXAMPLES:
        folder = root / "tasks" / example.name
        if example.change is None:
            write(folder / "opening.json", FIRST_DAY | {"short": example.short, "example": example.says})
            continue
        shutil.copytree(source / SOURCE, folder, ignore=shutil.ignore_patterns("__pycache__"))
        says = example.says.replace(THE_CHECK, check_name(folder))
        write(folder / "opening.json", real | {"short": example.short, "example": says})
        copies += 1
        if copies > 1:
            # Every copy has the same mathematics: the key explains its words once, under the first.
            readings = read(folder / READINGS)
            write(folder / READINGS, {name: held for name, held in readings.items() if name != "words"})
        example.change(folder)


def a_home(home: Path) -> None:
    """The suite's own folder for the examples, with an empty desk. What the program needs from the real
    one is linked, not copied."""
    home.mkdir(parents=True, exist_ok=True)
    real = Path(os.environ["SUITE_HOME"])
    for name in NEEDED_FROM_HOME:
        if (real / name).exists():
            (home / name).symlink_to(real / name)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Serve the made-up examples on this computer, until stopped."
    )
    parser.add_argument("--port", type=int, default=PORT, help=f"default {PORT}")
    args = parser.parse_args(argv)
    with tempfile.TemporaryDirectory(prefix="suite-examples-") as made:
        root, home = Path(made) / "project", Path(made) / "home"
        make(root)
        a_home(home)
        print(f"{len(EXAMPLES)} examples, each made up and marked so on its pages.", flush=True)
        suite = str(Path(sys.executable).with_name("suite"))
        env = {**os.environ, "SUITE_ROOT": str(root), "SUITE_HOME": str(home)}
        try:
            return subprocess.run([suite, "serve", "--port", str(args.port)], env=env, check=False).returncode
        except KeyboardInterrupt:
            return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
