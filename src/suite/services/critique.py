"""Asking a critic about one claim, or about one text, by a recipe. What the question is about is laid
out as the recipe is made for, the recipe makes its question of its view of that, and the door decides
whether it goes."""

from __future__ import annotations

from dataclasses import dataclass

from suite.critics.recipe import question
from suite.critics.subjects import Claimed, Rests, Written
from suite.critics.table import RECIPES
from suite.domain.asking import RunRecord
from suite.domain.checks import LeanCheck
from suite.domain.claims import Evidence
from suite.domain.claimsets import ClaimSet
from suite.ports import ReadableClaimSets
from suite.services.door import Door, Refused


@dataclass(frozen=True)
class Critique:
    claim_sets: ReadableClaimSets
    door: Door

    def ask(
        self,
        recipe_id: str,
        claim_set_id: str,
        about: str,
        model_key: str,
        yes_id: str = "",
        *,
        answers: str = "",
        why: str = "",
        dry_run: bool = False,
    ) -> RunRecord:
        """Put one recipe's question to one model, or with `dry_run` only write it where it can be read.
        `about` is a claim of the claim set, or for a recipe that reads a text one of its files; `answers`
        is then the file that holds the question the text was written to answer, for a recipe that holds
        the one against the other. `why` says why this model is asked; it is kept with the record and never
        sent."""
        recipe = RECIPES.get(recipe_id)
        if recipe is None:
            raise Refused(f"there is no recipe '{recipe_id}' (there are: {', '.join(RECIPES)})")
        held = self.claim_sets.load(claim_set_id)
        if answers and recipe.of is not Written:
            raise Refused(f"'{recipe_id}' is asked about a claim, and only a text answers a question")
        laid = self._text(held, about, answers) if recipe.of is Written else self.claimed(held, about)
        shown = recipe.shows(laid)
        lacking = recipe.lacks(shown)
        if lacking:
            raise Refused(f"'{recipe_id}' cannot be asked about {about} of {claim_set_id}: {lacking}")
        model = self.door.models.get(model_key)
        if model is None:
            raise Refused(f"'{model_key}' is not a model in config/models.toml")
        told = f"About {about} of {claim_set_id}. {why}".strip()
        return self.door.ask(question(recipe, shown, model, told), yes_id, dry_run=dry_run)

    def _text(self, held: ClaimSet, name: str, answers: str = "") -> Written:
        """One file of the claim set as a text, with the question it answers where a file is named for
        that. Only files the claim set holds, so a name cannot lead out of its folder."""
        return Written(text=self._file(held, name), question=self._file(held, answers) if answers else "")

    def _file(self, held: ClaimSet, name: str) -> str:
        text = self.claim_sets.text(held.id, name) if name in held.files else None
        if text is None:
            raise Refused(f"{held.id} holds no text '{name}'")
        return text

    def claimed(self, held: ClaimSet, claim_id: str) -> Claimed:
        """A claim of this claim set as it is laid before a recipe: with what each piece of its evidence
        rests on."""
        claim = held.claim(claim_id)
        return Claimed(claim=claim, rests=tuple(self._rests(held, one) for one in claim.evidence))

    def _rests(self, held: ClaimSet, evidence: Evidence) -> Rests:
        """A piece of evidence with what the check it names says of itself, read where that check is
        declared: in the claim's own claim set, or in the one the evidence names. A piece that names an
        opened source comes with the passages kept from it."""
        if evidence.reference:
            return Rests(evidence=evidence, passages=held.passages(evidence.reference, evidence.passages))
        if not evidence.check:
            return Rests(evidence=evidence)
        owner = self.claim_sets.load(evidence.declared_in) if evidence.declared_in else held
        check = owner.check(evidence.check)
        if isinstance(check, LeanCheck):
            written = self.claim_sets.text(owner.id, check.file) or ""
            return Rests(evidence=evidence, declared=check.what, theorems=check.theorems, lean=written)
        return Rests(evidence=evidence, declared=check.what)
