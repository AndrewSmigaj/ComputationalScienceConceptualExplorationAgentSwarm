"""Guards: asking a critic about a claim. Only its recipe's view is sent, through the door, or nothing."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from suite.critics import asker, attack, forecast, reader, scope
from suite.critics.views import Blind, Put, Read, View
from suite.domain.asking import Role, Status
from suite.domain.claims import Covers, Evidence, Kind, Step
from suite.domain.claimsets import NotThere
from suite.domain.forecasts import Forecast, Quantity
from suite.domain.keys import Entry
from suite.domain.shapes import written
from suite.models.standin import StandIn
from suite.services.critique import Critique
from suite.services.door import Refused
from suite.store.claimsets import FileClaimSets
from tests.support import (
    A_PROOF,
    A_SCRIPT,
    MODEL,
    a_claim,
    a_claim_set,
    a_door,
    a_folder,
    a_key,
    a_planted,
    a_reference,
    an_answer,
)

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


def test_evidence_that_names_an_opened_source_is_laid_out_with_the_passages_kept_from_it(
    tmp_path: Path,
) -> None:
    read = Evidence(
        kind=Kind.LITERATURE,
        covers=Covers.WHOLE,
        source="B. Author (1990)",
        opened=True,
        reference="author-1990",
        passages=(1,),
    )
    service = critique(tmp_path, an_answer(), evidence=(read,))
    with pytest.raises(NotThere, match="holds no reference 'author-1990'"):
        service.ask("scope", SET, "C1", "small", dry_run=True)
    FileClaimSets(tmp_path, ("tasks",)).write_references(SET, (a_reference(),))
    record = service.ask("scope", SET, "C1", "small", dry_run=True)
    assert (
        'Kept from it, word for word (the abstract): "every widget of size n has at most n gears"'
        in record.question.prompt
    )
    assert "author-1990" not in record.question.sent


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
    with pytest.raises(
        Refused, match=r"there is no recipe 'flatter' \(there are: attack, forecast, scope, reader, asker\)"
    ):
        service.ask("flatter", SET, "C1", "small", "made-up-yes")
    with pytest.raises(NotThere, match="holds no claim 'C9'"):
        service.ask("attack", SET, "C9", "small", "made-up-yes")
    with pytest.raises(Refused, match="'attack' cannot be asked about C2 of tasks/made-up: its proof is not"):
        service.ask("attack", SET, "C2", "small", "made-up-yes")
    with pytest.raises(Refused, match="'huge' is not a model in config/models.toml"):
        service.ask("attack", SET, "C1", "huge", "made-up-yes")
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


def test_scope_shows_the_claim_beside_what_each_check_says_of_itself_and_none_of_our_names(
    tmp_path: Path,
) -> None:
    by_hand = Evidence(kind=Kind.BY_HAND, covers=Covers.WHOLE)
    counted = Evidence(kind=Kind.SCRIPT, covers=Covers.INSTANCES, what="sizes up to five", check="count")
    service = critique(tmp_path, an_answer(), evidence=(by_hand, counted))
    record = service.ask("scope", SET, "C1", "small", "made-up-yes")
    (shown,) = sent(service)
    assert shown == scope.SYSTEM + record.question.prompt
    assert (
        "Said to cover instances only: sizes up to five.\nWhat the script is declared to do: Counts the"
        in shown
    )
    assert "Step 2. Adding a part adds a gear." in shown
    for kept_back in ("Refuted", "A made-up claim", "C1", "made-up", "log.md", "count.py", "'count'"):
        assert kept_back not in shown
    assert record.question.purpose.startswith("The recipe 'scope' (hold the claim against what it rests on")


def test_a_proof_in_lean_is_shown_as_its_file_is_written(tmp_path: Path) -> None:
    a_folder(tmp_path)
    lean = tmp_path / SET / "lean" / "Gears.lean"
    lean.parent.mkdir()
    lean.write_text("theorem Gears.bound (n : Nat) : gears n <= n := by omega\n", encoding="utf-8")
    proved = Evidence(kind=Kind.LEAN, covers=Covers.WHOLE, check="gears")
    store = FileClaimSets(tmp_path, ("tasks",))
    store.write(a_claim_set(claims=(a_claim(evidence=(proved,)),), checks=(A_PROOF,)))
    service = Critique(store, a_door(tmp_path, an_answer(), tokens=100_000))
    asked = service.ask("scope", SET, "C1", "small", dry_run=True).question.prompt
    assert "What the file is declared to prove: The gear bound.\n" in asked
    assert "The theorems it is checked for: Gears.bound\n" in asked
    assert (
        "The Lean file as it is written:\ntheorem Gears.bound (n : Nat) : gears n <= n := by omega\n" in asked
    )
    lean.unlink()
    with pytest.raises(Refused, match="'scope' cannot be asked about C1 of tasks/made-up: the Lean file"):
        service.ask("scope", SET, "C1", "small", dry_run=True)


def test_an_item_drawn_from_another_claim_set_is_shown_with_that_claim_sets_word_on_its_check(
    tmp_path: Path,
) -> None:
    service = critique(tmp_path, an_answer())
    theirs = Evidence(kind=Kind.SCRIPT, covers=Covers.WHOLE, check="count", declared_in=SET)
    items = a_claim_set(id="tasks/items", claims=(a_claim(id="L-1", evidence=(theirs,)),), checks=())
    a_folder(tmp_path, "tasks/items")
    FileClaimSets(tmp_path, ("tasks",)).write(items)
    asked = service.ask("scope", "tasks/items", "L-1", "small", dry_run=True).question
    assert f"What the script is declared to do: {A_SCRIPT.what}\n" in asked.prompt
    assert "tasks/" not in asked.sent and "L-1" not in asked.sent
    gone = Evidence(kind=Kind.SCRIPT, covers=Covers.WHOLE, check="tally", declared_in=SET)
    FileClaimSets(tmp_path, ("tasks",)).write(
        items.model_copy(update={"claims": (a_claim(evidence=(gone,)),)})
    )
    with pytest.raises(NotThere, match="tasks/made-up declares no check 'tally'"):
        service.ask("scope", "tasks/items", "C1", "small", dry_run=True)


def test_a_reader_is_sent_one_text_of_the_claim_set_and_nothing_of_any_claim(tmp_path: Path) -> None:
    service = critique(tmp_path, an_answer())
    note = tmp_path / SET / "hand-in" / "note.txt"
    note.parent.mkdir()
    note.write_text("Finding: a widget of size 3 has 3 gears. [computed]\n", encoding="utf-8")
    record = service.ask("reader", SET, "hand-in/note.txt", "small", "made-up-yes")
    (shown,) = sent(service)
    assert shown == reader.SYSTEM + reader.prompt(Read(text=note.read_text(encoding="utf-8")))
    for kept_back in (
        "at most n gears",
        "Adding a part",
        "Refuted",
        "A made-up claim",
        "made-up",
        "note.txt",
    ):
        assert kept_back not in shown
    assert record.question.purpose.endswith("About hand-in/note.txt of tasks/made-up.")


def test_a_text_that_is_not_a_file_of_the_claim_set_is_refused_whatever_its_name_leads_to(
    tmp_path: Path,
) -> None:
    service = critique(tmp_path, an_answer())
    (tmp_path / "secret.txt").write_text("Not of any claim set.\n", encoding="utf-8")
    for name in ("gone.txt", "../../secret.txt", "C1"):
        with pytest.raises(Refused, match="tasks/made-up holds no text"):
            service.ask("reader", SET, name, "small", "made-up-yes")
    (tmp_path / SET / "empty.txt").write_text("\n", encoding="utf-8")
    with pytest.raises(Refused, match="'reader' cannot be asked about empty.txt of tasks/made-up: the text"):
        service.ask("reader", SET, "empty.txt", "small", "made-up-yes")
    with pytest.raises(NotThere, match="holds no claim 'log.md'"):
        service.ask("scope", SET, "log.md", "small", "made-up-yes")
    assert sent(service) == []


def test_an_asker_is_sent_the_question_as_it_was_put_and_the_text_and_nothing_of_any_claim(
    tmp_path: Path,
) -> None:
    service = critique(tmp_path, an_answer())
    folder = tmp_path / SET / "hand-in"
    folder.mkdir()
    (folder / "note.txt").write_text(
        "Finding: a widget of size 3 has 3 gears. [computed]\n", encoding="utf-8"
    )
    (folder / "asked.txt").write_text("How many gears has a widget of size 3?\n", encoding="utf-8")
    record = service.ask(
        "asker", SET, "hand-in/note.txt", "small", "made-up-yes", answers="hand-in/asked.txt"
    )
    (shown,) = sent(service)
    assert shown == asker.SYSTEM + asker.prompt(
        Put(
            question="How many gears has a widget of size 3?\n",
            text="Finding: a widget of size 3 has 3 gears. [computed]\n",
        )
    )
    for kept_back in ("at most n gears", "Adding a part", "Refuted", "A made-up claim", "made-up", ".txt"):
        assert kept_back not in shown
    assert record.question.purpose.endswith("About hand-in/note.txt of tasks/made-up.")


def test_a_text_is_held_against_a_question_only_where_one_is_there_to_hold_it_against(tmp_path: Path) -> None:
    service = critique(tmp_path, an_answer())
    (tmp_path / SET / "note.txt").write_text("Finding: a widget of size 3 has 3 gears.\n", encoding="utf-8")
    with pytest.raises(Refused, match="'asker' cannot be asked about note.txt of tasks/made-up: there is no"):
        service.ask("asker", SET, "note.txt", "small", "made-up-yes")
    with pytest.raises(Refused, match="tasks/made-up holds no text 'gone.txt'"):
        service.ask("asker", SET, "note.txt", "small", "made-up-yes", answers="gone.txt")
    with pytest.raises(Refused, match="tasks/made-up holds no text '../../outside.txt'"):
        service.ask("asker", SET, "note.txt", "small", "made-up-yes", answers="../../outside.txt")
    with pytest.raises(Refused, match="'attack' is asked about a claim, and only a text answers a question"):
        service.ask("attack", SET, "C1", "small", "made-up-yes", answers="note.txt")
    assert sent(service) == []
