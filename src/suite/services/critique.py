"""Asking a critic about one claim by a recipe. The claim becomes the critic's view of it, the recipe makes
the question of that view, and the door decides whether it goes."""

from __future__ import annotations

from dataclasses import dataclass

from suite.critics.recipe import question
from suite.critics.table import RECIPES
from suite.critics.views import view
from suite.domain.asking import RunRecord
from suite.ports import ClaimSets
from suite.services.door import Door, Refused


@dataclass(frozen=True)
class Critique:
    claim_sets: ClaimSets
    door: Door

    def ask(
        self,
        recipe_id: str,
        claim_set_id: str,
        claim_id: str,
        model_key: str,
        yes_id: str = "",
        *,
        why: str = "",
        dry_run: bool = False,
    ) -> RunRecord:
        """Put one recipe's question about one claim to one model, or with `dry_run` only write it where it
        can be read. `why` says why this model is asked; it is kept with the record and never sent."""
        recipe = RECIPES.get(recipe_id)
        if recipe is None:
            raise Refused(f"there is no recipe '{recipe_id}' (there are: {', '.join(RECIPES)})")
        shown = view(self.claim_sets.load(claim_set_id).claim(claim_id))
        lacking = recipe.lacks(shown)
        if lacking:
            raise Refused(f"'{recipe_id}' cannot be asked about {claim_id} of {claim_set_id}: {lacking}")
        about = f"About {claim_id} of {claim_set_id}. {why}".strip()
        return self.door.ask(question(recipe, shown, model_key, about), yes_id, dry_run=dry_run)
