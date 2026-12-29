"""A claim set: one folder's claims, the checks declared for them, and its ideas if it has any.

An opening is a claim set; so is the critic lab's set of planted items. Every file of the folder is optional,
so a folder with a finding and a script and nothing else is a claim set with no claims."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable

from suite.domain.checks import Check, Result, ScriptCheck, named
from suite.domain.claims import Claim
from suite.domain.ideas import Ideas
from suite.domain.numbers import FromOutput, Sources
from suite.domain.reviews import Review
from suite.domain.shapes import Record


class NotThere(Exception):
    """A claim or a check was named that its claim set does not hold. The message says which it does hold."""


class ClaimSet(Record):
    id: str  # its folder, from the project's folder: tasks/475edf736ec8
    claims: tuple[Claim, ...] = ()
    checks: tuple[Check, ...] = ()
    results: tuple[Result, ...] = ()  # every run of a check, in the order they were made
    ideas: Ideas | None = None
    sources: dict[str, Sources] = {}  # the declared sources of a text's numbers, by the file they are in
    reviews: tuple[Review, ...] = ()  # what other models, asked about a claim, objected to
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
    found = [f"the check '{name}' is there more than once" for name in _twice(c.id for c in claim_set.checks)]
    for check in claim_set.checks:
        found += [
            f"check {check.id}: '{name}' is not in the folder"
            for name in named(check)
            if name not in claim_set.files
        ]
        if check.id not in used:
            found.append(f"check {check.id}: no claim's evidence names it")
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


def _of_ideas(ideas: Ideas) -> list[str]:
    found = [f"the idea '{name}' is there more than once" for name in _twice(idea.id for idea in ideas.ideas)]
    found += [
        f"idea {idea.id}: its status '{idea.status}' is not one of the file's status words"
        for idea in ideas.ideas
        if idea.status not in ideas.status_words
    ]
    return found


def problems(claim_set: ClaimSet) -> tuple[str, ...]:
    """What in a claim set does not hold together: a name used twice, or a pointer to something that is not
    there. Empty when it does. Each file's own shape is checked when it is read, not here."""
    of_ideas = [] if claim_set.ideas is None else _of_ideas(claim_set.ideas)
    of_records = (*_of_claims(claim_set), *_of_checks(claim_set), *_of_sources(claim_set))
    return (*of_records, *_of_reviews(claim_set), *of_ideas)
