"""The texts on their way out to the hub: how each stands now, and the two things Claude writes down about
one (the question read again, and that it was posted).

`Texts` only reads. It is what a page is handed, and what Claude's step before a post asks: both get the
same answer from the same records. `Keeper` writes the record of a text and is handed to the command line
alone."""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime

from suite.domain import desk, hub
from suite.domain.checks import Standing
from suite.domain.claimsets import ClaimSet
from suite.domain.numbers import Trace
from suite.domain.ready import Facts, TextNow, text_now
from suite.domain.texts import Asked, Posted, Reread, Text, on_the_desk
from suite.ports import DeskReader, HubLooks, ReadableClaimSets, TextClaimSets
from suite.services.tracing import trace_of


@dataclass(frozen=True)
class Texts:
    openings: ReadableClaimSets
    # Where each declared check of a claim set stands now. Nothing is run (suite.services.checking.Standings).
    standings: Callable[[str], Sequence[Standing]]
    hub_looks: HubLooks
    desk: DeskReader
    private: Sequence[str]  # the owner's private strings; with none the privacy check cannot be made
    now: Callable[[], datetime]

    def of(self, claim_set_id: str) -> tuple[TextNow, ...]:
        """Every text of one opening with how it stands now, in the order of their names."""
        claim_set = self.openings.load(claim_set_id)
        if not claim_set.texts:
            return ()
        standings = {one.check: one for one in self.standings(claim_set_id)}
        on_desk, wrote = self.desk.read(), self.desk.wrote()
        stands, now = hub.standing(self.hub_looks.looks()), self.now()
        return tuple(
            text_now(
                Facts(
                    text=text,
                    words=self.openings.text(claim_set_id, text.file),
                    claim_set=claim_set,
                    standings=standings,
                    trace=self._trace(claim_set, text, standings),
                    private=self.private,
                    hub=stands,
                    held=desk.holding(on_desk, on_the_desk(claim_set_id, text).id, wrote),
                    now=now,
                ),
                None if text.answers is None else self.openings.text(claim_set_id, text.answers.file),
            )
            for text in claim_set.texts
        )

    def one(self, claim_set_id: str, name: str) -> TextNow:
        """One text by its name. Raises `NotThere` when the opening holds none of that name."""
        self.openings.load(claim_set_id).text(name)
        return next(one for one in self.of(claim_set_id) if one.text.name == name)

    def _trace(self, claim_set: ClaimSet, text: Text, standings: Mapping[str, Standing]) -> Trace | None:
        """What the declared sources of the text's numbers come to; None when none are declared for it."""
        declared = [(name, one) for name, one in sorted(claim_set.sources.items()) if one.text == text.file]
        if not declared:
            return None
        name, sources = declared[0]
        return trace_of(self.openings, claim_set, name, sources, standings)


@dataclass(frozen=True)
class Keeper:
    """Writes down what Claude found or did about a text. It gives no yes and lifts no stop: those are the
    owner's, on the page or in the conversation."""

    openings: TextClaimSets
    now: Callable[[], datetime]

    def question_read(self, claim_set_id: str, name: str, found: Asked) -> Text:
        """The hub's question was read again just now, and found so."""
        return self._write(
            claim_set_id, name, reread=Reread(at=self.now().replace(microsecond=0), found=found)
        )

    def posted(self, claim_set_id: str, name: str, post: str) -> Text:
        """The text was posted just now; `post` is the hub's name for it."""
        return self._write(claim_set_id, name, posted=Posted(at=self.now().replace(microsecond=0), id=post))

    def _write(self, claim_set_id: str, name: str, **changed: object) -> Text:
        text = self.openings.load(claim_set_id).text(name)
        # Made anew from its fields, so a change that does not hold together is refused like any other record.
        after = Text.model_validate(text.model_dump() | changed)
        self.openings.write_text(claim_set_id, after)
        return after
