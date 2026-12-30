"""The critic lab at work: asking an experiment's next question, and saying what each answer came to.

Nothing an answer came to is stored. Each time it is worked out from the experiment's list of questions, the
runs that answered them, the answer key of the items and our own numbers for a forecast."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from suite.critics.subjects import Written
from suite.critics.table import RECIPES
from suite.domain.asking import RunRecord, not_an_answer, read_as_shape
from suite.domain.claims import Claim
from suite.domain.claimsets import ClaimSet
from suite.domain.experiments import (
    Asked,
    Experiment,
    Outcome,
    Score,
    against_key,
    against_ours,
    unfit,
)
from suite.domain.keys import Entry
from suite.domain.reviews import Finding, Numbers
from suite.domain.shapes import Broken
from suite.ports import ClaimSets, Experiments
from suite.services.critique import Critique
from suite.services.door import Refused


@dataclass(frozen=True)
class Board:
    """An experiment as it stands: what each question came to, and what in its records does not hold."""

    experiment: Experiment
    scores: tuple[Score, ...]
    problems: tuple[str, ...]


@dataclass(frozen=True)
class Lab:
    experiments: Experiments
    claim_sets: ClaimSets
    critique: Critique

    def ask_next(self, experiment_id: str, yes_id: str = "", *, dry_run: bool = False) -> RunRecord:
        """Put the experiment's next question that has not been asked, through the door, and write down
        which run answered it. One question a call. A dry run sends nothing and writes down nothing here."""
        experiment = self.experiments.load(experiment_id)
        question = experiment.next
        if question is None:
            raise Refused(f"every question of the experiment '{experiment_id}' has been asked")
        why = f"Question {experiment.questions.index(question) + 1} of the experiment '{experiment_id}'."
        record = self.critique.ask(
            question.recipe,
            question.claim_set,
            question.about,
            question.model,
            yes_id,
            answers=question.answers,
            why=why,
            dry_run=dry_run,
        )
        if not dry_run:
            # A run that failed is written down too: it was asked and it was paid for, and whether it is
            # asked again is not for the lab to decide.
            self.experiments.write(experiment.answered(question, record.id))
        return record

    def board(self, experiment_id: str) -> Board:
        experiment = self.experiments.load(experiment_id)
        runs = {record.id: record for record in self.critique.door.ledger.records()}
        sets, problems = self._claim_sets(experiment)
        entries = self._entries({one.claim_set for one in experiment.questions})
        scores = []
        for question in experiment.questions:
            held = sets.get(question.claim_set)
            claim = None if held is None or not question.claim else _claim(held, question.claim)
            entry = entries.get((question.claim_set, question.claim)) if question.claim else None
            if held is not None:
                problems += _not_there(question, held, claim)
            problems += self._problems(question, runs, entry)
            scores.append(_score(question, claim, runs.get(question.run), entry))
        return Board(experiment, tuple(scores), tuple(problems))

    def _claim_sets(self, experiment: Experiment) -> tuple[dict[str, ClaimSet], list[str]]:
        sets, unreadable = {}, []
        for name in dict.fromkeys(one.claim_set for one in experiment.questions):
            try:
                sets[name] = self.claim_sets.load(name)
            except Broken as broken:
                unreadable.append(f"the claim set '{name}' cannot be read: {broken}")
        return sets, unreadable

    def _entries(self, wanted: set[str]) -> dict[tuple[str, str], Entry]:
        """What the answer keys say of the items of these claim sets, by claim set and item."""
        entries: dict[tuple[str, str], Entry] = {}
        for name in self.claim_sets.ids():
            try:
                key = self.claim_sets.load(name).key
            except Broken:
                continue  # an unreadable claim set is reported where the records are validated
            if key is not None and key.to in wanted:
                entries |= {(key.to, entry.item): entry for entry in key.entries}
        return entries

    def _problems(self, question: Asked, runs: Mapping[str, RunRecord], entry: Entry | None) -> list[str]:
        found = []
        recipe = RECIPES.get(question.recipe)
        if recipe is None:
            found.append(f"{question.name}: there is no recipe '{question.recipe}'")
        elif (recipe.of is Written) != bool(question.text):
            wanted, named = ("a text", "a claim") if recipe.of is Written else ("a claim", "a text")
            found.append(f"{question.name}: '{recipe.id}' is asked about {wanted}, and it names {named}")
        if question.model not in self.critique.door.models:
            found.append(f"{question.name}: '{question.model}' is not a model in config/models.toml")
        if question.run and question.run not in runs:
            found.append(f"{question.name}: its run '{question.run}' is not in runs/")
        elif question.run and not _is_the_question(runs[question.run], question):
            found.append(f"{question.name}: its run '{question.run}' answered another question")
        misread = unfit(question, entry)
        return found + ([misread] if misread else [])


def _claim(held: ClaimSet, claim_id: str) -> Claim | None:
    return next((claim for claim in held.claims if claim.id == claim_id), None)


def _not_there(question: Asked, held: ClaimSet, claim: Claim | None) -> list[str]:
    """What a question is about that its claim set does not hold."""
    if question.claim and claim is None:
        return [f"{question.name}: {held.id} holds no claim '{question.claim}'"]
    return [
        f"{question.name}: {held.id} holds no text '{name}'"
        for name in (question.text, question.answers)
        if name and name not in held.files
    ]


def _is_the_question(record: RunRecord, question: Asked) -> bool:
    """Whether a run is of this recipe, about this claim or text, to this model, as far as its record
    says."""
    purpose = record.question.purpose
    return (
        record.question.model == question.model
        and purpose.startswith(f"The recipe '{question.recipe}' ")
        and f"About {question.about} of {question.claim_set}." in purpose
    )


def _score(question: Asked, claim: Claim | None, record: RunRecord | None, entry: Entry | None) -> Score:
    """What one question came to: its answer read in its recipe's shape, then held against the key's word
    on the item or against our own numbers, whichever the reply is the kind for."""
    planted = None if entry is None else not entry.sound
    if not question.run:
        return Score(question=question, outcome=Outcome.NOT_ASKED, planted=planted)
    recipe = RECIPES.get(question.recipe)
    if record is None or record.answer is None or recipe is None:
        return Score(question=question, outcome=Outcome.NO_ANSWER, planted=planted)
    answer = record.answer
    score = Score(
        question=question,
        outcome=Outcome.NO_ANSWER,
        planted=planted,
        read=answer.usage.read,
        written=answer.usage.output,
        seconds=answer.seconds,
    )
    unusable = not_an_answer(record)
    if unusable:
        came = Outcome.DECLINED if answer.declined else Outcome.NO_ANSWER
        return score.model_copy(update={"outcome": came, "notes": unusable})
    reply = read_as_shape(recipe.answer, answer)
    if reply is None:
        return score.model_copy(update={"notes": ("its answer is not in the shape that was asked for",)})
    said = reply.said()
    outcome: Outcome = Outcome.NOT_SCORED
    notes: tuple[str, ...] = ()
    if isinstance(said, Finding) and entry is not None:
        outcome = against_key(entry, said, question.reading)
    elif isinstance(said, Numbers) and claim is not None and claim.forecast is not None:
        outcome, notes = against_ours(claim.forecast, said)
    return score.model_copy(update={"outcome": outcome, "said": said, "notes": notes})
