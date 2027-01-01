"""The runs of the search on an opening, as Claude keeps them while a run goes: a step is begun, then
written with the ideas it made, and at the end the run rests.

The owner can pause or stop a run on its page. Their word is in force from the press, and it is honoured
here: while it holds, no step is begun. Nothing here asks a model or posts anything; it writes the record
of the run, which the pages read."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import date

from suite.domain import desk
from suite.domain import explorations as rules
from suite.domain.desk import Entry
from suite.domain.explorations import OPENING, Exploration, NotDone
from suite.ports import DeskReader, ExploredClaimSets, Manual


@dataclass(frozen=True)
class RunNow:
    """One run with what holds it back, if anything."""

    run: Exploration
    held: Entry | None  # the owner's pause or stop on it, while it is in force

    @property
    def may_go_on(self) -> bool:
        return self.run.going and self.held is None


@dataclass(frozen=True)
class Searching:
    openings: ExploredClaimSets
    desk: DeskReader
    manual: Manual
    today: Callable[[], date]

    def runs(self, claim_set_id: str) -> tuple[RunNow, ...]:
        """Every run of an opening's search, each with the owner's hold on it. Nothing on the desk is
        marked as read by this."""
        on_desk, wrote = self.desk.read(), self.desk.wrote()
        return tuple(
            RunNow(run, desk.holding(on_desk, rules.on_the_desk(claim_set_id, run.run), wrote))
            for run in self.openings.load(claim_set_id).explorations
        )

    def begin(
        self,
        claim_set_id: str,
        start: str,
        chain: Sequence[str],
        domains: Sequence[str] = (),
        earlier: bool = False,
        new_run: bool = False,
    ) -> Exploration:
        """Begin a step: of the run that is going, or as the first step of a new run. Refused while the
        owner's pause or stop holds the run, and for a start, a technique or a domain the records do not
        hold: a new domain is the owner's to give."""
        held = self.openings.load(claim_set_id)
        ideas = held.ideas
        known = {one.code for one in self.manual.techniques()}
        if start != OPENING and (ideas is None or all(one.id != start for one in ideas.ideas)):
            raise NotDone(f"{start} is no idea of this opening")
        strange = [code for code in chain if code not in known]
        if strange:
            raise NotDone(f"the manual names no technique {', '.join(strange)}")
        owned = {one.name for one in ideas.domains} if ideas else set()
        foreign = [name for name in domains if name not in owned]
        if foreign:
            raise NotDone(f"{', '.join(foreign)}: not a domain of this opening's record")
        run = self._to_go_on(claim_set_id, held.explorations, new_run)
        after = rules.begun(run, start, chain, domains, earlier)
        self.openings.write_exploration(claim_set_id, after)
        return after

    def _to_go_on(self, claim_set_id: str, runs: Sequence[Exploration], new_run: bool) -> Exploration:
        last = runs[-1] if runs else None
        if new_run:
            if last is not None and last.going:
                raise NotDone(f"run {last.run} is still going; it rests before another begins")
            return Exploration(version=1, run=last.run + 1 if last else 1, on=self.today(), going=True)
        if last is None or not last.going:
            raise NotDone("no run is going; a new one is begun with --new-run")
        hold = desk.holding(self.desk.read(), rules.on_the_desk(claim_set_id, last.run), self.desk.wrote())
        if hold is not None:
            what = hold.what.words if hold.what else "a stop"
            raise NotDone(f"the owner holds run {last.run} ({what}); no step begins until they lift it")
        return last

    def made(self, claim_set_id: str, ideas: Sequence[str]) -> Exploration:
        """Write the step in hand: the ideas it made, or none. Each idea stands in the record of ideas
        first, so that the two records never name an idea only one of them holds."""
        held = self.openings.load(claim_set_id)
        run = self._going(held.explorations)
        have = {one.id for one in held.ideas.ideas} if held.ideas else set()
        missing = [one for one in ideas if one not in have]
        if missing:
            raise NotDone(f"{', '.join(missing)}: not in the record of ideas yet; write the idea there first")
        after = rules.written_up(run, ideas)
        self.openings.write_exploration(claim_set_id, after)
        return after

    def rest(self, claim_set_id: str) -> Exploration:
        """The run that is going rests: it is complete as far as it went."""
        after = rules.rested(self._going(self.openings.load(claim_set_id).explorations))
        self.openings.write_exploration(claim_set_id, after)
        return after

    @staticmethod
    def _going(runs: Sequence[Exploration]) -> Exploration:
        if not runs or not runs[-1].going:
            raise NotDone("no run is going")
        return runs[-1]
