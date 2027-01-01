"""A claim set: one folder's claims, the checks declared for them, and its ideas if it has any.

An opening is a claim set; so is the critic lab's set of planted items, and so is the folder that holds
their answer key with the checks behind it. Every file of the folder is optional, so a folder with a finding
and a script and nothing else is a claim set with no claims."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable

from suite.domain.checks import Check, Result, ScriptCheck, named
from suite.domain.claims import Claim
from suite.domain.explorations import Exploration
from suite.domain.explorations import problems as problems_of_search
from suite.domain.ideas import Ideas
from suite.domain.keys import Key
from suite.domain.numbers import FromOutput, Sources
from suite.domain.openings import Opening
from suite.domain.readings import Readings
from suite.domain.readings import problems as problems_of_readings
from suite.domain.references import Passage, Reference
from suite.domain.reviews import Review
from suite.domain.rounds import Round
from suite.domain.shapes import Record
from suite.domain.texts import Text


class NotThere(Exception):
    """A claim or a check was named that its claim set does not hold. The message says which it does hold."""


class ClaimSet(Record):
    id: str  # its folder, from the project's folder: tasks/475edf736ec8
    claims: tuple[Claim, ...] = ()
    checks: tuple[Check, ...] = ()
    results: tuple[Result, ...] = ()  # every run of a check, in the order they were made
    ideas: Ideas | None = None
    explorations: tuple[Exploration, ...] = ()  # the runs of the search on it, in the order of their numbers
    told: dict[int, dict[int, str]] = {}  # what each run's log tells of its steps, by run and by step
    opening: Opening | None = None  # what the opening is called, where the folder says so
    sources: dict[str, Sources] = {}  # the declared sources of a text's numbers, by the file they are in
    references: tuple[Reference, ...] = ()  # the sources that were opened, with the passages kept from each
    reviews: tuple[Review, ...] = ()  # what other models, asked about a claim, objected to
    rounds: tuple[Round, ...] = ()  # its colleague rounds: who was asked, and the answer to each point
    texts: tuple[Text, ...] = ()  # its texts on their way out to the hub, in the order of their names
    readings: Readings | None = None  # Claude's plain words about it, each tied to what it reads
    key: Key | None = None  # the answer key to another claim set's items, if this folder holds one
    files: frozenset[str] = frozenset()  # every file of the folder, as paths from it
    headings: dict[str, tuple[str, ...]] = {}  # the headings of each Markdown file among them

    def claim(self, claim_id: str) -> Claim:
        for claim in self.claims:
            if claim.id == claim_id:
                return claim
        held = ", ".join(claim.id for claim in self.claims) or "none"
        raise NotThere(f"{self.id} holds no claim '{claim_id}' (it holds: {held})")

    def check(self, check_id: str) -> Check:
        for check in self.checks:
            if check.id == check_id:
                return check
        declared = ", ".join(check.id for check in self.checks) or "none"
        raise NotThere(f"{self.id} declares no check '{check_id}' (it declares: {declared})")

    def text(self, name: str) -> Text:
        for text in self.texts:
            if text.name == name:
                return text
        held = ", ".join(text.name for text in self.texts) or "none"
        raise NotThere(f"{self.id} holds no text '{name}' (it holds: {held})")

    def passages(self, reference_id: str, numbers: Iterable[int]) -> tuple[Passage, ...]:
        """The passages of one of its references, by their numbers."""
        reference = next((one for one in self.references if one.id == reference_id), None)
        if reference is None:
            held = ", ".join(one.id for one in self.references) or "none"
            raise NotThere(f"{self.id} holds no reference '{reference_id}' (it holds: {held})")
        found = tuple(reference.passage(n) for n in numbers)
        if None in found:
            raise NotThere(f"{self.id}: the reference '{reference_id}' does not hold every passage named")
        return tuple(one for one in found if one is not None)


def _twice(ids: Iterable[str]) -> list[str]:
    return sorted(name for name, times in Counter(ids).items() if times > 1)


def _of_claims(claim_set: ClaimSet) -> list[str]:
    checks = {check.id for check in claim_set.checks}
    ideas = set() if claim_set.ideas is None else {idea.id for idea in claim_set.ideas.ideas}
    found = [f"the claim '{name}' is there more than once" for name in _twice(c.id for c in claim_set.claims)]
    for claim in claim_set.claims:
        place = claim.place
        if place.file not in claim_set.files:
            found.append(f"claim {claim.id}: it points at '{place.file}', which is not in the folder")
        elif place.heading not in claim_set.headings.get(place.file, ()):
            found.append(f"claim {claim.id}: '{place.file}' has no heading '{place.heading}'")
        found += [
            f"claim {claim.id}: it names the check '{name}', which is not declared"
            for name in claim.checks
            if name not in checks
        ]
        found += [
            f"claim {claim.id}: it names the idea '{name}', which ideas.json does not hold"
            for name in claim.ideas
            if name not in ideas
        ]
    return found


def _of_checks(claim_set: ClaimSet) -> list[str]:
    used = {name for claim in claim_set.claims for name in claim.checks}
    used |= set() if claim_set.key is None else set(claim_set.key.checks)
    unused = "no claim's evidence names it" + ("" if claim_set.key is None else ", nor does the key")
    found = [f"the check '{name}' is there more than once" for name in _twice(c.id for c in claim_set.checks)]
    for check in claim_set.checks:
        found += [
            f"check {check.id}: '{name}' is not in the folder"
            for name in named(check)
            if name not in claim_set.files
        ]
        if check.id not in used:
            found.append(f"check {check.id}: {unused}")
    written = (name for check in claim_set.checks if isinstance(check, ScriptCheck) for name in check.writes)
    found += [f"the file '{name}' is written by more than one check" for name in _twice(written)]
    return found


def _of_sources(claim_set: ClaimSet) -> list[str]:
    found = []
    for name, sources in sorted(claim_set.sources.items()):
        outputs = {one.file for one in sources.numbers if isinstance(one, FromOutput)}
        found += [
            f"sources {name}: '{file}' is not in the folder"
            for file in (sources.text, *sorted(outputs))
            if file not in claim_set.files
        ]
    return found


def _of_references(claim_set: ClaimSet) -> list[str]:
    held = {one.id: {passage.n for passage in one.passages} for one in claim_set.references}
    found = [
        f"the reference '{name}' is there more than once"
        for name in _twice(one.id for one in claim_set.references)
    ]
    named = ((claim, one) for claim in claim_set.claims for one in claim.evidence if one.reference)
    for claim, evidence in named:
        if evidence.reference not in held:
            found.append(
                f"claim {claim.id}: it names the reference '{evidence.reference}', "
                "which references.json does not hold"
            )
            continue
        found += [
            f"claim {claim.id}: the reference '{evidence.reference}' holds no passage {n}"
            for n in evidence.passages
            if n not in held[evidence.reference]
        ]
    return found


def _of_reviews(claim_set: ClaimSet) -> list[str]:
    steps = {claim.id: len(claim.proof) for claim in claim_set.claims}
    found = []
    for review in claim_set.reviews:
        if review.claim not in steps:
            found.append(f"review {review.run}: it is of the claim '{review.claim}', which is not there")
            continue
        found += [
            f"review {review.run}: it points at step {one.step} of {review.claim}, whose proof has "
            f"{steps[review.claim]} steps"
            for one in review.objections
            if one.step is not None and not 1 <= one.step <= steps[review.claim]
        ]
    return found


def _of_key(claim_set: ClaimSet, key: Key) -> list[str]:
    """What is wrong with a key in its own folder. Whether it fits the items it is to is another question,
    and needs those items (suite.domain.keys.mismatches)."""
    checks = {check.id for check in claim_set.checks}
    found = []
    if claim_set.claims:
        # Whatever shows a critic a claim reads a folder of claims; a key in one could be shown with them.
        found.append("the key lies in a folder that holds claims; a key is kept in a folder that holds none")
    found += [
        f"the key, on {entry.item}: it names the check '{entry.planted.check}', which is not declared"
        for entry in key.entries
        if entry.planted and not entry.planted.declared_in and entry.planted.check not in checks
    ]
    return found


def _of_rounds(claim_set: ClaimSet) -> list[str]:
    """What is wrong with the colleague rounds as the folder holds them. Whether an answer is to a point a
    colleague really made needs the runs, and is said where a round is shown."""
    found = [f"the round '{name}' is there more than once" for name in _twice(r.id for r in claim_set.rounds)]
    for held in claim_set.rounds:
        asked = {one.model for one in held.questions}
        found += [
            f"round {held.id}: an answer is to the point '{one.point}', and '{one.point.split('/')[0]}' "
            "is not a colleague of the round"
            for one in held.responses
            if one.point.split("/")[0] not in asked
        ]
    return found


def _of_texts(claim_set: ClaimSet) -> list[str]:
    """What is wrong with the texts as the folder holds them. Whether a text's lines cut the text as it
    stands needs the text itself, and is said where a text is shown."""
    claims = {claim.id for claim in claim_set.claims}
    found = []
    for text in claim_set.texts:
        named = (text.file, *((text.answers.file,) if text.answers else ()))
        found += [
            f"text {text.name}: '{file}' is not in the folder"
            for file in named
            if file not in claim_set.files
        ]
        found += [
            f"text {text.name}: sentence {sentence.n} names the claim '{name}', which is not there"
            for sentence in text.sentences
            for name in sentence.claims
            if name not in claims
        ]
    return found


def _of_logs(claim_set: ClaimSet) -> list[str]:
    """Where a run names a log that does not tell its steps: the file is not there, or a step that is
    written has no numbered item under the heading."""
    found = []
    for run in claim_set.explorations:
        if not run.log:
            continue
        if run.log not in claim_set.files:
            found.append(f"run {run.run}: its log '{run.log}' is not in the folder")
            continue
        told = claim_set.told.get(run.run, {})
        found += [
            f"run {run.run}, step {step.n}: '{run.log}' tells nothing of it under '{run.log_section}'"
            for step in run.steps
            if not step.in_hand and step.n not in told
        ]
    return found


def problems(claim_set: ClaimSet) -> tuple[str, ...]:
    """What in a claim set does not hold together: a name used twice, or a pointer to something that is not
    there. Empty when it does. Each file's own shape is checked when it is read, not here: the record of
    ideas holds together by its shape, or it is not read at all."""
    held = claim_set.readings
    ideas = () if claim_set.ideas is None else claim_set.ideas.ideas
    of_readings = (
        [] if held is None else problems_of_readings(held, claim_set.claims, claim_set.checks, ideas)
    )
    of_key = [] if claim_set.key is None else _of_key(claim_set, claim_set.key)
    of_records = (*_of_claims(claim_set), *_of_checks(claim_set), *_of_sources(claim_set))
    of_looks = (*_of_references(claim_set), *_of_reviews(claim_set), *_of_rounds(claim_set))
    of_search = (*problems_of_search(claim_set.explorations, claim_set.ideas), *_of_logs(claim_set))
    return (*of_records, *of_looks, *_of_texts(claim_set), *of_key, *of_readings, *of_search)
