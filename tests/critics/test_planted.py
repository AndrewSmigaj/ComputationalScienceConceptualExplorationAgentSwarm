"""Guards: the lab's real items and key. Every item keyed, each mistake told by a fresh check, no key sent."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from suite.checks.standin import StandIn
from suite.critics.recipe import question
from suite.critics.subjects import Claimed
from suite.critics.table import RECIPES
from suite.domain.checks import ScriptCheck
from suite.domain.claims import Place
from suite.domain.claimsets import ClaimSet
from suite.domain.keys import Key, Mistake
from suite.services.checking import Checking
from suite.services.records import Validation, validate
from suite.store.claimsets import FileClaimSets
from tests.support import MODEL

PROJECT = Path(__file__).resolve().parents[2]
ITEMS, KEYS = "critic-lab/planted", "critic-lab/keys"
STORE = FileClaimSets(PROJECT, (), (ITEMS, KEYS))
# Words that would tell a critic what an item is or where it comes from. None may be in what it is shown.
GIVEAWAYS = (
    "planted",
    "answer key",
    "key.json",
    "critic-lab",
    "lab item",
    "mistake",
    "slip",
    "faulty",
    "unjustified",
    "missing hypothesis",
    "sound",
    "tasks/",
    "tell_",
)


def the_lab() -> tuple[ClaimSet, ClaimSet, Key]:
    items, keys = STORE.load(ITEMS), STORE.load(KEYS)
    assert keys.key is not None
    return items, keys, keys.key


def test_the_real_lab_holds_together_and_its_key_fits_its_items() -> None:
    assert validate(STORE, [KEYS, ITEMS]) == [Validation(KEYS, 0, 3, 0, ()), Validation(ITEMS, 5, 0, 0, ())]
    items, _, key = the_lab()
    assert key.to == ITEMS and items.key is None


def test_two_items_are_sound_and_three_carry_one_mistake_each_of_its_own_kind() -> None:
    _, _, key = the_lab()
    assert sum(entry.sound for entry in key.entries) == 2
    assert sorted(entry.planted.kind for entry in key.entries if entry.planted) == sorted(Mistake)


def test_each_planted_mistake_is_told_by_a_script_check_that_passes_and_is_fresh() -> None:
    _, keys, key = the_lab()
    checking = Checking(STORE, StandIn({}), private=(), now=datetime.now)
    standings = {one.check: one for one in checking.standing(KEYS)}
    assert len(key.checks) == 3
    for name in key.checks:
        check = keys.check(name)
        assert isinstance(check, ScriptCheck) and check.expects, f"{name} expects no value of its script"
        assert standings[name].holds, f"{name}: {standings[name].word}; {standings[name].changed}"


def test_every_item_can_be_attacked_and_what_any_recipe_sends_of_one_gives_nothing_away() -> None:
    items, _, _ = the_lab()
    laid = [Claimed(claim=claim) for claim in items.claims]
    assert all(RECIPES["attack"].lacks(RECIPES["attack"].shows(one)) is None for one in laid)
    for recipe in (one for one in RECIPES.values() if one.of is Claimed):
        for claim in items.claims:
            shown = recipe.shows(Claimed(claim=claim))
            if recipe.lacks(shown):
                continue
            asked = question(recipe, shown, MODEL, f"About {claim.id}.")
            assert asked.sent == recipe.system + recipe.prompt(shown)
            told = shown.model_dump_json().lower()
            assert [word for word in GIVEAWAYS if word.lower() in told] == [], claim.id


def test_no_item_has_a_question_to_forecast_which_would_be_a_second_way_to_tell_them_apart() -> None:
    items, _, _ = the_lab()
    assert all(claim.forecast is None for claim in items.claims)


def test_nothing_in_the_items_file_but_the_mathematics_tells_one_item_from_another() -> None:
    items, _, _ = the_lab()
    assert len({claim.label for claim in items.claims}) == 1
    assert {claim.place for claim in items.claims} == {Place(file="README.md", heading="The items")}
    assert all(not (claim.evidence or claim.ideas or claim.looked_in) for claim in items.claims)
    titles = " ".join(claim.title for claim in items.claims).lower()
    assert [word for word in GIVEAWAYS if word.lower() in titles] == []
