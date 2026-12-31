"""The record of looks: writing a critic's look at a claim into the reviews of its claim set, and saying
which looks were asked and never written down.

A look is asked through an experiment of the critic lab and kept as a run. Until 2026-12-31 the step from a
kept run to the reviews was made by hand and nothing held the two against each other: five looks of the
second hand-in trial were asked, answered and never recorded. Now one command records a look from its kept
run, and the records do not hold together while a look that was asked is in no review."""

from __future__ import annotations

from dataclasses import dataclass

from suite.critics.table import RECIPES
from suite.domain.asking import Role, RunRecord, not_an_answer, read_as_shape
from suite.domain.experiments import Asked
from suite.domain.reviews import Finding, Objection, Review
from suite.domain.shapes import Broken
from suite.ports import Experiments, Ledger, ReviewedClaimSets


class NotALook(Exception):
    """A run cannot be recorded as a look at the claim that was named. The message says why."""


def _finding(record: RunRecord) -> tuple[str, Finding]:
    """What a critic's run came to as a look at a statement: the part of the claim its recipe looks at, and
    what it found. Raises `NotALook` for a run that is no such look."""
    purpose = record.question.purpose
    recipe = next((one for one in RECIPES.values() if purpose.startswith(f"The recipe '{one.id}' ")), None)
    if record.question.role is not Role.CRITIC or recipe is None:
        raise NotALook(f"the run '{record.id}' was not asked by one of the critics' recipes")
    answer, unusable = record.answer, not_an_answer(record)
    if answer is None or unusable:
        raise NotALook(f"the run '{record.id}' gives no answer: {'; '.join(unusable)}")
    reply = read_as_shape(recipe.answer, answer)
    if reply is None:
        raise NotALook(f"the answer of the run '{record.id}' is not in the shape its recipe asked for")
    said = reply.said()
    if not isinstance(said, Finding):
        raise NotALook(
            f"the recipe '{recipe.id}' does not read a claim's statement; what its answer covers of a claim "
            "is a judgement, and is written into reviews.json by hand"
        )
    return recipe.part, said


def _was_shown(record: RunRecord, statement: str) -> bool:
    """Whether the question of a run held this statement word for word, whatever its line breaks."""
    return " ".join(statement.split()) in " ".join(record.question.prompt.split())


@dataclass(frozen=True)
class Looks:
    claim_sets: ReviewedClaimSets
    experiments: Experiments
    ledger: Ledger

    def record(self, claim_set_id: str, claim_id: str, run_id: str) -> Review:
        """Write the look of one kept run into the reviews of the claim it was at, and give it back. The
        review is of the claim as it is worded now, so the run must have been shown that wording. What the
        critic objected to is recorded as open: answering it is done by hand, in reviews.json."""
        claim_set = self.claim_sets.load(claim_set_id)
        claim = claim_set.claim(claim_id)
        if any((review.claim, review.run) == (claim_id, run_id) for review in claim_set.reviews):
            raise NotALook(f"the run '{run_id}' is already a review of {claim_id}")
        record = self.ledger.record(run_id)
        if record is None:
            raise NotALook(f"there is no run '{run_id}' in runs/")
        part, found = _finding(record)
        if not _was_shown(record, claim.statement):
            raise NotALook(
                f"the run '{run_id}' was not shown {claim_id} as it is worded now; a look at an earlier "
                "wording is written into reviews.json by hand, with that wording"
            )
        objections = (Objection(text=found.text, step=found.step),) if found.objects else ()
        look = Review(
            claim=claim_id,
            by=Role.CRITIC,
            run=run_id,
            wording=claim.wording,
            part=part,
            objections=objections,
        )
        self.claim_sets.write_reviews(claim_set_id, (*claim_set.reviews, look))
        return look

    def unrecorded(self) -> dict[str, tuple[str, ...]]:
        """By claim set: each look an experiment asked at one of its claims that is in none of its reviews.

        The lab's own items are left out: what a look at one of them came to is scored against their answer
        key, and is no review. A run is read only when its question is in no review, so when every look is
        recorded this reads no run at all."""
        scored, reviewed = self._scored_by_a_key(), {}
        missing: dict[str, list[str]] = {}
        for question in self._asked_about_claims():
            if question.claim_set in scored:
                continue
            if question.claim_set not in reviewed:
                reviewed[question.claim_set] = self._runs_reviewed(question.claim_set)
            if question.run in reviewed[question.claim_set] or not self._is_a_look(question.run):
                continue
            missing.setdefault(question.claim_set, []).append(
                f"the look {question.name} (run {question.run}) is in no review; record it with: "
                f"suite look {question.claim_set} {question.claim} {question.run}"
            )
        return {name: tuple(found) for name, found in missing.items()}

    def _asked_about_claims(self) -> list[Asked]:
        """Every question of every experiment that was asked about a claim. An experiment that cannot be
        read is reported where it is shown (suite experiment), not here."""
        asked = []
        for experiment_id in self.experiments.ids():
            try:
                questions = self.experiments.load(experiment_id).questions
            except Broken:
                continue
            asked += [one for one in questions if one.claim and one.run]
        return asked

    def _scored_by_a_key(self) -> set[str]:
        """The claim sets some answer key is the key to: the lab's items."""
        scored = set()
        for name in self.claim_sets.ids():
            try:
                key = self.claim_sets.load(name).key
            except Broken:
                continue  # an unreadable claim set is reported where the records are validated
            if key is not None:
                scored.add(key.to)
        return scored

    def _runs_reviewed(self, claim_set_id: str) -> set[str]:
        try:
            return {review.run for review in self.claim_sets.load(claim_set_id).reviews}
        except Broken:
            return set()

    def _is_a_look(self, run_id: str) -> bool:
        record = self.ledger.record(run_id)
        if record is None:
            return False  # a question whose run is not in runs/ is a problem of its experiment's board
        try:
            _finding(record)
        except NotALook:
            return False
        return True
