"""Reads the project's records for the interface sketches. Nothing here writes or runs anything.

The sketches show real content: what is read here is what the pages show. Text that came from the hub was
written by other accounts and is carried as plain text only.
"""

from __future__ import annotations

import functools
import json
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[4]
OPENING = "475edf736ec8"
TASK = ROOT / "tasks" / OPENING
FROZEN = Path(__file__).resolve().parents[1] / "data"

Row = dict[str, Any]

# How far a statement is trusted, strongest first. An idea carries no such word: it has a stage.
TRUST_WORDS = ("checked", "partly checked", "by hand", "cited", "idea only")
# How far an idea has got. The board of ideas has one column for each stage from the second on.
STAGES = ("not worked on", "no statement yet", "written as a statement", "a check passes", "looked at", "in a text", "on the hub")
DEAD_END = "dead end"
FILE_ASIDE = re.compile(r"\s*\([^()]*(?:/|\.md\b|\.json\b|\.txt\b|\.toml\b)[^()]*\)")
# One of the hub's own long ids in running text, alone or in brackets. A person cannot read it; a path keeps its own.
# One of the hub's long ids: twelve letters and digits, with at least one of each, standing alone. In running text
# it goes, together with a bracket that ends in it ("(answers child <id>)"); inside a path it stays.
_ID = r"(?<![/\w])(?=[0-9a-f]*[a-f])(?=[0-9a-f]*\d)[0-9a-f]{12}(?![/\w])"
HUB_ID = re.compile(r"\s*(?:\([^()]*?" + _ID + r"\)|" + _ID + ")")
# Names the suite gives its own things, which a person cannot read. In running text each is said by what it is.
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
MODEL_MARKS = (("opus-5-5", "Opus 5.5"), ("fable", "Fable 5.2"), ("opus", "Opus 5.6"), ("sonnet", "Sonnet 5.6"))
POINT_KINDS = {"try": "thing to try", "weak": "weak spot", "known": "known result"}
RUN_ID = re.compile(r"\b(?:run )?(\d{4})(\d\d)(\d\d)-(\d\d)(\d\d)\d\d-(?:critic|colleague)-[a-z0-9-]+")
ANSWER_LABEL = re.compile(r"\b(fable|opus-5-5)/(try|weak|known)/(\d+)\b")
FILE_NAME = re.compile(r"(?:[\w.-]+/)*([\w-]+)\.(?:py|lean|jsonl|json|md|txt|toml)\b")
NAMED = re.compile(r"`([^`]+)`")
# A technique's number in the owner's manual, in brackets after its name. The name says it already.
TECHNIQUE_CODE = re.compile(r"\s*\(L\d-\d\d\)")
# A file whose name is not the name of its check, and the files that are records and no checks.
FILE_KEYS = {"maj3level": "maj3-level"}
FILE_WORDS = {"reviews": "the record of looks", "atlas": "the script that builds the size tables", "ideas": "the record of ideas", "claims": "the record of statements"}


@dataclass(frozen=True)
class Domain:
    """A field the owner lends to the search. An exploration technique borrows a picture from it (D28)."""

    key: str
    name: str
    tag: str
    owners_words: str


# The owner's library of domains (D8: they are the owner's; Claude adds none).
DOMAINS = {
    "ml": Domain("ml", "Machine learning", "ML", "machine learning and optimising neural networks"),
    "bio": Domain("bio", "Biology", "Bio", "biology"),
    "aero": Domain("aero", "Aerodynamics", "Aero", "aerodynamics"),
}
# A step can also start from the project's own earlier work. That is no domain, and it is shown apart.
EARLIER = Domain("earlier", "Our earlier work", "Earlier", "a technique or a dial from our first opening; not a domain")
SOURCES = (*DOMAINS, EARLIER.key)
# The level of the owner's manual whose techniques change the frame: the ones a domain is lent to first.
REFRAMING_LEVEL = "3"


def source(key: str) -> Domain:
    """Where a picture came from: one of the domains, or our earlier work."""
    return DOMAINS.get(key, EARLIER)


def domain_key(frame: str) -> str:
    """The domain a frame written in an idea was borrowed from; EARLIER's key when it came from our own work."""
    for key, one in DOMAINS.items():
        if frame.startswith(one.name.lower()):
            return key
    return EARLIER.key


def domain_keys(idea: Row) -> list[str]:
    """Where an idea's pictures came from, in the order written. EARLIER's key may be among them."""
    return list(dict.fromkeys(domain_key(frame) for frame in idea["frames"]))


def technique_codes(idea: Row) -> list[str]:
    """The codes of the exploration techniques (the manual's operators) that made an idea."""
    return [name.split(" ", 1)[0] for name in idea["operators"]]


def level_of(code: str) -> str:
    """The level of the manual a technique's code names: CEO-L3-01 is on level 3."""
    return code[5]


def operator_names(idea: Row) -> str:
    """The exploration techniques that made an idea, by name, without their codes."""
    return " + ".join(name.split(" ", 1)[1] for name in idea["operators"])


def picture(frame: str) -> str:
    """The words in brackets after a domain's name: the picture borrowed from it."""
    match = re.search(r"\((.+)\)\s*$", frame)
    return match.group(1) if match else frame


def by_number(ideas: list[Row]) -> list[Row]:
    """Ideas in the order they were made: R-2 before R-10."""
    return sorted(ideas, key=lambda idea: int(idea["id"].split("-")[1]))


def picture_name(frame: str) -> str:
    """A picture in a few words: what stands before its first colon."""
    return picture(frame).split(":", 1)[0]


def model_of(run_id: str) -> str:
    """Which model a look was by, read from the name of its record."""
    return next((name for mark, name in MODEL_MARKS if mark in run_id), "another model")


def _the_look(found: re.Match[str]) -> str:
    return f"the look of {int(found.group(3))} {MONTHS[int(found.group(2)) - 1]}, {found.group(4)}:{found.group(5)}"


def _the_answer(found: re.Match[str]) -> str:
    return f"{model_of(found.group(1))}’s {POINT_KINDS[found.group(2)]} {found.group(3)}"


def _the_file(found: re.Match[str]) -> str:
    """A file of the suite by what it is: a check by the few words it is called by, a record by its plain name."""
    stem = found.group(1).lower().replace("_", "-")
    for key in (stem, "round-1-" + stem, FILE_KEYS.get(stem, "")):
        if key in NAMES:
            return f"the check “{NAMES[key]}”"
    return FILE_WORDS.get(stem, "a file of the record")


def _the_name(found: re.Match[str]) -> str:
    """A name the records put between marks: a check or a source by the few words it is called by, anything else as it is."""
    name = found.group(1)
    return f"“{NAMES[name]}”" if name in NAMES else name


@functools.cache
def _by_id() -> re.Pattern[str]:
    """A check or a source named in running text by the suite's own id for it, with or without quotation marks."""
    ids = sorted((key for key in NAMES if "-" in key and not re.fullmatch(r"[A-Z]-?\d+", key)), key=len, reverse=True)
    return re.compile(r"['‘]?(?<![\w/-])(" + "|".join(map(re.escape, ids)) + r")(?![\w/-])['’]?")


def plain(text: str) -> str:
    """A record's entry in the words of the pages.

    No marks, no aside that only names a file, and none of the hub's long ids. A name the suite gives its own
    files, runs and answers is said by what the thing is: a person cannot read "merges.py" or "fable/try/4".
    The record itself is not changed; it stays word for word in its file.
    """
    flat = " ".join(str(text).replace("**", "").split())
    flat = HUB_ID.sub("", FILE_ASIDE.sub("", NAMED.sub(_the_name, flat).replace("`", "")))
    flat = TECHNIQUE_CODE.sub("", FILE_NAME.sub(_the_file, ANSWER_LABEL.sub(_the_answer, RUN_ID.sub(_the_look, flat))))
    flat = _by_id().sub(lambda found: f"“{NAMES[found.group(1)]}”", flat)
    return flat.replace("the owner's yes", "your yes").replace("the owner’s yes", "your yes")


def no_ids(text: str) -> str:
    """A title without the hub's long ids, which a person cannot read."""
    return HUB_ID.sub("", text)


def word_of(status: Row) -> str:
    """The one word shown for a statement. A statement that only reports an opened source shows as cited."""
    if status["in_a_word"] == "idea only" and status["known"].startswith("known"):
        return "cited"
    return str(status["in_a_word"])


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
    decision_notes: dict[str, Row]
    go_aheads: list[Row]
    waiting: list[str]
    techniques: list[Row]
    used: dict[str, str]
    operators: list[tuple[str, str]]
    run_steps: list[Row]
    run_titles: list[str]
    hand_in_titles: list[str]
    ready_when: list[str]
    text: str
    first_text: str
    first_claims: list[str]
    question: str
    sentences: list[Row]
    points: list[Row]
    asked: list[Row]
    experiments: list[Row]
    readings: Row
    desk: Row
    documents: list[Row]
    loops: list[Row]

    def idea(self, idea_id: str) -> Row:
        return next(one for one in self.ideas if one["id"] == idea_id)

    def claims_of(self, idea_id: str) -> list[Row]:
        return [claim for claim in self.claims if idea_id in (claim.get("ideas") or [])]

    def in_the_text(self) -> set[str]:
        found: set[str] = set()
        for sentence in self.sentences:
            found.update(re.findall(r"S\d+", sentence["claim"]))
        return found

    def reviews_of(self, claim_ids: set[str]) -> list[Row]:
        return [review for review in self.reviews if review["claim"] in claim_ids]

    def looks_by_day(self) -> list[tuple[str, int, int]]:
        """The looks at statements by day, newest first: the day, how many looks, and how many of them raised a point."""
        days: dict[str, list[int]] = {}
        for review in self.reviews:
            stamp = review["run"]
            day = days.setdefault(f"{stamp[:4]}-{stamp[4:6]}-{stamp[6:8]}", [0, 0])
            day[0] += 1
            day[1] += bool(review.get("objections"))
        return [(day, looks, raised) for day, (looks, raised) in sorted(days.items(), reverse=True)]

    def cited_by(self) -> dict[str, list[str]]:
        """The statements that rest on each opened source, by the source's name in the records."""
        found: dict[str, list[str]] = {}
        for claim in self.claims:
            for item in claim["evidence"]:
                if item["kind"] == "literature" and claim["id"] not in found.setdefault(item["reference"], []):
                    found[item["reference"]].append(claim["id"])
        return found

    def text_spans(self) -> list[tuple[list[int], str]]:
        """The text that waits, cut where each sentence of its trace begins: the trace's numbers, and the exact words.

        Where a sentence begins is Claude's reading (readings.json). The pieces are cut from the text itself, so put
        together again they are the text; a beginning that is not found in its place, or a sentence of the trace
        that no piece carries, refuses the build.
        """
        marks = self.readings["text"]["spans"]
        starts: list[int] = []
        for _, first_words in marks:
            starts.append(self.text.index(first_words, starts[-1] if starts else 0))
        carried = {number for numbers, _ in marks for number in numbers}
        if starts[0] != 0 or carried != {int(row["n"]) for row in self.sentences}:
            raise ValueError("readings.json: the pieces of the text do not cover the text, or not every sentence of its trace")
        ends = [*starts[1:], len(self.text)]
        return [(list(numbers), self.text[start:end]) for (numbers, _), start, end in zip(marks, starts, ends, strict=True)]

    def trust_of(self, claim_id: str) -> str:
        return word_of(self.status[claim_id])

    def stage_of(self, idea: Row) -> str:
        """How far an idea has got: the furthest stage any of its statements has reached."""
        if idea["status"] == DEAD_END:
            return DEAD_END
        claims = self.claims_of(idea["id"])
        if not claims:
            return STAGES[0] if idea["status"] == "idea only" else STAGES[1]
        rows = [self.status[claim["id"]] for claim in claims]
        if any(claim["id"] in self.in_the_text() for claim in claims):
            return STAGES[5]
        if any(row["attack"].startswith("attacked") for row in rows):
            return STAGES[4]
        if any(word_of(row) in ("checked", "partly checked") for row in rows):
            return STAGES[3]
        return STAGES[2]

    def ranked(self) -> tuple[list[Row], list[Row], list[Row]]:
        """The ideas in three lists, each by rank: still to work on, in a text, and filed or closed."""
        work: list[Row] = []
        in_text: list[Row] = []
        closed: list[Row] = []
        for idea in self.ideas:
            stage = self.stage_of(idea)
            if stage == DEAD_END or idea["next_cost"] == "none":
                closed.append(idea)
            elif stage == STAGES[5]:
                in_text.append(idea)
            else:
                work.append(idea)
        return work, in_text, closed

    def asks(self, kind: str) -> list[Row]:
        """The entries of the owner's desk of one kind: word (needs their word), decided, later or approved."""
        return [ask for ask in self.desk["asks"] if ask["kind"] == kind]

    def waiting_counts(self) -> tuple[int, int]:
        """How many things need the owner's word now, and how many when they like."""
        word = self.asks("word")
        now = sum(1 for ask in word if ask.get("now"))
        return now, len(word) - now

    def example_state(self) -> Row:
        """Two answers and two notes, for the pictures that show a page after the owner has chosen and noted."""
        word = self.asks("word")
        first = next(ask for ask in word if ask.get("now"))
        second = next(ask for ask in word if not ask.get("now"))
        sketched = self.desk["sketched_document"]
        document = next(doc for doc in self.desk["documents"] if doc["path"] == sketched["path"])
        return {
            "answers": {
                first["id"]: {"q": first["question"], "choice": next(one["label"] for one in first["options"] if one.get("pick")), "note": ""},
                second["id"]: {"q": second["question"], "choice": second["options"][-1]["label"], "note": "EXAMPLE note: yes, but tell me what it found in two lines."},
            },
            "notes": [
                {"where": document["name"] + " › " + sketched["open"], "text": "EXAMPLE note: I do not follow step 7. Say it in one plain line.", "at": "31 Dec, 10:12"},
                {"where": "Claude decided: " + self.asks("decided")[0]["what"], "text": "EXAMPLE note: fine. Tell me when the shape does change.", "at": "31 Dec, 10:14"},
            ],
        }

    def topic_of(self, number: str) -> str:
        return next(topic for topic, numbers in self.desk["topics"].items() if number in numbers)

    def checks_passing(self) -> int:
        return sum(1 for check in self.checks if self.results[check["id"]]["verdict"]["outcome"] == "pass")

    def up_to_date(self) -> bool:
        return all(row["freshness"] in ("fresh", "nothing to run") for row in self.status.values())

    def open_objections(self) -> int:
        return sum(len(row["objections"]) for row in self.status.values())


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


def bullets(text: str) -> list[str]:
    items: list[str] = []
    for line in text.splitlines():
        if line.startswith("- "):
            items.append(line[2:].strip())
        elif line.startswith("  ") and items:
            items[-1] += " " + line.strip()
    return items


def project_documents() -> list[str]:
    """The documents under docs/ that a person might open: not a library entry, a critic's own report or a sketch."""
    paths = sorted(path.relative_to(ROOT).as_posix() for path in (ROOT / "docs").rglob("*.md"))
    aside = re.compile(r"docs/(techniques/(?!README)|testing/critics/[^/]+/|design/interface/)")
    return [path for path in paths if not aside.match(path)]


def check_desk(desk: Row, waiting: list[str], decisions: list[tuple[str, str, str]]) -> None:
    """The desk is Claude's wording of the records. Refuses to go on when the two have drifted apart."""
    entries = [plain(text) for text in waiting]
    starts = {plain(ask["from"]) for ask in desk["asks"]}
    filed = [number for numbers in desk["topics"].values() for number in numbers]
    listed = [doc["path"] for doc in desk["documents"]]
    problems = [f"desk.json has no entry for the waiting list's: {text[:70]}" for text in entries if not any(text.startswith(start) for start in starts)]
    problems += [f"desk.json names an entry the waiting list does not have: {start}" for start in sorted(starts) if not any(text.startswith(start) for text in entries)]
    problems += [f"desk.json files {number} under {filed.count(number)} topics; it must be one" for number, _, _ in decisions if filed.count(number) != 1]
    problems += [f"desk.json does not list the document {path}" for path in project_documents() if path not in listed]
    problems += [f"desk.json lists a document that is not there: {path}" for path in listed if not (ROOT / path).is_file()]
    if problems:
        raise ValueError("\n".join(problems))


def documents_of(desk: Row) -> list[Row]:
    """Each listed document with its length and the day it last changed, read from the files and from git."""
    log = subprocess.run(["git", "-C", str(ROOT), "log", "--format=@%cs", "--name-only", "--", "docs"], check=True, capture_output=True, text=True).stdout
    changed: dict[str, str] = {}
    day = ""
    for line in log.splitlines():
        if line.startswith("@"):
            day = line[1:]
        elif line:
            changed.setdefault(line, day)
    return [{**doc, "words": len((ROOT / doc["path"]).read_text(encoding="utf-8").split()), "changed": changed.get(doc["path"], "")} for doc in desk["documents"]]


def decisions_of(text: str) -> list[tuple[str, str, str]]:
    found = re.findall(r"(?m)^### (D\d+) — (.+?) \((\d{4}-\d\d-\d\d)[^)]*\)\s*$", text)
    return [(number, title, day) for number, title, day in found]


def decision_notes_of(text: str) -> dict[str, Row]:
    """Each decision's labelled lines: the decision, where it comes from, what it binds."""
    notes: dict[str, Row] = {}
    for block in re.split(r"(?m)^### ", text)[1:]:
        head, _, body = block.partition("\n")
        number = re.match(r"(D\d+) — ", head)
        if not number:
            continue
        fields: Row = {}
        for item in bullets(body.split("\n## ", 1)[0]):
            label = re.match(r"\*\*(.+?)\*\*\s*(.*)", item, flags=re.S)
            if label:
                fields[label.group(1).rstrip(".").lower()] = label.group(2)
        if not fields:  # a decision written as running text: its opening paragraph, with the list it leads into
            blocks = body.split("\n## ", 1)[0].strip().split("\n\n")
            opening = " ".join(blocks[0].split())
            if opening.endswith(":") and len(blocks) > 1:
                opening += " " + " ".join(bullets(blocks[1]))
            fields = {"as recorded": opening}
        notes[number.group(1)] = fields
    return notes


def names() -> dict[str, str]:
    """A few words to call a thing by, beside its number: Claude's wording for an idea, a statement and a check, and a decision's own title."""
    found = dict(read_json(FROZEN / "readings.json")["names"])
    found.update({number: title for number, title, _ in decisions_of((ROOT / "docs/DECISIONS.md").read_text(encoding="utf-8"))})
    # An opened source is called by its authors and its title, never by the name of its folder.
    for ref in read_json(TASK / "references.json")["references"]:
        titled = re.match(r"(.*?, '.*?')[.,]? ", ref["work"] + " ")
        found[ref["id"]] = titled.group(1) if titled else ref["work"]
    return found


NAMES = names()


def run_steps_of(log: str) -> list[Row]:
    """The steps of a run: the operator and domain, what went in, what came out, and the idea a step started from."""
    body = section(log, "The steps (step 5)")
    parts = re.split(r"(?m)^(\d+)\. ", body)[1:]
    steps = []
    for number, words in zip(parts[0::2], parts[1::2], strict=False):
        flat = " ".join(words.split())
        made = re.findall(r"R-\d+", flat.split("→", 1)[1]) if "→" in flat else []
        came = re.search(r"In: (R-\d+)", flat)
        steps.append({"n": int(number), "text": flat.replace("**", ""), "ideas": made, "from": came.group(1) if came else ""})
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


def used_of(folder: Path) -> dict[str, str]:
    """Where each technique of the library was used, from its own page."""
    found = {}
    for path in sorted(folder.glob("*.md")):
        under = re.search(r"(?ms)^## Used[^\n]*\n(.+?)(?=^## |\Z)", path.read_text(encoding="utf-8"))
        if under and under.group(1).strip():
            found[path.stem] = plain(" ".join(under.group(1).replace("- ", " ").split()))
    return found


def trace_of(path: Path) -> tuple[list[list[str]], list[list[str]]]:
    """A text's trace: its sentences, then the points the looks raised."""
    rows = table_rows(path.read_text(encoding="utf-8"))
    second = next((index for index, row in enumerate(rows) if len(row) > 1 and row[1] == "The point"), len(rows))
    return rows[1:second], rows[second + 1 :]


def load() -> Records:
    ideas_file = read_json(TASK / "ideas.json")
    status = read_json(FROZEN / "status.json")["claim_sets"]
    decisions_text = (ROOT / "docs/DECISIONS.md").read_text(encoding="utf-8")
    manual = (ROOT / "docs/conceptual_exploration_field_manual.md").read_text(encoding="utf-8")
    run_page = (ROOT / "docs/process/exploration-run.md").read_text(encoding="utf-8")
    hand_in_page = (ROOT / "docs/process/handing-in.md").read_text(encoding="utf-8")
    sentences, points = trace_of(TASK / "hand-in/trial-2/trace.md")
    first_sentences, _ = trace_of(TASK / "hand-in/trial-1/trace.md")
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
    desk = read_json(FROZEN / "desk.json")
    check_desk(desk, bullets(section(decisions_text, "Waiting for the owner")), decisions_of(decisions_text))
    first_claims = sorted({found for row in first_sentences if len(row) > 2 for found in re.findall(r"S\d+", row[2])}, key=lambda name: int(name[1:]))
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
        decision_notes=decision_notes_of(decisions_text),
        go_aheads=go_aheads,
        waiting=bullets(section(decisions_text, "Waiting for the owner")),
        techniques=techniques,
        used=used_of(ROOT / "docs/techniques"),
        operators=operators,
        run_steps=run_steps_of((TASK / "exploration-log.md").read_text(encoding="utf-8")),
        run_titles=numbered(section(run_page, "The steps")),
        hand_in_titles=numbered(section(hand_in_page, "The steps")),
        ready_when=[
            match.group(1) for match in re.finditer(r"(?m)^\d+\. (.+)$", section(hand_in_page, "Ready when"))
        ],
        text=(TASK / "hand-in/trial-2/text.txt").read_text(encoding="utf-8").strip(),
        first_text=(TASK / "hand-in/trial-1/text.txt").read_text(encoding="utf-8").strip(),
        first_claims=first_claims,
        question=(TASK / "hand-in/question.txt").read_text(encoding="utf-8").strip(),
        sentences=[
            {"n": row[0], "sentence": row[1], "claim": row[2], "word": row[3], "holds": row[4] if len(row) > 4 else ""}
            for row in sentences
        ],
        points=[
            {"point": row[1], "look": row[2].replace("`", ""), "tested": row[3], "stood": row[4], "changed": row[5]}
            for row in points
            if len(row) >= 6
        ],
        asked=asked_of(ROOT / "runs"),
        experiments=[read_json(path) for path in sorted((ROOT / "critic-lab/experiments").glob("*.json"))],
        readings=read_json(FROZEN / "readings.json"),
        desk=desk,
        documents=documents_of(desk),
        loops=[json.loads(line) for path in sorted((ROOT / "docs/testing/loops").glob("*.jsonl")) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()],
    )
