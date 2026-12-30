"""What a critic is shown.

A critic is worth something only while it has seen nothing but what its recipe is for. So there are five
views and nothing else, each made of a subject as it is laid out (subjects.py):

- for a critic that reads a proof: the claim's statement and the steps of its proof;
- for a critic that must work out the answer itself: the question the claim answers and the names of the
  numbers wanted, without the statement, the proof or any number of ours;
- for a critic that holds a claim against what it rests on: the statement, the argument by hand where one is
  written in steps, and each piece of evidence with how much it is said to cover, what its check says of
  itself, for a proof in Lean the file as it is written, and for a source that was opened the passages kept
  from it, word for word;
- for a critic that reads a text as a stranger would: the text;
- for a critic that holds a text against the question it answers: that question as it was put, and the text.

None holds the claim's title, the label typed by hand, where it was written down, which idea it came from,
or the name of a check. A recipe's question is made of a view and never of a claim, so it cannot show a
critic more even by mistake.
"""

from __future__ import annotations

from suite.critics.subjects import Claimed, Rests, Written
from suite.domain.claims import Covers, Kind, Step
from suite.domain.references import Passage
from suite.domain.shapes import Record


class View(Record):
    statement: str
    steps: tuple[Step, ...] = ()

    @property
    def proof(self) -> str:
        """The proof as numbered lines, as a critic reads it and points into it."""
        return "\n".join(f"Step {step.n}. {step.text}" for step in self.steps)


class Blind(Record):
    question: str = ""  # empty when no question is written for the claim
    wanted: tuple[str, ...] = ()  # the numbers it asks for, by name, in order

    @property
    def numbered(self) -> str:
        """The numbers wanted as numbered lines, in the order the answer must give them."""
        return "\n".join(f"{n}. {name}" for n, name in enumerate(self.wanted, start=1))


class Support(Record):
    """One piece of evidence, as a critic reads it who holds a claim against what it rests on."""

    kind: Kind
    covers: Covers
    what: str = ""  # which part or which instances, in the claim's own words
    declared: str = ""  # lean, script: what the check is declared to do or to prove
    theorems: tuple[str, ...] = ()  # lean: the theorems the file is checked for
    lean: str = ""  # lean: the file as it is written
    source: str = ""  # literature, hub: the work, the note
    opened: bool | None = None  # literature: whether the source itself was opened and read
    passages: tuple[Passage, ...] = ()  # literature: the passages it rests on, as they were kept


class Scoped(Record):
    statement: str
    steps: tuple[Step, ...] = ()  # the argument by hand, where it is written as numbered steps
    supports: tuple[Support, ...] = ()


class Read(Record):
    text: str = ""


class Put(Record):
    question: str = ""
    text: str = ""


def view(laid: Claimed) -> View:
    return View(statement=laid.claim.statement, steps=laid.claim.proof)


def blind(laid: Claimed) -> Blind:
    asked = laid.claim.forecast
    if asked is None:
        return Blind()
    return Blind(question=asked.question, wanted=tuple(one.name for one in asked.quantities))


def _support(one: Rests) -> Support:
    said = one.evidence
    return Support(
        kind=said.kind,
        covers=said.covers,
        what=said.what,
        declared=one.declared,
        theorems=one.theorems,
        lean=one.lean,
        source=said.source,
        opened=said.opened,
        passages=one.passages,
    )


def scoped(laid: Claimed) -> Scoped:
    return Scoped(
        statement=laid.claim.statement,
        steps=laid.claim.proof,
        supports=tuple(_support(one) for one in laid.rests),
    )


def read(laid: Written) -> Read:
    return Read(text=laid.text)


def put(laid: Written) -> Put:
    return Put(question=laid.question, text=laid.text)
