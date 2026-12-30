"""Guards: asking a critic about a claim. Only its recipe's view is sent, through the door, or nothing."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from suite.critics import attack, forecast
from suite.critics.views import Blind, View
from suite.domain.asking import Role, Status
from suite.domain.claims import Step
from suite.domain.claimsets import NotThere
from suite.domain.forecasts import Forecast, Quantity
from suite.domain.keys import Entry
from suite.domain.shapes import written
from suite.models.standin import StandIn
from suite.services.critique import Critique
from suite.services.door import Refused
from suite.store.claimsets import FileClaimSets
from tests.support import MODEL, a_claim, a_claim_set, a_door, a_folder, a_key, a_planted, an_answer

SET = "tasks/made-up"
STEPS = (Step(n=1, text="A widget of size 1 has one gear."), Step(n=2, text="Adding a part adds a gear."))


def critique(root: Path, *answers: Any, **claim_changes: Any) -> Critique:
    """The made-up claim set on disk, its claim C1 proved in two steps and a bare claim C2 beside it."""
    a_folder(root)
    store = FileClaimSets(root, ("tasks",))
    proved = a_claim(label="Refuted in review", proof=STEPS, **claim_changes)
    store.write(a_claim_set(claims=(proved, a_claim(id="C2"))))
    # A critic may write far more than the made-up yes allows for by itself, so this one allows for it.
    return Critique(store, a_door(root, *answers, tokens=100_000))


def sent(service: Critique) -> list[str]:
    assert isinstance(service.door.runner, StandIn)
    return [question.sent for question, _ in service.door.runner.asked]


def test_a_dry_run_writes_out_what_the_critic_would_be_shown_and_sends_nothing(tmp_path: Path) -> None:
    service = critique(tmp_path, an_answer())
    record = service.ask("attack", SET, "C1", "small", dry_run=True)
    assert (record.status, record.model_name, sent(service)) == (Status.DRY_RUN, MODEL.name, [])
    assert record.question.role is Role.CRITIC
    assert record.question.prompt.startswith("THE CLAIM\nEvery widget of size n has at most n gears.\n")
    assert "Step 2. Adding a part adds a gear." in record.question.prompt
    assert (tmp_path / "runs" / "previews" / f"{record.id}.json").exists()


def test_a_covered_question_is_sent_and_holds_nothing_but_the_view_and_the_recipe(tmp_path: Path) -> None:
    service = critique(tmp_path, an_answer())
    record = service.ask("attack", SET, "C1", "small", "made-up-yes", why="The cheaper model first.")
    assert record.status is Status.ANSWERED and service.door.ledger.records() == [record]
    (shown,) = sent(service)
    assert shown == attack.SYSTEM + attack.prompt(View(statement=a_claim().statement, steps=STEPS))
    for kept_back in ("Refuted", "A made-up claim", "C1", "made-up", "cheaper", "log.md"):
        assert kept_back not in shown
    assert record.question.purpose.endswith("About C1 of tasks/made-up. The cheaper model first.")


def test_without_a_yes_nothing_is_sent(tmp_path: Path) -> None:
    service = critique(tmp_path, an_answer())
    with pytest.raises(Refused, match="no yes of the owner's is named"):
        service.ask("attack", SET, "C1", "small")
    assert sent(service) == [] and not (tmp_path / "runs").exists()


def test_a_recipe_or_a_claim_that_is_not_there_and_a_claim_without_steps_are_refused(tmp_path: Path) -> None:
    service = critique(tmp_path, an_answer())
    with pytest.raises(Refused, match=r"there is no recipe 'flatter' \(there are: attack, forecast\)"):
        service.ask("flatter", SET, "C1", "small", "made-up-yes")
    with pytest.raises(NotThere, match="holds no claim 'C9'"):
        service.ask("attack", SET, "C9", "small", "made-up-yes")
    with pytest.raises(Refused, match="'attack' cannot be asked about C2 of tasks/made-up: its proof is not"):
        service.ask("attack", SET, "C2", "small", "made-up-yes")
    assert sent(service) == []


def test_a_claim_that_holds_a_private_string_is_not_shown_to_anyone(tmp_path: Path) -> None:
    service = critique(tmp_path, an_answer(), statement="Jordan Example's widget has at most n gears.")
    for dry_run in (True, False):
        with pytest.raises(Refused, match="the prompt contains private string number 1"):
            service.ask("attack", SET, "C1", "small", "made-up-yes", dry_run=dry_run)
    assert sent(service) == [] and not (tmp_path / "runs").exists()


def test_whatever_an_answer_key_says_of_a_claim_none_of_it_is_in_the_question(tmp_path: Path) -> None:
    service = critique(tmp_path, an_answer())
    before = service.ask("attack", SET, "C1", "small", dry_run=True).question
    told = a_planted(wrong="KEY-WRONG: step 2 adds a gear.", sound="KEY-SOUND: n - 1 gears.")
    key = a_key(Entry(item="C1", drawn_from="KEY-FROM: a made-up claim", planted=told))
    keys = a_folder(tmp_path, "tasks/keys")
    (keys / "key.json").write_text(written(key), encoding="utf-8")
    assert service.claim_sets.load("tasks/keys").key == key
    after = service.ask("attack", SET, "C1", "small", "made-up-yes").question
    assert (after.system, after.prompt) == (before.system, before.prompt)
    assert "KEY-" not in "".join(sent(service)) and "tasks/keys" not in "".join(sent(service))


def test_a_forecast_sends_the_question_written_for_the_claim_and_nothing_of_our_answer(
    tmp_path: Path,
) -> None:
    asked = Forecast(
        question="How many gears can a widget of size 7 have at most?",
        quantities=(Quantity(name="gears", ours="3 + 4", within=0.0),),
    )
    service = critique(tmp_path, an_answer(), forecast=asked)
    record = service.ask("forecast", SET, "C1", "small", "made-up-yes")
    (shown,) = sent(service)
    assert shown == forecast.SYSTEM + forecast.prompt(Blind(question=asked.question, wanted=("gears",)))
    for kept_back in ("at most n gears", "3 + 4", "one gear", "Adding a part", "Refuted", "C1", "made-up"):
        assert kept_back not in shown
    assert record.question.purpose.startswith("The recipe 'forecast' (answer the question the claim answers")
    with pytest.raises(Refused, match="'forecast' cannot be asked about C2 of tasks/made-up: no question is"):
        service.ask("forecast", SET, "C2", "small", "made-up-yes")
