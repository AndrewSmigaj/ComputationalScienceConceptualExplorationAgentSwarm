"""The table of recipes. A new recipe is a module of its own and one line here."""

from __future__ import annotations

from suite.critics import attack
from suite.critics.recipe import Recipe

RECIPES: dict[str, Recipe] = {one.id: one for one in (attack.RECIPE,)}
