"""Made-up values for the tests: a model, a yes, a question, an answer, a door; each can be changed."""

from __future__ import annotations

from collections.abc import Callable
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from suite.domain import desk as desk_rules
from suite.domain.asking import (
    Answer,
    Carrier,
    Effort,
    Model,
    Question,
    Role,
    RunRecord,
    StartUp,
    Status,
    Usage,
    Yes,
)
from suite.domain.checks import LeanCheck, Outcome, Result, ScriptCheck, Verdict, declaration, fingerprint
from suite.domain.claims import Claim, Covers, Evidence, Kind, Place
from suite.domain.claimsets import ClaimSet
from suite.domain.desk import EMPTY, Desk, Guarded, Named, Press, Shown
from suite.domain.desk import Entry as DeskEntry
from suite.domain.desk import Kind as PressKind
from suite.domain.hub import Found, Look
from suite.domain.ideas import Domain, Frame, Idea, Ideas, MadeBy, RunMade, Where
from suite.domain.ideas import Stands as IdeaStands
from suite.domain.keys import Entry, Key, Mistake, Planted
from suite.domain.openings import Opening
from suite.domain.references import Kept, Passage, Reference
from suite.domain.shapes import Broken
from suite.models.standin import StandIn
from suite.services.door import Door
from suite.store.ledger import FileLedger

MODEL = Model(key="small", name="maker-small-1", title="Small 1", knowledge="2026-01", most_written=9000)
OTHER_MODEL = Model(
    key="large", name="maker-large-1", title="Large 1", knowledge="2026-01", most_written=20_000
)
MODELS = {MODEL.key: MODEL, OTHER_MODEL.key: OTHER_MODEL}
# Nobody's: the tests never hold a real private string.
PRIVATE = ("Jordan Example", "jexample@example.org", "/home/jexample")
NOON = datetime(2026, 1, 2, 12, 0, 0, tzinfo=timezone(timedelta(hours=-8)))
# A made-up carrier: it adds one answer tool, one agent, one plug-in and up to 100 tokens of its own text.
CARRIER = Carrier(
    answer_tool="GiveAnswer",
    agents=frozenset({"built-in-agent"}),
    plugins=frozenset({"built-in-plugin"}),
    tokens=100,
    standing_text="You are carried by a made-up program. Today's date is 2026-01-02.",
    tells=("The account is held by [private].",),
)


def a_question(**changes: Any) -> Question:
    fields: dict[str, Any] = {
        "role": Role.CRITIC,
        "model": MODEL.key,
        "purpose": "A made-up question.",
        "system": "You check one claim.",
        "prompt": "Is step 2 justified?",
        "effort": Effort.LOW,
        "max_output_tokens": 1000,
    }
    return Question(**(fields | changes))


def a_yes(**changes: Any) -> Yes:
    fields: dict[str, Any] = {
        "id": "made-up-yes",
        "given": "2026-01-02 11:00",
        "record": "a made-up decision log",
        "covers": "Two questions to the small model.",
        "roles": frozenset({Role.CRITIC}),
        "models": frozenset({MODEL.key}),
        "questions_per_model": 2,
        "tokens": 10_000,
    }
    return Yes(**(fields | changes))


def a_start(**changes: Any) -> StartUp:
    fields: dict[str, Any] = {
        "model": MODEL.name,
        "tools": (),
        "mcp_servers": (),
        "skills": (),
        "commands": (),
        "agents": (),
        "plugins": (),
        "key_source": "none",
        "carrier_version": "0.0.0",
    }
    return StartUp(**(fields | changes))


def an_answer(**changes: Any) -> Answer:
    fields: dict[str, Any] = {
        "raw": "{}",
        "text": "Step 2 is justified.",
        "start": a_start(),
        "models_used": (MODEL.name,),
        "usage": Usage(input=40, output=60),
    }
    return Answer(**(fields | changes))


def a_record(**changes: Any) -> RunRecord:
    question = changes.pop("question", a_question())
    fields: dict[str, Any] = {
        "id": "20260102-120000-critic-small",
        "at": NOON.isoformat(),
        "status": Status.ANSWERED,
        "question": question,
        "model_name": changes.pop("model_name", None) or MODELS[question.model].name,
        "yes": "made-up-yes",
        "estimate": 1500,
        "answer": an_answer(),
    }
    return RunRecord(**(fields | changes))


def a_door(
    tmp_path: Path, *answers: Answer, private: tuple[str, ...] = PRIVATE, **yes_changes: object
) -> Door:
    yes = a_yes(**yes_changes)
    return Door(
        runner=StandIn(answers, CARRIER),
        ledger=FileLedger(tmp_path / "runs"),
        models=MODELS,
        yeses={yes.id: yes},
        private=private,
        now=lambda: NOON,
    )


def asked(door: Door) -> list[str]:
    assert isinstance(door.runner, StandIn)
    return [model_name for _, model_name in door.runner.asked]


def a_claim(**changes: Any) -> Claim:
    fields: dict[str, Any] = {
        "id": "C1",
        "title": "A made-up claim",
        "statement": "Every widget of size n has at most n gears.",
        "place": Place(file="log.md", heading="The statements"),
        "label": "By hand",
        "evidence": (Evidence(kind=Kind.SCRIPT, covers=Covers.WHOLE, check="count"),),
    }
    return Claim(**(fields | changes))


# What stands for the made-up claim's statement as it is worded: a look at that claim names it.
WORDING = a_claim().wording

A_SCRIPT = ScriptCheck(
    kind="script", id="count", what="Counts the gears of every small widget.", script="count.py", seconds=20
)
COUNT_PY = "print(3)\n"
A_PROOF = LeanCheck(
    kind="lean compile", id="gears", what="The gear bound.", file="lean/Gears.lean", theorems=("Gears.bound",)
)


def an_idea(**changes: Any) -> Idea:
    """A made-up idea: a candidate, made by step 1 of run 1, with one picture from a made-up domain."""
    fields: dict[str, Any] = {
        "id": "R-1",
        "title": "Count gears",
        "made_by": MadeBy(run=1, step=1),
        "operators": ("an operator",),
        "frames": (Frame(domain="clockwork", picture="a frame"),),
        "statement": "Count them.",
        "result": "Counted.",
        "status": "checked",
        "trust": ("checked by script",),
        "known": "not looked up",
        "evidence": ("count.py",),
        "next_check": "none",
        "next_cost": "none",
        "stands": IdeaStands(where=Where.CANDIDATE, rank=1, why="It is the only one."),
    }
    return Idea(**(fields | changes))


A_DOMAIN = Domain(name="clockwork", short="Clock", given_as="clockwork and its gears")
A_REASON = "A dead end after work"


def some_ideas(*ideas: Idea, **changes: Any) -> Ideas:
    """A made-up record of ideas: one run, one domain, one reason an idea can be set aside under."""
    fields: dict[str, Any] = {
        "version": 1,
        "opening": "made-up",
        "hub": "none",
        "title": "Widgets",
        "runs": (RunMade(n=1, on=date(2026, 1, 2)),),
        "domains": (A_DOMAIN,),
        "reasons": (A_REASON,),
        "ideas": ideas,
    }
    return Ideas(**(fields | changes))


def ranked(*ideas: Idea, below: int = 0) -> tuple[Idea, ...]:
    """The ideas as the kept ideas of a record, in this order: ranked from 1, the last `below` of them
    below the line."""
    line = len(ideas) - below
    return tuple(
        idea.model_copy(
            update={
                "stands": IdeaStands(
                    where=Where.CANDIDATE if at < line else Where.BELOW, rank=at + 1, why=idea.stands.why
                )
            }
        )
        for at, idea in enumerate(ideas)
    )


def put_aside(idea: Idea, reason: str = A_REASON, why: str = "It led nowhere.") -> Idea:
    return idea.model_copy(update={"stands": IdeaStands(where=Where.ASIDE, reason=reason, why=why)})


def a_claim_set(**changes: Any) -> ClaimSet:
    """A small claim set that holds together: one claim, the script check it names, the files they need."""
    fields: dict[str, Any] = {
        "id": "tasks/made-up",
        "claims": (a_claim(),),
        "checks": (A_SCRIPT,),
        "files": frozenset({"log.md", "count.py", "claims.json", "checks.json"}),
        "headings": {"log.md": ("A made-up log", "The statements")},
    }
    return ClaimSet(**(fields | changes))


# The text taken from a made-up source that was read: a line ends inside a sentence, and two words carry
# letters joined into one sign, as text taken from a PDF does.
A_COPY = (
    "Gears of Widgets\nB. Author\n\nAbstract\nWe show that every widget of size n has at most n gears, "
    "and that this is tight for the ef\ufb01cient widgets de\ufb01ned\nin Section 2.\n"
).encode()
A_PASSAGE = Passage(n=1, where="the abstract", words="every widget of size n has at most n gears")


def a_reference(**changes: Any) -> Reference:
    """A made-up source that was opened, with one passage kept from it and the copy it was read in."""
    fields: dict[str, Any] = {
        "id": "author-1990",
        "work": "B. Author, 'Gears of Widgets' (1990), Journal of Mechanisms 3",
        "read_at": "https://example.org/gears.pdf",
        "read_on": date(2026, 1, 2),
        "read_by": "a reader",
        "kept": Kept(file="author-1990/paper.txt", fingerprint=fingerprint(A_COPY)),
        "passages": (A_PASSAGE,),
    }
    return Reference(**(fields | changes))


def a_planted(**changes: Any) -> Planted:
    fields: dict[str, Any] = {
        "kind": Mistake.ALGEBRA_SLIP,
        "steps": (2,),
        "wrong": "Step 2 adds a gear where it should add none.",
        "sound": "A widget of size n has n - 1 gears.",
        "check": A_SCRIPT.id,
    }
    return Planted(**(fields | changes))


def a_key(*entries: Entry, to: str = "tasks/made-up") -> Key:
    """The key to the made-up claim set. Unless entries are given, its one claim has a planted mistake."""
    planted = Entry(item="C1", drawn_from="a made-up claim", planted=a_planted())
    return Key(version=1, to=to, entries=entries or (planted,))


def a_key_set(**changes: Any) -> ClaimSet:
    """A folder that holds the key to the made-up claim set and the check behind it, and no claim."""
    fields: dict[str, Any] = {
        "id": "lab/keys",
        "checks": (A_SCRIPT,),
        "key": a_key(),
        "files": frozenset({"count.py", "key.json", "checks.json"}),
    }
    return ClaimSet(**(fields | changes))


def a_folder(root: Path, name: str = "tasks/made-up") -> Path:
    """The files of that claim set on disk, without its records."""
    folder = root / name
    folder.mkdir(parents=True)
    (folder / "log.md").write_text("# A made-up log\n\nSome words.\n\n## The statements\n", encoding="utf-8")
    (folder / "count.py").write_text(COUNT_PY, encoding="utf-8")
    return folder


def a_verdict(**changes: Any) -> Verdict:
    fields: dict[str, Any] = {"outcome": Outcome.PASSED, "seconds": 1.5, "by": "Python 3.10.12"}
    return Verdict(**(fields | changes))


def a_result(**changes: Any) -> Result:
    """The made-up claim set's script check, run at noon on the files as `a_folder` makes them."""
    fields: dict[str, Any] = {
        "check": A_SCRIPT.id,
        "at": NOON,
        "declared": declaration(A_SCRIPT),
        "read": {"count.py": fingerprint(COUNT_PY.encode())},
        "verdict": a_verdict(),
    }
    return Result(**(fields | changes))


# ---------- what the pages read, in the place of the folders ----------


def an_opening(
    name: str = "made-up", title: str = "How many gears has a widget?", short: str = ""
) -> ClaimSet:
    """An opening as the pages need it for their frame: a claim set that says what it is called."""
    return ClaimSet(id=f"tasks/{name}", opening=Opening(version=1, title=title, short=short))


def a_look(hour: int = 7, found: Found = Found.OFF, day: int = 2) -> Look:
    return Look(at=NOON.replace(day=day, hour=hour), found=found)


class SomeOpenings:
    """Claim sets held in the test, in the place of folders. One named in `broken` cannot be read."""

    def __init__(self, *held: ClaimSet, broken: tuple[str, ...] = ()) -> None:
        self.held = {one.id: one for one in held}
        self.broken = broken
        self.loads = 0

    def ids(self) -> list[str]:
        return sorted({*self.held, *self.broken})

    def load(self, claim_set_id: str) -> ClaimSet:
        self.loads += 1
        if claim_set_id in self.broken:
            raise Broken(f"{claim_set_id}/claims.json: version: Input should be 1")
        return self.held[claim_set_id]


class SomeLooks:
    """The looks at the hub held in the test. With `broken` their record cannot be read, and says that."""

    def __init__(self, *looks: Look, broken: str = "") -> None:
        self.held, self.broken = looks, broken

    def looks(self) -> tuple[Look, ...]:
        if self.broken:
            raise Broken(self.broken)
        return self.held


def a_press(kind: PressKind = PressKind.ANSWER, **changes: Any) -> Press:
    """A made-up press: an answer to a question unless another kind is named."""
    fields: dict[str, Any] = {"kind": kind, "about": Named(id="q-colour", words="Which colour?")}
    if kind is PressKind.NOTE:
        fields |= {"about": Named(id="/a-page#line-2", words="line 2 of a page"), "note": "Say this plainer."}
    elif kind is PressKind.STOP:
        fields |= {
            "about": Named(id="text widgets/note", words="the post of the note on widgets"),
            "what": Named(id="yes-back", words="My yes is taken back"),
            "guards": Guarded.POST,
        }
    elif kind is PressKind.REQUEST:
        fields |= {
            "about": Named(id="idea widgets/7", words="the idea of counting gears"),
            "what": Named(id="bring-back", words="Bring it back"),
        }
    else:
        fields |= {"what": Named(id="blue", words="Blue")}
    return Press(**(fields | changes))


class MemoryDesk:
    """A desk's store that keeps everything in the test: the record, and when the owner last wrote."""

    def __init__(self, desk: Desk = EMPTY, wrote_at: datetime | None = None) -> None:
        self.desk, self.wrote_at = desk, wrote_at

    def read(self) -> Desk:
        return self.desk

    def wrote(self) -> datetime | None:
        return self.wrote_at

    def change[Out](self, change: Callable[[Desk], tuple[Desk, Out]]) -> Out:
        self.desk, made = change(self.desk)
        return made


class Clock:
    """A clock for a test: each reading is one minute after the last, from noon."""

    def __init__(self) -> None:
        self.at = NOON

    def __call__(self) -> datetime:
        self.at += timedelta(minutes=1)
        return self.at


class ADesk:
    """A desk that a test fills step by step, each step a minute after the last, from noon: what the owner
    does on the pages, what Claude does from the command line, and the owner writing to Claude."""

    def __init__(self) -> None:
        self.desk, self.clock = EMPTY, Clock()
        self.wrote: datetime | None = None

    def keep(self, press: Press) -> DeskEntry:
        self.desk, entry = desk_rules.keep(self.desk, press, self.clock())
        return entry

    def send(self) -> None:
        self.desk, _ = desk_rules.send(self.desk, self.clock())

    def take_back(self, entry_id: str) -> None:
        self.desk = desk_rules.take_back(self.desk, entry_id, self.clock())

    def read(self) -> None:
        self.desk, _ = desk_rules.pick_up(self.desk, self.clock())

    def answer(self, entry_id: str, says: str) -> None:
        self.desk = desk_rules.reply(self.desk, entry_id, says, self.clock())

    def writes(self) -> None:
        self.wrote = self.clock()

    @property
    def shown(self) -> tuple[Shown, ...]:
        return desk_rules.sheet(self.desk, self.wrote).shown
