"""A made-up text on its way out, with everything its ten conditions are worked out from: each can be
changed. As `some_facts` makes them, every condition is met and the text may go."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from datetime import datetime, timedelta
from typing import Any

from suite.domain import hub
from suite.domain.asking import Role
from suite.domain.checks import Standing
from suite.domain.claims import Claim
from suite.domain.claimsets import ClaimSet
from suite.domain.ready import Facts
from suite.domain.reviews import Objection, Review
from suite.domain.texts import (
    ASKER,
    READER,
    Answers,
    Asked,
    Known,
    Line,
    Look,
    Point,
    Reading,
    Reread,
    Sentence,
    Text,
    Word,
    Yes,
    exact,
    mark_of,
)
from suite.ports import Manual, RunsRead
from suite.services.desk import OwnersDesk
from suite.services.texts import Texts
from suite.views.pages import Pages
from tests.project import BOUNDED, COUNT, COUNTED, SET, Project
from tests.support import NOON, PRIVATE, MemoryDesk, SomeLooks, a_look, a_result
from tests.waiting import SomeQuestions

NAME = "answer"
FILE = f"hand-in/{NAME}/text.txt"
QUESTION_FILE = "hand-in/question.txt"
QUESTION = "How many gears has a widget of size n? Cite a source for any known value."
# Four lines: a setting, a counted case, a bound argued by hand, and what is left out.
WORDS = (
    "Gears of a widget. (Sizes are counted in parts.)\n\n"
    "1. The widget of size 3 has 3 gears. [computed]\n"
    "Every widget of size n has at most n gears. [argued]\n\n"
    "Not covered: widgets without parts."
)
MARK = mark_of(exact(WORDS))
LINES = (
    Line(begins="Gears of a widget.", sentences=(0,)),
    Line(begins="1. The widget", sentences=(1,)),
    Line(begins="Every widget", sentences=(2,)),
    Line(begins="Not covered:", sentences=(3,)),
)
SENTENCES = (
    Sentence(n=0, short="The title and the setting", rests="definitions"),
    Sentence(
        n=1,
        short="The widget of size 3 has 3 gears",
        known=(Known(word=Word.COMPUTED, reach="size 3"),),
        claims=("C1",),
        rests="C1",
        holds="Check `count`: the gears of the widget of size 3.",
    ),
    Sentence(
        n=2,
        short="At most n gears",
        known=(Known(word=Word.ARGUED),),
        claims=("C2",),
        rests="C2, steps 1 and 2",
        holds="The proof in C2. Sentence 1 is its first case.",
    ),
    Sentence(n=3, short="Not covered", rests="what the text leaves out"),
)
POINTS = (
    Point(
        n=1,
        point="The bound is stated and not derived. It should say why.",
        looks=(ASKER,),
        tested="C2's proof read again. It is two steps.",
        changed="The reason is in sentence 2.",
    ),
    Point(
        n=2,
        point="What a size is goes unsaid.",
        looks=(READER,),
        tested="Read against sentence 0.",
        stood=False,
        verdict="Stands for a stranger only",
        changed="Nothing: sentence 0 says it.",
    ),
)
# When the made-up hub was last looked at, when its question was read again, and the moment of asking.
LOOKED, REREAD, NOW = NOON, NOON + timedelta(minutes=5), NOON + timedelta(minutes=10)
HUB_ON = hub.Standing(found=hub.Found.ON, looked=LOOKED, since=LOOKED)
HUB_OFF = hub.Standing(found=hub.Found.OFF, looked=LOOKED, since=LOOKED)


def a_text(words: str = WORDS, **changes: Any) -> Text:
    """The record of the made-up text: looked at and approved as `words` have it, its question read again."""
    mark = mark_of(exact(words))
    fields: dict[str, Any] = {
        "version": 1,
        "name": NAME,
        "title": "The answer on gears",
        "short": "The answer",
        "file": FILE,
        "limit": 2000,
        "answers": Answers(
            hub="a-hub",
            question="q-1",
            file=QUESTION_FILE,
            asks=Reading(of=mark_of(QUESTION), lead="It asks how many gears a widget has."),
        ),
        "says": Reading(of=mark, lead="A widget has no more gears than parts.", parts=("Part 1: a count.",)),
        "lines": LINES,
        "sentences": SENTENCES,
        "looks": (
            Look(recipe=READER, run="20260102-120100-critic-small", saw=mark),
            Look(recipe=ASKER, run="20260102-120200-critic-small", saw=mark),
        ),
        "points": POINTS,
        "yes": Yes(at=NOON, of=mark, where="in the conversation"),
        "reread": Reread(at=REREAD, found=Asked.AS_IT_WAS),
    }
    return Text(**(fields | changes))


def looked_at(claim: Claim, part: str = "", *objections: Objection) -> Review:
    """A critic's look at a statement as it is worded now: at all of it unless `part` names less."""
    return Review(
        claim=claim.id,
        by=Role.CRITIC,
        run="20260102-115900-critic-small",
        wording=claim.wording,
        part=part,
        objections=objections,
    )


REVIEWS = (looked_at(COUNTED), looked_at(BOUNDED))
PASSES = {COUNT.id: Standing(check=COUNT.id, last=a_result(check=COUNT.id))}


def an_opening_with(*texts: Text, **changes: Any) -> ClaimSet:
    """The made-up opening with its two statements looked at, and these texts."""
    fields: dict[str, Any] = {
        "id": SET,
        "claims": (COUNTED, BOUNDED),
        "checks": (COUNT,),
        "reviews": REVIEWS,
        "texts": texts,
    }
    return ClaimSet(**(fields | changes))


def some_facts(text: Text | None = None, **changes: Any) -> Facts:
    """Everything the conditions of the made-up text are worked out from, with all ten met."""
    text = text or a_text()
    fields: dict[str, Any] = {
        "text": text,
        "words": WORDS,
        "claim_set": an_opening_with(text),
        "standings": PASSES,
        "trace": None,
        "private": PRIVATE,
        "hub": HUB_ON,
        "held": None,
        "now": NOW,
    }
    return Facts(**(fields | changes))


def on_disk(project: Project, text: Text | None = None, words: str = WORDS) -> Text:
    """Write the made-up text, its question and its record into the project's opening, with the looks at
    the two statements it rests on; returns the record."""
    text = text or a_text(words)
    files = {FILE: words + "\n", QUESTION_FILE: QUESTION + "\n"}
    for name, held in files.items():
        path = project.folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(held, encoding="utf-8")
    project.review(*REVIEWS)
    project.store.write_text(SET, text)
    return text


def the_texts(
    project: Project,
    desk: MemoryDesk,
    looks: SomeLooks,
    now: Callable[[], datetime] = lambda: NOW,
) -> Texts:
    """The texts of the made-up project as the suite reads them, with the check of its opening passing."""
    return Texts(project.store, lambda _: tuple(PASSES.values()), looks, desk, PRIVATE, now)


def the_pages(
    project: Project,
    desk: MemoryDesk | None = None,
    looks: SomeLooks | None = None,
    now: Callable[[], datetime] = lambda: NOW,
    questions: SomeQuestions | None = None,
    runs: RunsRead | None = None,
    titles: Mapping[str, str] | None = None,
    manual: Manual | None = None,
) -> Pages:
    """The pages over the made-up project as the suite wires them, with the check of its opening passing,
    the hub found on at noon unless other looks are given, a desk kept in the test, and the made-up
    questions for the owner. Without `runs` the log of questions to other models holds none."""
    desk = desk or MemoryDesk()
    looks = looks or SomeLooks(a_look(12, hub.Found.ON))
    texts = the_texts(project, desk, looks, now)
    return Pages(
        project.store,
        looks,
        texts,
        OwnersDesk(desk, now),
        questions or SomeQuestions(),
        standings=lambda _: tuple(PASSES.values()),
        runs=runs,
        titles=titles,
        manual=manual,
    )
