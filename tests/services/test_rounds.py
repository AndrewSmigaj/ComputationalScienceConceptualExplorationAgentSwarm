"""Guards: a colleague round at work. Only the log, ideas and index are sent; each point gets an answer."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from suite.colleagues import first
from suite.colleagues.views import ideas_in_words, index_of
from suite.domain.asking import Answer, Role, Status, Usage
from suite.domain.claimsets import NotThere
from suite.domain.reviews import Objection, Review, ReviewsFile
from suite.domain.rounds import Asked, Came, Novelty, Response, Round, Taken, Try
from suite.domain.shapes import written
from suite.models.standin import StandIn
from suite.services.door import Refused
from suite.services.rounds import Rounds
from suite.store.claimsets import FileClaimSets
from suite.store.library import FileLibrary
from tests.project import A_VIEW, IDEAS, LIBRARY
from tests.support import (
    MODEL,
    OTHER_MODEL,
    WORDING,
    a_claim,
    a_claim_set,
    a_door,
    a_folder,
    a_question,
    a_start,
    an_answer,
    asked,
)

SET, ROUND = "tasks/made-up", "round-1"
LOG = "# A made-up log\n\nSome words.\n\n## The statements"
BOTH = frozenset({MODEL.key, OTHER_MODEL.key})
A_REPLY = an_answer(structured=A_VIEW)
ANOTHER = an_answer(
    structured=A_VIEW | {"to_try": [], "resembles": []},
    start=a_start(model=OTHER_MODEL.name),
    models_used=(OTHER_MODEL.name,),
)


def rounds(root: Path, *answers: Any, ideas: bool = True, library: bool = True, **yes: Any) -> Rounds:
    """The made-up claim set on disk as an opening: a claim written down in its log, ideas, a technique
    library beside it, and a round of two colleagues of whom neither has been asked."""
    folder = a_folder(root)
    store = FileClaimSets(root, ("tasks",))
    store.write(a_claim_set(claims=(a_claim(label="Refuted in review"),)))
    if ideas:
        (folder / "ideas.json").write_text(IDEAS.model_dump_json(indent=2), encoding="utf-8")
    if library:
        (root / "library").mkdir()
        (root / "library" / "README.md").write_text(LIBRARY, encoding="utf-8")
    asked = (Asked(model=MODEL.key), Asked(model=OTHER_MODEL.key))
    store.write_round(
        SET, Round(version=1, id=ROUND, what="What two colleagues make of it.", questions=asked)
    )
    covered: dict[str, Any] = {"roles": frozenset({Role.COLLEAGUE}), "models": BOTH, "tokens": 200_000}
    return Rounds(store, FileLibrary(root / "library"), a_door(root, *answers, **(covered | yes)))


def sent(service: Rounds) -> list[str]:
    assert isinstance(service.door.runner, StandIn)
    return [question.sent for question, _ in service.door.runner.asked]


def held(service: Rounds) -> Round:
    (one,) = service.claim_sets.load(SET).rounds
    return one


def test_a_dry_run_writes_out_what_the_colleague_would_be_shown_and_sends_and_keeps_nothing(
    tmp_path: Path,
) -> None:
    service = rounds(tmp_path, A_REPLY)
    record = service.ask_next(SET, ROUND, dry_run=True)
    assert (record.status, record.model_name, sent(service)) == (Status.DRY_RUN, MODEL.name, [])
    assert record.question.role is Role.COLLEAGUE
    assert (tmp_path / "runs" / "previews" / f"{record.id}.json").exists()
    assert held(service).next == Asked(model=MODEL.key)


def test_a_colleague_is_sent_the_log_the_ideas_and_the_index_and_nothing_else_of_ours(tmp_path: Path) -> None:
    service = rounds(tmp_path, A_REPLY)
    said = (Objection(text="REVIEW-TEXT"),)
    review = Review(claim="C1", by=Role.CRITIC, run="r", wording=WORDING, objections=said)
    (tmp_path / SET / "reviews.json").write_text(
        written(ReviewsFile(version=2, reviews=(review,))), encoding="utf-8"
    )
    record = service.ask_next(SET, ROUND, "made-up-yes")
    (shown,) = sent(service)
    assert shown == first.SYSTEM + (
        f"THE LOG OF THE RUN\n{LOG}\n\n"
        f"THE IDEAS OF THE RUN\n{ideas_in_words(IDEAS)}\n\n"
        f"THE INDEX OF OUR TECHNIQUE LIBRARY\n{first.INDEX_LEAD}\n\n{index_of(LIBRARY)}\n\n"
        f"{first.TASK}"
    )
    # Not the claim's record, a review of it, how the library is used, or why this question is asked.
    for kept_back in ("Refuted", "at most n gears", "REVIEW-TEXT", "How an agent uses it", "two colleagues"):
        assert kept_back not in shown
    assert record.question.purpose == (
        f"The first question of the colleague round '{ROUND}' of {SET} ({first.WHAT}). "
        "What two colleagues make of it."
    )


def test_each_call_asks_the_next_colleague_and_writes_down_the_run_that_answered(tmp_path: Path) -> None:
    service = rounds(tmp_path, A_REPLY, ANOTHER)
    one = service.ask_next(SET, ROUND, "made-up-yes")
    assert held(service).questions == (Asked(model=MODEL.key, run=one.id), Asked(model=OTHER_MODEL.key))
    two = service.ask_next(SET, ROUND, "made-up-yes")
    assert [asked.run for asked in held(service).questions] == [one.id, two.id] and one.id != two.id
    assert asked(service.door) == [MODEL.name, OTHER_MODEL.name]
    with pytest.raises(Refused, match=f"every colleague of the round '{ROUND}' of {SET} has been asked"):
        service.ask_next(SET, ROUND, "made-up-yes")
    assert len(sent(service)) == 2


STOPPED = Answer(
    raw="{}",
    start=a_start(),
    usage=Usage(input=40, output=900, estimated=True),
    seconds=900.0,
    error="no answer after 900 seconds; stopped",
)


def test_a_colleague_whose_run_brought_no_answer_is_asked_again_only_when_told_to(tmp_path: Path) -> None:
    service = rounds(tmp_path, STOPPED, A_REPLY)
    failed = service.ask_next(SET, ROUND, "made-up-yes")
    # By itself the round goes on to the next colleague; the one that failed is asked again by name.
    assert held(service).next == Asked(model=OTHER_MODEL.key)
    again = service.ask_again(SET, ROUND, MODEL.key, "made-up-yes")
    assert held(service).questions[0] == Asked(model=MODEL.key, run=again.id, earlier=(failed.id,))
    assert sent(service)[0] == sent(service)[1]  # the same question, word for word
    sheet = service.sheet(SET, ROUND)
    small = sheet.heard[0]
    assert (small.came, small.estimated, sheet.problems) == (Came.ANSWERED, False, ())
    assert small.earlier == (
        Try(
            run=failed.id,
            came=Came.NO_ANSWER,
            notes=("no answer after 900 seconds; stopped",),
            read=40,
            written=900,
            estimated=True,
            seconds=900.0,
        ),
    )
    assert len(sheet.entries) == 3


def test_asking_again_is_refused_for_one_who_answered_was_not_asked_or_is_not_of_the_round(
    tmp_path: Path,
) -> None:
    service = rounds(tmp_path, A_REPLY)
    with pytest.raises(Refused, match="'large' has not been asked in the round 'round-1' yet"):
        service.ask_again(SET, ROUND, OTHER_MODEL.key, "made-up-yes")
    with pytest.raises(Refused, match="'huge' is not a colleague of the round 'round-1' of tasks/made-up"):
        service.ask_again(SET, ROUND, "huge", "made-up-yes")
    answered = service.ask_next(SET, ROUND, "made-up-yes")
    with pytest.raises(Refused, match=f"'small' answered the round's question .the run '{answered.id}'."):
        service.ask_again(SET, ROUND, MODEL.key, "made-up-yes")
    assert len(sent(service)) == 1 and held(service).questions[0].earlier == ()


def test_an_earlier_run_that_is_not_there_or_not_the_rounds_question_is_said(tmp_path: Path) -> None:
    either = frozenset({Role.COLLEAGUE, Role.CRITIC})
    service = rounds(tmp_path, A_REPLY, an_answer(), roles=either)
    record = service.ask_next(SET, ROUND, "made-up-yes")
    other = service.door.ask(a_question(), "made-up-yes")
    before = (other.id, "20260102-110000-colleague-small")
    service.claim_sets.write_round(
        SET,
        held(service).model_copy(
            update={
                "questions": (
                    Asked(model=MODEL.key, run=record.id, earlier=before),
                    Asked(model=OTHER_MODEL.key),
                )
            }
        ),
    )
    sheet = service.sheet(SET, ROUND)
    assert sheet.problems == (
        f"the run '{other.id}' is not this round's question to 'small'",
        "the run '20260102-110000-colleague-small' of 'small' is not in runs/",
    )
    assert [(one.run, one.came, one.read) for one in sheet.heard[0].earlier] == [
        (other.id, Came.NO_ANSWER, 0),
        ("20260102-110000-colleague-small", Came.NO_ANSWER, 0),
    ]


def test_without_a_yes_for_a_colleague_nothing_is_sent_and_nothing_written_down(tmp_path: Path) -> None:
    service = rounds(tmp_path, A_REPLY)
    with pytest.raises(Refused, match="no yes of the owner's is named"):
        service.ask_next(SET, ROUND)
    critics_only = rounds(tmp_path / "other", A_REPLY, roles=frozenset({Role.CRITIC}))
    with pytest.raises(Refused, match="the yes 'made-up-yes' does not cover a colleague's question"):
        critics_only.ask_next(SET, ROUND, "made-up-yes")
    for one in (service, critics_only):
        assert sent(one) == [] and held(one).next == Asked(model=MODEL.key)


def test_an_opening_with_no_ideas_or_no_library_and_a_round_that_is_not_there_are_refused(
    tmp_path: Path,
) -> None:
    no_ideas = rounds(tmp_path / "a", A_REPLY, ideas=False)
    with pytest.raises(Refused, match=f"a colleague cannot be asked about {SET}: .* for: ideas$"):
        no_ideas.ask_next(SET, ROUND, "made-up-yes")
    no_library = rounds(tmp_path / "b", A_REPLY, library=False)
    with pytest.raises(Refused, match="for: the technique library's index$"):
        no_library.ask_next(SET, ROUND, "made-up-yes")
    with pytest.raises(NotThere, match=rf"{SET} holds no colleague round 'round-9' \(it holds: {ROUND}\)"):
        no_library.ask_next(SET, "round-9", "made-up-yes")
    assert sent(no_ideas) == sent(no_library) == []


def test_a_log_that_holds_a_private_string_is_not_shown_to_anyone(tmp_path: Path) -> None:
    service = rounds(tmp_path, A_REPLY)
    with (tmp_path / SET / "log.md").open("a", encoding="utf-8") as log:
        log.write("\nJordan Example counted these.\n")
    for dry_run in (True, False):
        with pytest.raises(Refused, match="the prompt contains private string number 1"):
            service.ask_next(SET, ROUND, "made-up-yes", dry_run=dry_run)
    assert sent(service) == [] and not (tmp_path / "runs").exists()


def test_the_sheet_reads_the_points_out_of_the_runs_and_sets_claudes_answers_beside_them(
    tmp_path: Path,
) -> None:
    service = rounds(tmp_path, A_REPLY, ANOTHER)
    before = service.sheet(SET, ROUND)
    assert [one.came for one in before.heard] == [Came.NOT_ASKED, Came.NOT_ASKED]
    assert (before.entries, before.problems) == ((), ())
    service.ask_next(SET, ROUND, "made-up-yes")
    service.ask_next(SET, ROUND, "made-up-yes")
    answer = Response(point="small/weak/1", taken=Taken.YES, why="A lid has no gear.", novelty=Novelty.NEW)
    service.claim_sets.write_round(SET, held(service).model_copy(update={"responses": (answer,)}))
    sheet = service.sheet(SET, ROUND)
    assert [(one.question.model, one.came, one.read, one.written) for one in sheet.heard] == [
        ("small", Came.ANSWERED, 40, 60),
        ("large", Came.ANSWERED, 40, 60),
    ]
    assert sheet.heard[0].reading == "A count and a bound; the bound rests on one case."
    assert [(entry.point.id, entry.response) for entry in sheet.entries] == [
        ("small/try/1", None),
        ("small/weak/1", answer),
        ("small/known/1", None),
        ("large/weak/1", None),
    ]
    assert sheet.entries[1].point.parts["what"] == "Adding a part need not add a gear."
    assert sheet.problems == ()


@pytest.mark.parametrize(
    ("answer", "came", "note"),
    [
        (
            an_answer(declined="a safeguard: flagged", error="the model asked declined to answer"),
            Came.DECLINED,
            "a safeguard: flagged",
        ),
        (an_answer(error="no answer after 900 seconds; stopped"), Came.NO_ANSWER, "no answer after 900"),
        (an_answer(structured={"reading": "Fine."}), Came.NO_ANSWER, "not in the shape that was asked for"),
        (
            an_answer(structured=A_VIEW, models_used=(MODEL.name, "other-1")),
            Came.NO_ANSWER,
            "other models were used, so it is not this model's answer: other-1",
        ),
    ],
)
def test_a_run_that_is_no_answer_of_the_colleague_gives_no_points_and_says_why(
    tmp_path: Path, answer: Any, came: Came, note: str
) -> None:
    service = rounds(tmp_path, answer)
    record = service.ask_next(SET, ROUND, "made-up-yes")
    sheet = service.sheet(SET, ROUND)
    assert held(service).questions[0].run == record.id  # it was asked and paid for, so it is written down
    assert sheet.heard[0].came is came and note in sheet.heard[0].notes[0]
    assert (sheet.entries, sheet.problems) == ((), ())


def test_what_does_not_fit_in_a_rounds_records_is_said(tmp_path: Path) -> None:
    either = frozenset({Role.COLLEAGUE, Role.CRITIC})
    service = rounds(tmp_path, A_REPLY, ANOTHER, roles=either)
    record = service.ask_next(SET, ROUND, "made-up-yes")
    # A critic's question to the other model, answered in a colleague's shape: it is still not the round's.
    other = service.door.ask(a_question(model=OTHER_MODEL.key), "made-up-yes")
    astray = Response(point="small/try/7", taken=Taken.NO, why="Not worth it.", novelty=Novelty.NEW)
    colleagues = (
        Asked(model=MODEL.key, run=record.id),
        Asked(model=OTHER_MODEL.key, run=other.id),
        Asked(model="huge", run="20260102-130000-colleague-huge"),
    )
    service.claim_sets.write_round(
        SET, held(service).model_copy(update={"questions": colleagues, "responses": (astray,)})
    )
    sheet = service.sheet(SET, ROUND)
    assert sheet.problems == (
        f"the run '{other.id}' is not this round's question to 'large'",
        "'huge' is not a model in config/models.toml",
        "the run '20260102-130000-colleague-huge' of 'huge' is not in runs/",
        "an answer is to the point 'small/try/7', which no colleague of the round made",
    )
    assert [one.came for one in sheet.heard] == [Came.ANSWERED, Came.NO_ANSWER, Came.NO_ANSWER]
    assert [entry.point.model for entry in sheet.entries] == ["small"] * 3
