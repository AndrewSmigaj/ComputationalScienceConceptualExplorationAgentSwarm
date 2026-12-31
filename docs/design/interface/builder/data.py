"""Reads the project's records for the interface sketches. Nothing here writes or runs anything.

The sketches show real content: what is read here is what the pages show. Text that came from the hub was
written by other accounts and is carried as plain text only.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[4]
OPENING = "475edf736ec8"
TASK = ROOT / "tasks" / OPENING
FROZEN = Path(__file__).resolve().parents[1] / "data"

Row = dict[str, Any]


@dataclass(frozen=True)
class Lens:
    key: str
    name: str
    letter: str
    owners_words: str


LENSES = {
    "ml": Lens("ml", "Machine learning", "ML", "machine learning and optimising neural networks"),
    "bio": Lens("bio", "Biology", "Bio", "biology"),
    "aero": Lens("aero", "Aerodynamics", "Aero", "aerodynamics"),
    "own": Lens("own", "Our earlier work", "Own", "a technique or a dial from our first opening"),
}


def lens_key(frame: str) -> str:
    """The lens a frame written in an idea belongs to."""
    for key, start in (("ml", "machine learning"), ("bio", "biology"), ("aero", "aerodynamics")):
        if frame.startswith(start):
            return key
    return "own"


def frame_detail(frame: str) -> str:
    """The words in brackets after a lens's name: the picture the lens lent."""
    match = re.search(r"\((.+)\)\s*$", frame)
    return match.group(1) if match else frame


@dataclass(frozen=True)
class Records:
    ideas_meta: Row
    ideas: list[Row]
    claims: list[Row]
    status: dict[str, Row]
    other_status: dict[str, list[Row]]
    checks: list[Row]
    results: dict[str, Row]
    reviews: list[Row]
    colleagues: Row
    references: list[Row]
    hub: Row
    decisions: list[tuple[str, str, str]]
    go_aheads: list[Row]
    waiting: list[str]
    techniques: list[Row]
    operators: list[tuple[str, str]]
    run_steps: list[Row]
    run_titles: list[str]
    hand_in_titles: list[str]
    ready_when: list[str]
    text: str
    question: str
    sentences: list[Row]
    points: list[Row]
    asked: list[Row]
    experiments: list[Row]

    def claims_of(self, idea_id: str) -> list[Row]:
        return [claim for claim in self.claims if idea_id in (claim.get("ideas") or [])]

    def in_the_text(self) -> set[str]:
        found: set[str] = set()
        for sentence in self.sentences:
            found.update(re.findall(r"S\d+", sentence["claim"]))
        return found

    def reviews_of(self, claim_ids: set[str]) -> list[Row]:
        return [review for review in self.reviews if review["claim"] in claim_ids]


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def section(text: str, heading: str) -> str:
    """The text under one second-level heading, up to the next one."""
    start = text.index("## " + heading)
    end = text.find("\n## ", start + 3)
    return text[start : end if end > 0 else len(text)]


def table_rows(text: str) -> list[list[str]]:
    """The rows of the markdown tables in a text, without the rule under a header."""
    rows = []
    for line in text.splitlines():
        if line.startswith("|") and not re.match(r"^\|[\s:|-]+\|$", line):
            rows.append([cell.strip() for cell in line.strip().strip("|").split(" | ")])
    return rows


def numbered(text: str) -> list[str]:
    """The bold titles of a numbered list."""
    return [match.group(2).rstrip(".:") for match in re.finditer(r"(?m)^(\d+)\. \*\*(.+?)\*\*", text)]


def decisions_of(text: str) -> list[tuple[str, str, str]]:
    found = re.findall(r"(?m)^### (D\d+) — (.+?) \((\d{4}-\d\d-\d\d)[^)]*\)\s*$", text)
    return [(number, title, day) for number, title, day in found]


def bullets(text: str) -> list[str]:
    items: list[str] = []
    for line in text.splitlines():
        if line.startswith("- "):
            items.append(line[2:].strip())
        elif line.startswith("  ") and items:
            items[-1] += " " + line.strip()
    return items


def run_steps_of(log: str) -> list[Row]:
    body = section(log, "The steps (step 5)")
    parts = re.split(r"(?m)^(\d+)\. ", body)[1:]
    steps = []
    for number, words in zip(parts[0::2], parts[1::2], strict=False):
        flat = " ".join(words.split())
        made = re.findall(r"R-\d+", flat.split("→", 1)[1]) if "→" in flat else []
        steps.append({"n": int(number), "text": flat.replace("**", ""), "ideas": made})
    return steps


def asked_of(runs_dir: Path) -> list[Row]:
    """Questions to other models, added up by the go-ahead that covered them and by model."""
    table: dict[tuple[str, str], Row] = {}
    for path in sorted(runs_dir.glob("*.json")):
        run = read_json(path)
        usage = (run.get("answer") or {}).get("usage") or {}
        tokens = sum(value for value in usage.values() if isinstance(value, int))
        key = (str(run.get("yes")), run["model_name"])
        row = table.setdefault(
            key, {"yes": key[0], "model": key[1], "questions": 0, "tokens": 0, "failed": 0, "first": run["at"][:10]}
        )
        row["questions"] += 1
        row["tokens"] += tokens
        row["failed"] += run["status"] != "answered"
    return sorted(table.values(), key=lambda row: (row["first"], row["yes"], row["model"]))


def load() -> Records:
    ideas_file = read_json(TASK / "ideas.json")
    status = read_json(FROZEN / "status.json")["claim_sets"]
    decisions_text = (ROOT / "docs/DECISIONS.md").read_text(encoding="utf-8")
    manual = (ROOT / "docs/conceptual_exploration_field_manual.md").read_text(encoding="utf-8")
    run_page = (ROOT / "docs/process/exploration-run.md").read_text(encoding="utf-8")
    hand_in_page = (ROOT / "docs/process/handing-in.md").read_text(encoding="utf-8")
    trace = table_rows((TASK / "hand-in/trial-2/trace.md").read_text(encoding="utf-8"))
    second = next(index for index, row in enumerate(trace) if row[1] == "The point")
    results: dict[str, Row] = {}
    for line in (TASK / "checks/results.jsonl").read_text(encoding="utf-8").splitlines():
        result = json.loads(line)
        results[result["check"]] = result
    go_aheads = [
        {"when": row[0], "what": row[1], "not": row[2], "state": row[3]}
        for row in table_rows(section(decisions_text, "One-time go-aheads"))[1:]
        if len(row) == 4
    ]
    techniques = [
        {"entry": re.sub(r"\[(.+?)\]\(.+?\)", r"\1", row[0]), "origin": row[1], "trust": row[2], "when": row[3]}
        for row in table_rows((ROOT / "docs/techniques/README.md").read_text(encoding="utf-8"))[1:]
        if len(row) == 4
    ]
    operators = sorted(
        {(code, name) for name, code in re.findall(r"\d\.\d\.\d ([^\n(]+?) \((CEO-L\d-\d\d)\)", manual)}
    )
    return Records(
        ideas_meta={key: value for key, value in ideas_file.items() if key != "ideas"},
        ideas=sorted(ideas_file["ideas"], key=lambda idea: idea["rank"]),
        claims=read_json(TASK / "claims.json")["claims"],
        status={row["claim"]: row for row in status[f"tasks/{OPENING}"]},
        other_status={name: rows for name, rows in status.items() if name != f"tasks/{OPENING}"},
        checks=read_json(TASK / "checks.json")["checks"],
        results=results,
        reviews=read_json(TASK / "reviews.json")["reviews"],
        colleagues=read_json(TASK / "colleagues/round-1.json"),
        references=read_json(TASK / "references.json")["references"],
        hub=read_json(FROZEN / "hub.json"),
        decisions=decisions_of(decisions_text),
        go_aheads=go_aheads,
        waiting=bullets(section(decisions_text, "Waiting for the owner")),
        techniques=techniques,
        operators=operators,
        run_steps=run_steps_of((TASK / "exploration-log.md").read_text(encoding="utf-8")),
        run_titles=numbered(section(run_page, "The steps")),
        hand_in_titles=numbered(section(hand_in_page, "The steps")),
        ready_when=[
            match.group(1) for match in re.finditer(r"(?m)^\d+\. (.+)$", section(hand_in_page, "Ready when"))
        ],
        text=(TASK / "hand-in/trial-2/text.txt").read_text(encoding="utf-8").strip(),
        question=(TASK / "hand-in/question.txt").read_text(encoding="utf-8").strip(),
        sentences=[
            {"n": row[0], "sentence": row[1], "claim": row[2], "word": row[3], "holds": row[4] if len(row) > 4 else ""}
            for row in trace[1:second]
        ],
        points=[
            {"point": row[1], "look": row[2], "tested": row[3], "stood": row[4], "changed": row[5]}
            for row in trace[second + 1 :]
            if len(row) >= 6
        ],
        asked=asked_of(ROOT / "runs"),
        experiments=[read_json(path) for path in sorted((ROOT / "critic-lab/experiments").glob("*.json"))],
    )
