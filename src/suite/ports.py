"""The interfaces between the suite's rules and the outside: each has a real form and a stand-in for tests."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping, Sequence
from datetime import datetime
from typing import Protocol

from suite.domain.asking import Answer, Carrier, Question, RunRecord
from suite.domain.checks import Check, Result, Verdict
from suite.domain.claimsets import ClaimSet
from suite.domain.desk import Desk, Entry, Press, Sheet
from suite.domain.experiments import Experiment
from suite.domain.explorations import Exploration, Technique
from suite.domain.hub import Look
from suite.domain.ideas import Ideas
from suite.domain.ready import TextNow
from suite.domain.reviews import Review
from suite.domain.rounds import Round
from suite.domain.runs import Run
from suite.domain.texts import Text
from suite.domain.waiting import Waiting


class ModelRunner(Protocol):
    """Carries one question to one model and brings back whatever came of it. It never raises for a failed
    question: the answer's `error` says what went wrong, and `raw` keeps what was printed."""

    @property
    def carrier(self) -> Carrier:
        """What this way of carrying a question adds to a clean start by its own doing."""
        ...

    def ask(self, question: Question, model_name: str) -> Answer: ...

    def read(self, printed: str) -> Answer:
        """What was printed for one question, read as an answer by the rules as they stand now. It knows
        nothing of how the run was started or why it ended, beyond what was printed."""
        ...


class Ledger(Protocol):
    """The one log of questions to models."""

    def write(self, record: RunRecord) -> None: ...

    def records(self) -> Sequence[RunRecord]:
        """Every question that was really tried, oldest first; dry runs are not among them."""
        ...

    def record(self, record_id: str) -> RunRecord | None:
        """One question that was really tried, by its id; None when there is none of that id."""
        ...

    def taken(self, record_id: str) -> bool: ...


class ClaimSets(Protocol):
    """The claim sets of the project: the openings under tasks/, and the critic lab's planted items."""

    def ids(self) -> Sequence[str]: ...

    def load(self, claim_set_id: str) -> ClaimSet:
        """The claim set as its folder holds it now. Raises `Broken` when there is no such folder or one of
        its files cannot be read as its shape."""
        ...


class Experiments(Protocol):
    """The critic lab's experiments."""

    def ids(self) -> Sequence[str]: ...

    def load(self, experiment_id: str) -> Experiment:
        """The experiment as it is written now. Raises `Broken` when there is none of that name or its file
        cannot be read as its shape."""
        ...

    def write(self, experiment: Experiment) -> None: ...


class ReadableClaimSets(ClaimSets, Protocol):
    """The claim sets as tracing a text's numbers needs them: what one of their files says."""

    def text(self, claim_set_id: str, name: str) -> str | None:
        """What one file of the claim set holds, or None when it is not there or is not text."""
        ...


class TextClaimSets(ReadableClaimSets, Protocol):
    """The claim sets as keeping the record of a text on its way out needs them."""

    def write_text(self, claim_set_id: str, text: Text) -> None:
        """Write the record of one text of the claim set, in the place of what was written before."""
        ...


class RoundClaimSets(ReadableClaimSets, Protocol):
    """The claim sets as a colleague round needs them: what their files say, and a place for the round."""

    def write_round(self, claim_set_id: str, held: Round) -> None:
        """Write one colleague round of the claim set, in the place of what was written of it before."""
        ...


class ReviewedClaimSets(ClaimSets, Protocol):
    """The claim sets as recording a look needs them: a place for the reviews of each."""

    def write_reviews(self, claim_set_id: str, reviews: Sequence[Review]) -> None:
        """Write the reviews of the claim set, in the place of what was written of them before."""
        ...


class IdeaClaimSets(ClaimSets, Protocol):
    """Claim sets whose record of ideas can be written."""

    def write_ideas(self, claim_set_id: str, ideas: Ideas) -> None:
        """Write the record of ideas of a claim set, whole."""
        ...


class ExploredClaimSets(ClaimSets, Protocol):
    """Claim sets whose runs of the exploration can be written."""

    def write_exploration(self, claim_set_id: str, run: Exploration) -> None:
        """Write the record of one run of the exploration of a claim set, whole."""
        ...


class Manual(Protocol):
    """The owner's manual of exploration techniques."""

    def techniques(self) -> Sequence[Technique]:
        """The techniques it names, in the order of their codes; none when there is no manual."""
        ...


class KeptCopies(Protocol):
    """The copies of opened sources that are kept on this computer, outside the project's history."""

    def read(self, file: str) -> bytes | None:
        """What one kept copy holds now, or None when it is not on this computer. `file` is the path a
        reference names it by."""
        ...


class Library(Protocol):
    """The technique library."""

    def page(self) -> str | None:
        """Its one page that lists every technique, or None when there is no library."""
        ...


class FingerprintedClaimSets(ClaimSets, Protocol):
    """The claim sets as saying where their checks stand needs them: what their files hold now. Nothing
    here can run a check or keep a result."""

    def fingerprints(self, claim_set_id: str, names: Iterable[str]) -> dict[str, str]:
        """The fingerprint of each named file of the claim set that is there now."""
        ...


class CheckedClaimSets(FingerprintedClaimSets, Protocol):
    """The claim sets as running their checks needs them: what their files hold now, and a place for each
    result."""

    def add_result(self, claim_set_id: str, result: Result) -> None:
        """Add one result to the claim set's results. Earlier results are never changed."""
        ...


class CheckRunner(Protocol):
    """Runs one check of a claim set on a copy of the files it may read, `inputs`, and no others. It never
    raises for a check that fails or cannot be run: the verdict says so."""

    def run(self, claim_set_id: str, check: Check, inputs: Sequence[str]) -> Verdict: ...


class HubLooks(Protocol):
    """Every look Claude took at the hub's state, oldest first. Looking is Claude's to do; this only keeps
    what each look found."""

    def looks(self) -> Sequence[Look]: ...


class DeskReader(Protocol):
    """The owner's desk as whoever only reads it is handed it."""

    def read(self) -> Desk: ...

    def wrote(self) -> datetime | None:
        """When the owner last wrote to Claude in the conversation; None when no message of theirs is
        recorded, or the record of it cannot be read."""
        ...


class DeskStore(DeskReader, Protocol):
    """Where the owner's desk is kept: outside the project's folder, so that their own words stay on this
    computer."""

    def change[Out](self, change: Callable[[Desk], tuple[Desk, Out]]) -> Out:
        """Read the desk, change it and write it as one step, and hand back what the change made. A second
        writer waits its turn; a change that refuses leaves the desk as it was."""
        ...


class OwnersSide(Protocol):
    """The owner's side of the desk, as a page is handed it: everything on it is shown, a press is kept,
    what is kept is sent, and an entry is taken back. Nothing here reads for Claude or answers for Claude."""

    def sheet(self) -> Sheet:
        """Everything on the desk as it stands, what is kept and not sent included."""
        ...

    def keep(self, press: Press) -> Entry: ...

    def send(self) -> Sequence[Entry]:
        """Send everything kept, and say what went."""
        ...

    def take_back(self, entry_id: str) -> None: ...


class WaitingRead(Protocol):
    """What waits for the owner's word, in Claude's wording. It is read, never written, by the suite."""

    def read(self) -> Waiting: ...


class RunsRead(Protocol):
    """The log of questions to models as a page is handed it: when each was asked, of which model, in which
    role. Nothing here asks a model, and nothing of what was sent or printed is handed over."""

    def runs(self) -> Mapping[str, Run]:
        """Every question that was really tried, by its id."""
        ...


class TextsShown(Protocol):
    """The texts on their way out, each with what is worked out about it now. Nothing is run and nothing is
    written: the records, the looks at the hub and the owner's desk are read as they stand."""

    def of(self, claim_set_id: str) -> Sequence[TextNow]:
        """Every text of one opening, in the order of their names."""
        ...
