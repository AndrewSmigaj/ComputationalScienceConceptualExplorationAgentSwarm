"""A made-up project on disk for the command-line tests: its settings, one small opening with its records,
and a program in the model's place that reaches no model. Nothing in it is anybody's."""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from suite.domain.asking import Role
from suite.domain.checks import ScriptCheck
from suite.domain.claims import Claim, Covers, Evidence, Kind, Place, Step
from suite.domain.claimsets import ClaimSet
from suite.domain.experiments import Asked, Experiment
from suite.domain.ideas import Idea, Ideas
from suite.domain.keys import Key
from suite.domain.numbers import FromOutput, Sources
from suite.domain.reviews import Objection, Review, ReviewsFile
from suite.domain.rounds import Asked as Colleague
from suite.domain.rounds import Response, Round
from suite.domain.shapes import written
from suite.store.claimsets import FileClaimSets
from tests.support import PRIVATE

SET = "tasks/widgets"
LOOK = "a-look"  # its one experiment, once a test writes it
ROUND = "a-round"  # its one colleague round, once a test writes it

LOG = "# Widgets\n\nSome words.\n\n## The gear count\n\n## The gear bound\n"
COUNT_PY = """\
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "gears.json"), "w") as out:
    json.dump({"gears": 3, "ratio": 1.5}, out)
print("counted")
"""
NOTE = "A widget of size 3 has 3 gears: 1.5 for every two parts.\n"
# The technique library's page: how to use it, then the index, which is the part a colleague is shown.
LIBRARY = """\
# The widget techniques

How an agent uses it: open the entry whose line fits.

## Index

| Entry | Reach for it when |
|---|---|
| count-the-gears | a widget is small enough to count |
"""

COUNT = ScriptCheck.model_validate(
    {
        "kind": "script",
        "id": "count",
        "what": "Counts the gears of the widget of size 3.",
        "script": "count.py",
        "seconds": 20,
        "writes": ["gears.json"],
        "expects": [{"file": "gears.json", "at": ["gears"], "equals": 3}],
    }
)
COUNTED = Claim(
    id="C1",
    title="The gear count",
    statement="The widget of size 3 has 3 gears.",
    place=Place(file="log.md", heading="The gear count"),
    label="Checked by script",
    ideas=("I-1",),
    evidence=(Evidence(kind=Kind.SCRIPT, covers=Covers.WHOLE, check="count"),),
)
BOUNDED = Claim(
    id="C2",
    title="The gear bound",
    statement="Every widget of size n has at most n gears.",
    place=Place(file="log.md", heading="The gear bound"),
    label="By hand; one case counted",
    ideas=("I-2",),
    proof=(Step(n=1, text="A widget of size 1 has one gear."), Step(n=2, text="Adding a part adds a gear.")),
    evidence=(Evidence(kind=Kind.BY_HAND, covers=Covers.WHOLE),),
    looked_in=("the handbook of mechanisms",),
)
OBJECTED = Review(
    claim="C2",
    by=Role.CRITIC,
    run="20260102-120000-critic-small",
    wording=BOUNDED.wording,
    objections=(Objection(text="A part can be added without a gear.", step=2),),
)


def _idea(name: str, title: str, status: str) -> Idea:
    return Idea(
        id=name,
        title=title,
        operators=("an operator",),
        frames=("a frame",),
        statement=title,
        result="Done.",
        status=status,
        trust=("as typed",),
        known="not looked up",
        evidence=("count.py",),
        next_check="none",
        next_cost="none",
        rank=1,
        rank_reason="made up",
    )


# The second idea is typed "checked" though its claim rests on an argument by hand: a difference to be found.
IDEAS = Ideas(
    opening="widgets",
    hub="none",
    title="Widgets",
    run=1,
    date="2026-01-02",
    shape="a draft",
    frames=("a frame",),
    status_words=("idea only", "by hand", "partly checked", "checked"),
    ranking="made up",
    ideas=(_idea("I-1", "Count the gears", "checked"), _idea("I-2", "Bound the gears", "checked")),
)

MODELS = (
    '[models.small]\nname = "maker-small-1"\ntitle = "Small 1"\nknowledge = "2026-01"\nmost_written = 9000\n'
)
YES = """\
[[yes]]
id = "made-up-yes"
given = "2026-01-02 11:00"
record = "a made-up decision log"
covers = "One question to the small model."
roles = ["critic"]
models = ["small"]
questions_per_model = 1
tokens = 50000

[[yes]]
id = "made-up-probe-yes"
given = "2026-01-02 11:00"
record = "a made-up decision log"
covers = "The clean-start test of the small model."
roles = ["probe"]
models = ["small"]
questions_per_model = 2
tokens = 50000
"""
# Kept apart from the others: only the tests of a colleague round have it.
COLLEAGUE_YES = """
[[yes]]
id = "made-up-colleague-yes"
given = "2026-01-02 11:00"
record = "a made-up decision log"
covers = "One question to the small model as a colleague."
roles = ["colleague"]
models = ["small"]
questions_per_model = 1
tokens = 50000
"""
# What a critic might give back to the recipe "attack".
AN_ATTACK = {
    "working": "A lid is a part and has no gear.",
    "verdict": "gap",
    "weakest_step": 2,
    "objection": "A part can be added without a gear.",
    "test": "List the parts of the widget of size 4 and count those with a gear.",
    "counterexample": "",
}
# What a colleague might give back to the first question of a round.
A_VIEW: dict[str, Any] = {
    "reading": "A count and a bound; the bound rests on one case.",
    "to_try": [
        {"what": "Count the widget of size 4.", "why": "One case is thin.", "first_step": "Run it for 4."}
    ],
    "weakest": [
        {"where": "C2", "what": "Adding a part need not add a gear.", "settle": "List the parts of size 4."}
    ],
    "resembles": [
        {"where": "C2", "result": "The gear lemma (Example 1990).", "says": "It is known.", "sure": "unsure"}
    ],
}
# Stands where the program that carries a question to a model would stand. It writes down what it was handed
# and prints, in that program's form, the reply a test left beside it, so a test can read exactly what would
# have been sent and decide what comes back.
IN_THE_MODELS_PLACE = """\
#!PYTHON
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[1:]
handed = {"argv": argv, "stdin": sys.stdin.read(), "cwd": os.getcwd(), "env": dict(os.environ)}
with open(os.path.join(here, "handed.json"), "w") as out:
    json.dump(handed, out)
with open(os.path.join(here, "reply.json")) as left:
    reply = json.load(left)
model = argv[argv.index("--model") + 1]
start = {"type": "system", "subtype": "init", "model": model, "tools": ["StructuredOutput"]}
result = {
    "type": "result",
    "subtype": "success",
    "is_error": False,
    "result": reply["text"],
    "structured_output": reply["structured"],
    "usage": {"input_tokens": 900, "output_tokens": 120},
    "modelUsage": {model: {}},
}
print(json.dumps(start))
if reply.get("cut_off"):
    # As the real program does when a reply is cut off at the limit of what the model may write: it tells
    # the model so, and would then start it again. What it prints after that must never be read.
    told = {"role": "user", "content": [{"type": "text", "text": "Output token limit hit. Resume directly."}]}
    print(json.dumps({"type": "system", "subtype": "thinking_tokens", "estimated_tokens_delta": 700}))
    print(json.dumps({"type": "assistant", "message": {"id": "one", "usage": {"input_tokens": 900}}}))
    print(json.dumps({"type": "user", "isSynthetic": True, "message": told}), flush=True)
print(json.dumps(result))
"""


@dataclass(frozen=True)
class Project:
    root: Path  # the project's folder
    home: Path  # the suite's own folder beside it

    @property
    def folder(self) -> Path:
        """The folder of its one opening."""
        return self.root / SET

    @property
    def store(self) -> FileClaimSets:
        return FileClaimSets(self.root, ("tasks",))

    def handed(self) -> dict[str, Any] | None:
        """What the program in the model's place was handed, or None when it was not started since
        `forget` was last called."""
        path = self.root / "bin" / "handed.json"
        return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None

    def forget(self) -> None:
        (self.root / "bin" / "handed.json").unlink(missing_ok=True)

    def reply(self, structured: dict[str, Any] | None, text: str = "", *, cut_off: bool = False) -> None:
        """Decide what the program in the model's place gives back from now on. With `cut_off` the reply
        is cut off at the model's limit first, as the real program reports it."""
        reply = json.dumps({"structured": structured, "text": text, "cut_off": cut_off})
        (self.root / "bin" / "reply.json").write_text(reply, encoding="utf-8")

    def review(self, *reviews: Review) -> None:
        """Write the reviews of its opening, as a critic experiment would leave them."""
        text = written(ReviewsFile(version=2, reviews=reviews))
        (self.folder / "reviews.json").write_text(text, encoding="utf-8")

    def experiment(self, *questions: Asked) -> Path:
        """Write its one experiment, as the critic lab keeps them, and say where."""
        look = Experiment(version=1, id=LOOK, what="Whether a critic finds the gear.", questions=questions)
        path = self.root / "critic-lab" / "experiments" / f"{LOOK}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(written(look), encoding="utf-8")
        return path

    def round(self, *colleagues: Colleague, responses: tuple[Response, ...] = ()) -> Path:
        """Write its opening's one colleague round, as the suite keeps them, and say where."""
        held = Round(
            version=1,
            id=ROUND,
            what="What a colleague makes of it.",
            questions=colleagues,
            responses=responses,
        )
        self.store.write_round(SET, held)
        return self.folder / "colleagues" / f"{ROUND}.json"

    def allow_a_colleague(self, yes_id: str = "made-up-colleague-yes") -> None:
        """Add a yes that covers one question to the small model as a colleague."""
        with (self.root / "config" / "yes.toml").open("a", encoding="utf-8") as yeses:
            yeses.write(COLLEAGUE_YES.replace("made-up-colleague-yes", yes_id))

    def key(self, key: Key) -> None:
        """Write an answer key where the critic lab keeps its own."""
        path = self.root / "critic-lab" / "keys" / "key.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(written(key), encoding="utf-8")

    def change_the_script(self) -> None:
        """Change the script its check runs, without changing what the script does."""
        with (self.folder / "count.py").open("a", encoding="utf-8") as script:
            script.write("# looked at again\n")


def a_project(base: Path) -> Project:
    """A project under `base` with one opening: two claims, the check one of them names, two ideas, and a
    text whose one decimal comes from the table that check writes. No check has been run, so that table is
    not there yet."""
    project = Project(root=base / "project", home=base / "suite-home")
    program = project.root / "bin" / "in-the-models-place"
    files = {
        project.home / "private-strings.txt": "\n".join(PRIVATE) + "\n",
        project.root / "config" / "models.toml": MODELS,
        project.root / "config" / "yes.toml": YES,
        project.root / "config" / "programs.toml": (
            "[programs]\n"
            f'claude = "{program}"\n'
            f'python = "{sys.executable}"\n'
            'timeout = "timeout"\n'
            # Neither is on any PATH: a check runs without the lock, and a Lean check could not run.
            'og = "og-is-not-here"\n'
            'mlock = "mlock-is-not-here"\n'
        ),
        program: IN_THE_MODELS_PLACE.replace("PYTHON", sys.executable),
        project.folder / "log.md": LOG,
        project.folder / "count.py": COUNT_PY,
        project.folder / "note.txt": NOTE,
        project.folder / "ideas.json": IDEAS.model_dump_json(indent=2) + "\n",
        project.root / "docs" / "techniques" / "README.md": LIBRARY,
    }
    for path, text in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    program.chmod(0o755)
    project.reply(AN_ATTACK)
    project.store.write(ClaimSet(id=SET, claims=(COUNTED, BOUNDED), checks=(COUNT,)))
    ratio = FromOutput(kind="output", number="1.5", file="gears.json", at=("ratio",))
    project.store.write_sources(SET, "note", Sources(version=1, text="note.txt", numbers=(ratio,)))
    return project
