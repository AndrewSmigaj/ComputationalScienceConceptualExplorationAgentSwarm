"""The table of recipes. A new recipe is a module of its own and one line here."""

from __future__ import annotations

from typing import Any

from suite.critics import attack, forecast
from suite.critics.recipe import Recipe

# Each recipe is made for one view of a claim; the table holds them whatever view that is.
RECIPES: dict[str, Recipe[Any]] = {one.id: one for one in (attack.RECIPE, forecast.RECIPE)}
