"""Guards: how a text on its way out stands, read from the records, the hub's looks and the owner's desk."""

from __future__ import annotations

from datetime import timedelta
from pathlib import Path

import pytest

from suite.domain.checks import Standing
from suite.domain.claimsets import ClaimSet, NotThere
from suite.domain.desk import Kind
from suite.domain.hub import Found
from suite.domain.numbers import FromOutput, Sources
from suite.domain.ready import How, Stands
from suite.domain.texts import HOLD, Asked, Posted, Reread, on_the_desk
from suite.services.checking import Standings
from suite.services.desk import OwnersDesk
from suite.services.texts import Keeper, Texts
from suite.store.claimsets import FileClaimSets
from tests.project import SET, Project, a_project
from tests.support import NOON, PRIVATE, Clock, MemoryDesk, SomeLooks, a_look, a_press
from tests.texts import FILE, NAME, NOW, PASSES, WORDS, a_text, on_disk

PROJECT = Path(__file__).resolve().parents[2]
REAL = "tasks/475edf736ec8"
ON = SomeLooks(a_look(12, Found.ON))  # the hub found on at noon, when the question was read again after


def texts(project: Project, desk: MemoryDesk | None = None, looks: SomeLooks = ON) -> Texts:
    """The service over the made-up project, with the one check of its opening passing."""
    return Texts(
        openings=project.store,
        standings=lambda _: tuple(PASSES.values()),
        hub_looks=looks,
        desk=desk or MemoryDesk(),
        private=PRIVATE,
        now=lambda: NOW,
    )


@pytest.fixture
def project(tmp_path: Path) -> Project:
    made = a_project(tmp_path)
    on_disk(made)
    return made


def test_a_text_is_read_with_its_words_its_question_and_how_it_stands(project: Project) -> None:
    (one,) = texts(project).of(SET)
    assert (one.claim_set, one.text.name, one.words, one.miscut) == (SET, NAME, WORDS, "")
    assert one.question.startswith("How many gears")
    assert (one.ready.met, one.ready.how) == (10, How.MAY_GO)
    assert texts(project).one(SET, NAME) == one
    with pytest.raises(NotThere, match="holds no text 'other'"):
        texts(project).one(SET, "other")
    assert texts(a_project(project.root.parent / "another")).of(SET) == ()


def test_it_waits_while_the_last_look_found_the_hub_off_or_nobody_looked(project: Project) -> None:
    for looks in (SomeLooks(), SomeLooks(a_look(12, Found.ON), a_look(13, Found.OFF))):
        ready = texts(project, looks=looks).one(SET, NAME).ready
        assert (ready.met, ready.how) == (9, How.WAITS_FOR_HUB)


def test_where_the_checks_stand_is_asked_and_never_run(project: Project) -> None:
    never_run = Texts(project.store, Standings(project.store).of, ON, MemoryDesk(), PRIVATE, lambda: NOW)
    ready = never_run.one(SET, NAME).ready
    assert [one.n for one in ready.conditions if not one.met] == [1]
    assert not (project.folder / "gears.json").exists()  # the check's script did not run
    assert [(one.check, one.holds) for one in Standings(project.store).of(SET)] == [("count", False)]


def test_a_decimal_of_the_text_is_traced_through_the_sources_declared_for_it(project: Project) -> None:
    words = WORDS.replace("3 gears. [computed]", "3 gears, 1.5 for every two parts. [computed]")
    on_disk(project, words=words)
    assert texts(project).one(SET, NAME).ready.conditions[1].says == (
        "the text holds 1 decimals and no sources are declared",
    )
    ratio = FromOutput(kind="output", number="1.5", file="gears.json", at=("ratio",))
    project.store.write_sources(SET, "answer", Sources(version=1, text=FILE, numbers=(ratio,)))
    (said,) = texts(project).one(SET, NAME).ready.conditions[1].says
    assert "gears.json" in said  # the table its source names is not there: no check has written it


def test_a_stop_on_the_owners_desk_holds_the_text_and_lifting_it_waits_for_their_message(
    project: Project,
) -> None:
    store, clock = MemoryDesk(), Clock()
    owner = OwnersDesk(store, clock)
    about = on_the_desk(SET, a_text())
    stop = owner.keep(a_press(Kind.STOP, about=about, what=about.model_copy(update={"id": HOLD})))

    held = texts(project, store).one(SET, NAME).ready
    assert (held.how, held.may_go, held.held) == (How.ON_HOLD, False, stop)
    assert held.conditions[9].stands is Stands.WAITS_FOR_OWNER

    owner.take_back(stop.id)
    lifted = texts(project, store).one(SET, NAME).ready
    assert (lifted.how, lifted.may_go) == (How.STANDS_AGAIN, False)

    store.wrote_at = clock()  # the owner writes to Claude in the conversation
    assert texts(project, store).one(SET, NAME).ready.how is How.MAY_GO
    # A stop on another thing holds nothing here.
    owner.keep(a_press(Kind.STOP))
    assert texts(project, store).one(SET, NAME).ready.may_go


def test_claude_writes_down_the_question_read_again_and_the_post(project: Project) -> None:
    keeper = Keeper(project.store, lambda: NOW + timedelta(microseconds=5))
    on_disk(project, a_text(reread=None))
    assert not texts(project).one(SET, NAME).ready.conditions[8].met

    read = keeper.question_read(SET, NAME, Asked.AS_IT_WAS)
    assert read.reread == Reread(at=NOW, found=Asked.AS_IT_WAS)  # to the second
    assert project.store.load(SET).text(NAME) == read
    assert texts(project).one(SET, NAME).ready.may_go

    keeper.question_read(SET, NAME, Asked.ANSWERED)
    found = texts(project).one(SET, NAME).ready
    assert found.conditions[8].says == ("the question was found answered by another",)

    posted = keeper.posted(SET, NAME, "f-123")
    assert posted.posted == Posted(at=NOW, id="f-123")
    assert texts(project).one(SET, NAME).ready.how is How.POSTED
    with pytest.raises(NotThere):
        keeper.posted(SET, "other", "f-1")


def test_a_post_cannot_be_written_down_for_a_text_without_a_yes(project: Project) -> None:
    on_disk(project, a_text(yes=None))
    with pytest.raises(ValueError, match="a text that was posted had the owner's yes"):
        Keeper(project.store, lambda: NOW).posted(SET, NAME, "f-1")
    assert project.store.load(SET).text(NAME).posted is None


class ReadAgain(FileClaimSets):
    """The real records, with the question of the text in hand read again at `reread`. Nothing is written."""

    def __init__(self, root: Path, parents: tuple[str, ...], *, reread: Reread) -> None:
        super().__init__(root, parents)
        self.reread = reread

    def load(self, claim_set_id: str) -> ClaimSet:
        held = super().load(claim_set_id)
        texts = tuple(
            text.model_copy(update={"reread": self.reread}) if text.in_hand else text for text in held.texts
        )
        return held.model_copy(update={"texts": texts})


def test_the_real_text_is_approved_and_waits_only_for_the_hub() -> None:
    """The second trial's text as its records stand: every condition but the hub's is met, with the looks
    at the text as it was one word earlier, and the record saying which word."""
    real = FileClaimSets(PROJECT, ("tasks",))

    def as_things_stand(looks: SomeLooks, reread: Reread | None = None) -> Texts:
        openings = real if reread is None else ReadAgain(PROJECT, ("tasks",), reread=reread)
        return Texts(openings, Standings(real).of, looks, MemoryDesk(), PRIVATE, lambda: NOON)

    waiting = as_things_stand(SomeLooks(a_look(7))).one(REAL, "trial-2")
    assert (waiting.ready.met, waiting.ready.how) == (9, How.WAITS_FOR_HUB)
    assert [one.stands for one in waiting.ready.conditions if not one.met] == [Stands.WAITS_FOR_HUB]
    for n in (6, 7):
        (said,) = waiting.ready.conditions[n - 1].says
        assert said.startswith("after that look: the word “[argued]” was moved")
    assert len(waiting.lines) == 19 and len(waiting.words) == 1997

    back = SomeLooks(a_look(11, Found.ON))
    read = Reread(at=NOON - timedelta(minutes=10), found=Asked.AS_IT_WAS)
    assert as_things_stand(back, read).one(REAL, "trial-2").ready.how is How.MAY_GO
    others = {one.text.name: one.ready.how for one in as_things_stand(back).of(REAL)}
    assert others == {"draft-finding": How.SET_ASIDE, "trial-1": How.SET_ASIDE, "trial-2": How.NOT_READY}


def test_the_looks_at_the_real_text_name_the_text_their_kept_runs_were_shown() -> None:
    import json

    from suite.critics import asker, reader
    from suite.domain.texts import mark_of

    real = FileClaimSets(PROJECT, ("tasks",))
    text = real.load(REAL).text("trial-2")
    tasks = {"reader": reader.TASK, "asker": asker.TASK}
    assert [look.recipe for look in text.looks] == ["reader", "asker", "reader", "asker"]
    for look in text.looks:
        run = json.loads((PROJECT / "runs" / f"{look.run}.json").read_text(encoding="utf-8"))
        prompt = run["question"]["prompt"]
        shown = prompt[
            prompt.index("THE TEXT\n") + len("THE TEXT\n") : prompt.index("\n\n" + tasks[look.recipe])
        ]
        assert look.saw == mark_of(shown)
    # Only the last look of each kind is tied to the text as it now stands, by what changed after it.
    assert [look.since is not None for look in text.looks] == [False, False, True, True]


def test_standings_are_the_same_whoever_asks(tmp_path: Path) -> None:
    project = a_project(tmp_path)
    assert Standings(project.store).of(SET) == [Standing(check="count")]
