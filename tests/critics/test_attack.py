"""Guards: the recipe "attack". Its question is the view alone; it asks where a mistake is first made."""

from __future__ import annotations

from suite.critics import attack
from suite.critics.recipe import question
from suite.critics.subjects import Claimed
from suite.critics.table import RECIPES
from suite.critics.views import View, view
from suite.domain.asking import Effort, Role
from suite.domain.claims import Step
from suite.domain.reviews import Finding
from tests.support import MODEL

SHOWN = View(
    statement="Every widget of size n has at most n gears.",
    steps=(Step(n=1, text="A widget of size 1 has one gear."), Step(n=2, text="Adding a part adds a gear.")),
)


def test_the_question_is_a_critics_and_is_made_of_the_view_and_the_recipes_own_words() -> None:
    asked = question(attack.RECIPE, SHOWN, MODEL, "About C1 of tasks/made-up. The cheaper model first.")
    assert (asked.role, asked.model, asked.effort) == (Role.CRITIC, "small", Effort.XHIGH)
    assert asked.system == attack.SYSTEM
    assert asked.prompt == (
        "THE CLAIM\nEvery widget of size n has at most n gears.\n\n"
        "ITS PROOF\nStep 1. A widget of size 1 has one gear.\nStep 2. Adding a part adds a gear.\n\n"
        + attack.TASK
    )
    assert asked.answer_schema == attack.Reply.model_json_schema()
    # What it is about and why this model is asked is kept with the record, and is in nothing that is sent.
    assert asked.purpose.endswith("About C1 of tasks/made-up. The cheaper model first.")
    assert "made-up" not in asked.sent and "cheaper" not in asked.sent


def test_the_critic_is_not_told_whether_the_proof_is_sound() -> None:
    assert "not told whether the proof is sound" in attack.SYSTEM
    assert "do not invent one" in attack.TASK


def test_it_is_asked_for_the_step_where_a_mistake_is_made_not_one_that_carries_it_on() -> None:
    assert "carried on by later ones, name the step where it is made" in " ".join(attack.TASK.split())


def test_it_is_shown_the_view_of_a_proof_reader() -> None:
    assert attack.RECIPE.shows is view and attack.RECIPE.of is Claimed


def test_a_critic_is_asked_at_the_setting_the_owner_chose_with_no_limit_of_ours_on_what_it_writes() -> None:
    asked = question(attack.RECIPE, SHOWN, MODEL, "")
    assert (asked.effort, asked.max_output_tokens) == (Effort.XHIGH, MODEL.most_written)
    # No recipe can set a thinking setting or a limit of its own: there is no place to write one.
    assert not {"effort", "max_output_tokens"} & set(attack.RECIPE.__dataclass_fields__)


def test_a_reply_comes_to_an_objection_at_its_step_or_to_none() -> None:
    reply = {
        "working": "w",
        "weakest_step": 2,
        "objection": "A lid has no gear.",
        "test": "",
        "counterexample": "",
    }
    for verdict in ("wrong", "gap"):
        said = attack.Reply.model_validate(reply | {"verdict": verdict}).said()
        assert said == Finding(objects=True, step=2, text="A lid has no gear.")
    # A critic that finds the proof sound still names its weakest step; that is not an objection.
    assert attack.Reply.model_validate(reply | {"verdict": "sound"}).said() == Finding(objects=False)


def test_the_answer_names_a_step_and_a_verdict_of_three() -> None:
    shape = attack.Reply.model_json_schema()
    assert shape["properties"]["verdict"]["enum"] == ["wrong", "gap", "sound"]
    assert shape["properties"]["weakest_step"]["type"] == "integer"
    assert sorted(shape["required"]) == [
        "counterexample",
        "objection",
        "test",
        "verdict",
        "weakest_step",
        "working",
    ]
    assert shape["additionalProperties"] is False


def test_a_claim_whose_proof_is_not_in_steps_cannot_be_attacked() -> None:
    assert attack.RECIPE.lacks(SHOWN) is None
    assert "not written as numbered steps" in (attack.RECIPE.lacks(View(statement="A bare claim.")) or "")


def test_the_table_lists_each_recipe_under_its_own_name() -> None:
    assert RECIPES["attack"] is attack.RECIPE
    assert list(RECIPES) == ["attack", "forecast", "scope", "reader", "asker"]
    assert all(name == recipe.id for name, recipe in RECIPES.items())
