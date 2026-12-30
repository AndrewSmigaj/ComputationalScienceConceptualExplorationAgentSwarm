"""A colleague round at work: asking its next colleague, asking one again when the owner says so, and
showing what each said beside Claude's answer.

Nothing a round came to is stored. Each time the points are read out of the runs that answered, set beside
the answers the round's file holds, and counted."""

from __future__ import annotations

from dataclasses import dataclass

from suite.colleagues import first, views
from suite.colleagues.views import Shown
from suite.domain.asking import Role, RunRecord, not_an_answer, read_as_shape
from suite.domain.claimsets import ClaimSet, NotThere
from suite.domain.rounds import Asked, Came, Entry, Heard, Point, Round, Try, entries, strays
from suite.ports import Library, RoundClaimSets
from suite.services.door import Door, Refused


@dataclass(frozen=True)
class Sheet:
    """A round as it stands: what asking each colleague came to, every point beside the answer to it, and
    what in its records does not hold."""

    claim_set: str
    round: Round
    heard: tuple[Heard, ...]
    entries: tuple[Entry, ...]
    problems: tuple[str, ...]


@dataclass(frozen=True)
class Rounds:
    claim_sets: RoundClaimSets
    library: Library
    door: Door

    def ask_next(
        self, claim_set_id: str, round_id: str, yes_id: str = "", *, dry_run: bool = False
    ) -> RunRecord:
        """Put the round's question to its next colleague that has not been asked, through the door, and
        write down which run answered. One question a call. A dry run sends nothing and writes down
        nothing here."""
        claim_set = self.claim_sets.load(claim_set_id)
        held = _round(claim_set, round_id)
        asked = held.next
        if asked is None:
            raise Refused(f"every colleague of the round '{round_id}' of {claim_set_id} has been asked")
        return self._ask(claim_set, held, asked, yes_id, dry_run)

    def ask_again(
        self, claim_set_id: str, round_id: str, model_key: str, yes_id: str = "", *, dry_run: bool = False
    ) -> RunRecord:
        """Put the round's question once more to a colleague whose last run brought no answer of its own.
        A question that failed or was declined is never asked again by the suite's own choice: this is
        for when the owner has said so, and the yes named must cover it like any question."""
        claim_set = self.claim_sets.load(claim_set_id)
        held = _round(claim_set, round_id)
        asked = next((one for one in held.questions if one.model == model_key), None)
        if asked is None:
            raise Refused(f"'{model_key}' is not a colleague of the round '{round_id}' of {claim_set_id}")
        if not asked.run:
            raise Refused(f"'{model_key}' has not been asked in the round '{round_id}' yet")
        last = next((one for one in self.door.ledger.records() if one.id == asked.run), None)
        if last is None:
            raise Refused(f"the run '{asked.run}' is not in runs/, so what it came to cannot be told")
        if not not_an_answer(last):
            raise Refused(f"'{model_key}' answered the round's question (the run '{asked.run}')")
        return self._ask(claim_set, held, asked, yes_id, dry_run)

    def _ask(self, claim_set: ClaimSet, held: Round, asked: Asked, yes_id: str, dry_run: bool) -> RunRecord:
        model = self.door.models.get(asked.model)
        if model is None:
            raise Refused(f"'{asked.model}' is not a model in config/models.toml")
        view = self._shown_of(claim_set)
        lacking = first.lacks(view)
        if lacking:
            raise Refused(f"a colleague cannot be asked about {claim_set.id}: {lacking}")
        why = f"{_opening(claim_set.id, held.id)}({first.WHAT}). {held.what}"
        record = self.door.ask(first.question(view, model, why), yes_id, dry_run=dry_run)
        if not dry_run:
            # A run that failed is written down too: it was asked and it was paid for, and whether it is
            # asked again is not for the round to decide.
            self.claim_sets.write_round(claim_set.id, held.answered(asked, record.id))
        return record

    def sheet(self, claim_set_id: str, round_id: str) -> Sheet:
        held = _round(self.claim_sets.load(claim_set_id), round_id)
        runs = {record.id: record for record in self.door.ledger.records()}
        heard: list[Heard] = []
        points: list[Point] = []
        problems: list[str] = []
        for asked in held.questions:
            if asked.model not in self.door.models:
                problems.append(f"'{asked.model}' is not a model in config/models.toml")
            mine: dict[str, RunRecord | None] = {}
            for run in asked.runs:
                record = runs.get(run)
                if record is None:
                    problems.append(f"the run '{run}' of '{asked.model}' is not in runs/")
                elif not _is_the_question(record, claim_set_id, round_id, asked):
                    problems.append(f"the run '{run}' is not this round's question to '{asked.model}'")
                    record = None  # what another question's answer says is no point of this round
                mine[run] = record
            one, made = _heard(asked, mine)
            heard.append(one)
            points += made
        problems += [
            f"an answer is to the point '{name}', which no colleague of the round made"
            for name in strays(points, held.responses)
        ]
        return Sheet(claim_set_id, held, tuple(heard), entries(points, held.responses), tuple(problems))

    def shown(self, claim_set_id: str) -> Shown:
        """What a colleague is shown of this opening as its records stand."""
        return self._shown_of(self.claim_sets.load(claim_set_id))

    def _shown_of(self, claim_set: ClaimSet) -> Shown:
        """Its log is every file its claims are written down in, in the order the claims name them."""
        names = dict.fromkeys(claim.place.file for claim in claim_set.claims)
        logs = (self.claim_sets.text(claim_set.id, name) for name in names)
        return views.shown(tuple(text for text in logs if text), claim_set.ideas, self.library.page())


def _round(claim_set: ClaimSet, round_id: str) -> Round:
    for held in claim_set.rounds:
        if held.id == round_id:
            return held
    there = ", ".join(held.id for held in claim_set.rounds) or "none"
    raise NotThere(f"{claim_set.id} holds no colleague round '{round_id}' (it holds: {there})")


def _opening(claim_set_id: str, round_id: str) -> str:
    """How the purpose of a round's first question begins; a run is known as that question by it."""
    return f"The first question of the colleague round '{round_id}' of {claim_set_id} "


def _is_the_question(record: RunRecord, claim_set_id: str, round_id: str, asked: Asked) -> bool:
    """Whether a run is this round's question to this colleague, as far as its record says."""
    question = record.question
    return (
        question.role is Role.COLLEAGUE
        and question.model == asked.model
        and question.purpose.startswith(_opening(claim_set_id, round_id))
    )


def _tried(run: str, record: RunRecord | None) -> Try:
    """What one run that asked a colleague came to, as far as its record says."""
    if record is None or record.answer is None:
        return Try(run=run, came=Came.NO_ANSWER)
    answer = record.answer
    unusable = not_an_answer(record)
    return Try(
        run=run,
        came=Came.ANSWERED if not unusable else Came.DECLINED if answer.declined else Came.NO_ANSWER,
        notes=unusable,
        read=answer.usage.read,
        written=answer.usage.output,
        estimated=answer.usage.estimated,
        seconds=answer.seconds,
    )


def _heard(asked: Asked, records: dict[str, RunRecord | None]) -> tuple[Heard, tuple[Point, ...]]:
    """What asking one colleague came to, and the points its answer makes. `records` holds the record of
    each of its runs that is this round's question, and None for a run that is not."""
    if not asked.run:
        return Heard(question=asked, came=Came.NOT_ASKED), ()
    *before, last = (_tried(run, records[run]) for run in asked.runs)
    heard = Heard(question=asked, earlier=tuple(before), **last.model_dump(exclude={"run"}))
    record = records[asked.run]
    if heard.came is not Came.ANSWERED or record is None or record.answer is None:
        return heard, ()
    reply = read_as_shape(first.Reply, record.answer)
    if reply is None:
        notes = ("its answer is not in the shape that was asked for",)
        return heard.model_copy(update={"came": Came.NO_ANSWER, "notes": notes}), ()
    return heard.model_copy(update={"reading": reply.reading}), reply.points(asked.model)
