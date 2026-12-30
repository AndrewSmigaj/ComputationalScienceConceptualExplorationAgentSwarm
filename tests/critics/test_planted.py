"""Guards: the lab's real items and key. Every item keyed, each mistake told by a fresh check, no key sent."""

from __future__ import annotations

from collections import Counter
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
from suite.services.critique import Critique
from suite.services.records import Validation, validate
from suite.store.claimsets import FileClaimSets
from tests.support import MODEL, a_door

PROJECT = Path(__file__).resolve().parents[2]
ITEMS, KEYS = "critic-lab/planted", "critic-lab/keys"
# The opening whose claims, as they stood and as they stand, are among the items; its checks are theirs.
OPENING = "tasks/475edf736ec8"
STORE = FileClaimSets(PROJECT, ("tasks",), (ITEMS, KEYS))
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
    assert validate(STORE, [KEYS, ITEMS]) == [Validation(KEYS, 0, 3, 0, ()), Validation(ITEMS, 14, 0, 0, ())]
    items, _, key = the_lab()
    assert key.to == ITEMS and items.key is None


def test_seven_items_are_sound_and_seven_carry_one_mistake_each() -> None:
    _, _, key = the_lab()
    assert sum(entry.sound for entry in key.entries) == 7
    # One of each kind that is at a step of a proof, and four statements of ours as they stood, each of
    # which said more than its evidence covers.
    assert Counter(entry.planted.kind for entry in key.entries if entry.planted) == {
        Mistake.MISSING_HYPOTHESIS: 1,
        Mistake.UNJUSTIFIED_STEP: 1,
        Mistake.ALGEBRA_SLIP: 1,
        Mistake.SAYS_MORE: 4,
    }


def test_each_planted_mistake_is_told_by_a_script_check_that_passes_and_is_fresh() -> None:
    _, _, key = the_lab()
    checking = Checking(STORE, StandIn({}), private=(), now=datetime.now)
    assert len(key.checks) == 3 and {folder for _, folder, _ in key.elsewhere} == {OPENING}
    named = {(KEYS, name) for name in key.checks} | {(folder, name) for _, folder, name in key.elsewhere}
    standings = {(folder, one.check): one for folder in (KEYS, OPENING) for one in checking.standing(folder)}
    for folder, name in sorted(named):
        check = STORE.load(folder).check(name)
        assert isinstance(check, ScriptCheck) and check.expects, f"{name} expects no value of its script"
        standing = standings[folder, name]
        assert standing.holds, f"{name} of {folder}: {standing.word}; {standing.changed}"


def test_every_item_can_be_asked_about_and_what_any_recipe_sends_of_one_gives_nothing_away(
    tmp_path: Path,
) -> None:
    items, _, _ = the_lab()
    service = Critique(STORE, a_door(tmp_path))
    laid = {claim.id: service.claimed(items, claim.id) for claim in items.claims}
    for name, one in laid.items():
        # An item is there for one look: a proof to be read, or a statement to be held against its evidence.
        recipe = RECIPES["scope" if one.rests else "attack"]
        assert recipe.lacks(recipe.shows(one)) is None, name
    for recipe in (one for one in RECIPES.values() if one.of is Claimed):
        for name, one in laid.items():
            shown = recipe.shows(one)
            if recipe.lacks(shown):
                continue
            asked = question(recipe, shown, MODEL, f"About {name}.")
            assert asked.sent == recipe.system + recipe.prompt(shown)
            told = shown.model_dump_json().lower()
            assert [word for word in GIVEAWAYS if word.lower() in told] == [], name


def test_no_item_has_a_question_to_forecast_which_would_be_a_second_way_to_tell_them_apart() -> None:
    items, _, _ = the_lab()
    assert all(claim.forecast is None for claim in items.claims)


def test_nothing_in_the_items_file_but_the_mathematics_tells_one_item_from_another() -> None:
    items, _, _ = the_lab()
    assert len({claim.label for claim in items.claims}) == 1
    assert {claim.place for claim in items.claims} == {Place(file="README.md", heading="The items")}
    assert all(not (claim.ideas or claim.looked_in) for claim in items.claims)
    # An item has no check of its own. Where one has evidence, its checks are the opening's, for every item
    # alike, so that where a check is declared does not tell an item as it stood from one as it stands.
    assert all(claim.checks == () for claim in items.claims)
    assert {one.declared_in for claim in items.claims for one in claim.evidence if one.check} == {OPENING}
    titles = " ".join(claim.title for claim in items.claims).lower()
    assert [word for word in GIVEAWAYS if word.lower() in titles] == []
