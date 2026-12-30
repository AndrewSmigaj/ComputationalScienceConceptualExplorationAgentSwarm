"""Guards: the round command. One colleague a call, through the door; each point answered; a tally."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from suite.colleagues import first
from suite.domain.rounds import Asked, FirstCheck, Novelty, Response, Round, Taken
from suite.models.claude_code import CUT_OFF
from tests.project import A_VIEW, ROUND, SET, Project

Run = Callable[..., Any]
SMALL = Asked(model="small")
YES = "made-up-colleague-yes"


def stored(project: Project) -> Round:
    (held,) = project.store.load(SET).rounds
    return held


def test_before_anyone_is_asked_it_lists_the_colleagues_and_nothing_to_count(
    project: Project, run: Run
) -> None:
    project.round(SMALL)
    said = run("round", SET, ROUND)
    assert (said.code, said.err) == (0, "")
    assert said.out == (
        f"{SET}, {ROUND}: What a colleague makes of it.\n"
        "0 of 1 colleagues asked\n"
        "  small: not asked\n"
        "points: none yet\n"
        "tally, by colleague: nothing to count yet\n"
        "problems: none\n"
    )


def test_a_dry_run_shows_all_that_would_be_sent_and_sends_and_writes_nothing(
    project: Project, run: Run
) -> None:
    path = project.round(SMALL)
    before = path.read_text(encoding="utf-8")
    said = run("round", SET, ROUND, "--ask-next", "--dry-run")
    assert (said.code, project.handed()) == (0, None)
    assert f"--- the system text ---\n{first.SYSTEM}\n" in said.out
    assert "THE LOG OF THE RUN\n# Widgets\n" in said.out and "\nI-2. Bound the gears\n" in said.out
    assert "| count-the-gears | a widget is small enough to count |" in said.out
    assert "covered_by_a_yes: False" in said.out
    assert path.read_text(encoding="utf-8") == before and not list(project.root.glob("runs/*.json"))


def test_without_a_yes_for_a_colleague_the_question_is_not_sent(project: Project, run: Run) -> None:
    project.round(SMALL)
    none = run("round", SET, ROUND, "--ask-next")
    assert (none.code, none.out) == (2, "")
    assert none.err.startswith("refused: no yes of the owner's is named for this question")
    # The yes that covers a critic's question does not cover a colleague's.
    critics = run("round", SET, ROUND, "--ask-next", "--yes", "made-up-yes")
    assert critics.err == "refused: the yes 'made-up-yes' does not cover a colleague's question\n"
    assert project.handed() is None and stored(project).next == SMALL


def test_a_colleague_is_asked_once_and_its_points_are_shown_with_claudes_answers_and_counted(
    project: Project, run: Run
) -> None:
    project.round(SMALL)
    project.allow_a_colleague()
    project.reply(A_VIEW)
    asked = run("round", SET, ROUND, "--ask-next", "--yes", YES, "--json")
    handed = project.handed()
    assert (
        asked.code == 0 and handed is not None and "THE IDEAS OF THE RUN\n2 ideas of run 1" in handed["stdin"]
    )
    assert handed["argv"][handed["argv"].index("--system-prompt") + 1] == first.SYSTEM
    run_id = asked.json["run"]
    assert stored(project).questions == (Asked(model="small", run=run_id),)

    said = run("round", SET, ROUND)
    assert (
        said.code == 0
        and "1 of 1 colleagues asked\n  small: answered; 900 tokens read, 120 written, " in said.out
    )
    assert f" s; {run_id}\n     its reading: A count and a bound; the bound rests on one case.\n" in said.out
    assert (
        "  small/weak/1\n"
        "     where: C2\n"
        "     what: Adding a part need not add a gear.\n"
        "     what would settle it: List the parts of size 4.\n"
        "     Claude: not answered yet\n"
    ) in said.out
    assert "  small: 3 points (1 try, 1 weak, 1 known). Of the 0 answered: 0 new, 0 taken; " in said.out
    assert "first check: 0 survive, 0 fail, 0 not checked; 3 not answered yet\n" in said.out

    answers = (
        Response(
            point="small/try/1",
            taken=Taken.YES,
            why="One case is thin.",
            novelty=Novelty.NEW,
            first_check=FirstCheck.SURVIVES,
            found="Size 4 has 4 gears.",
        ),
        Response(
            point="small/weak/1",
            taken=Taken.NO,
            why="The log says so itself.",
            novelty=Novelty.IN_LOG,
            where="The gear bound",
        ),
    )
    project.round(*stored(project).questions, responses=answers)
    said = run("round", SET, ROUND)
    assert (
        "     Claude: taken; new. One case is thin.\n"
        "     first check: survives a first check: Size 4 has 4 gears.\n"
    ) in said.out
    assert (
        "     Claude: not taken; already in the log (The gear bound). The log says so itself.\n"
        "     first check: not checked\n"
    ) in said.out
    assert (
        "Of the 2 answered: 1 new, 1 taken; first check: 1 survive, 0 fail, 1 not checked; 1 not answered"
        in (said.out)
    )
    assert said.out.endswith("problems: none\n")

    again = run("round", SET, ROUND, "--ask-next", "--yes", YES)
    assert (again.code, again.err) == (
        2,
        f"refused: every colleague of the round '{ROUND}' of {SET} has been asked\n",
    )


def test_a_colleague_cut_off_at_its_limit_is_written_down_with_what_it_took_and_asked_again_by_name(
    project: Project, run: Run
) -> None:
    project.round(SMALL)
    project.allow_a_colleague()
    project.reply(A_VIEW, cut_off=True)
    failed = run("round", SET, ROUND, "--ask-next", "--yes", YES, "--json")
    # The answer the program in the model's place printed after it was cut off is never read.
    assert (failed.code, failed.json["status"], failed.json["error"]) == (1, "failed", CUT_OFF)
    assert (failed.json["tokens_read"], failed.json["tokens_written"]) == (900, 700)
    assert failed.json["tokens_are_lower_bounds"] is True
    # The try that failed was paid for, so it used up the yes for one question.
    refused = run("round", SET, ROUND, "--ask-again", "small", "--yes", YES)
    assert refused.err == f"refused: the yes '{YES}' covers 1 question(s) to 'small', and 1 were asked\n"

    project.allow_a_colleague("asked-again-on-the-owners-word")
    project.reply(A_VIEW)
    again = run(
        "round", SET, ROUND, "--ask-again", "small", "--yes", "asked-again-on-the-owners-word", "--json"
    )
    assert (again.code, again.json["tokens_are_lower_bounds"]) == (0, False)
    assert stored(project).questions == (
        Asked(model="small", run=again.json["run"], earlier=(failed.json["run"],)),
    )
    said = run("round", SET, ROUND)
    assert said.code == 0 and "  small: answered; 900 tokens read, 120 written, " in said.out
    assert "     asked before: no answer; at least 900 tokens read, 700 written, " in said.out
    assert f" s; {failed.json['run']}\n       - {CUT_OFF}\n" in said.out
    assert "  small: 3 points (1 try, 1 weak, 1 known)." in said.out


def test_one_question_a_call_and_a_stored_run_can_be_read_again(project: Project, run: Run) -> None:
    project.round(SMALL)
    project.allow_a_colleague()
    both = run("round", SET, ROUND, "--ask-next", "--ask-again", "small", "--yes", YES)
    assert both.err == "refused: one question at a time: --ask-next or --ask-again, not both\n"
    assert project.handed() is None
    project.reply(A_VIEW, cut_off=True)
    failed = run("round", SET, ROUND, "--ask-next", "--yes", YES, "--json")
    project.forget()
    again = run("read-again", failed.json["run"], "--json")
    assert (again.code, project.handed()) == (0, None)  # nothing is sent
    assert again.json == failed.json
    assert (
        run("read-again", "no-such-run").err
        == "refused: there is no run 'no-such-run' in the log of questions\n"
    )


def test_in_json_it_gives_each_colleague_each_point_and_the_tally(project: Project, run: Run) -> None:
    project.round(SMALL)
    project.allow_a_colleague()
    project.reply(A_VIEW)
    run("round", SET, ROUND, "--ask-next", "--yes", YES)
    report = run("round", SET, ROUND, "--json").json
    assert (report["claim_set"], report["round"], report["problems"]) == (SET, ROUND, [])
    (colleague,) = report["colleagues"]
    assert (colleague["came"], colleague["read"], colleague["written"]) == ("answered", 900, 120)
    assert [point["point"]["id"] for point in report["points"]] == [
        "small/try/1",
        "small/weak/1",
        "small/known/1",
    ]
    assert report["points"][2]["point"]["parts"]["how sure"] == "unsure"
    (line,) = report["tally"]
    assert (line["model"], line["points"], line["unanswered"], line["answered"]) == ("small", 3, 3, 0)


def test_a_round_whose_records_do_not_fit_ends_with_one_and_says_what(project: Project, run: Run) -> None:
    astray = Response(point="small/try/1", taken=Taken.NO, why="Not worth it.", novelty=Novelty.NEW)
    project.round(Asked(model="small", run="20260102-120000-colleague-small"), responses=(astray,))
    said = run("round", SET, ROUND)
    assert said.code == 1
    assert said.out.endswith(
        "problems:\n"
        "  - the run '20260102-120000-colleague-small' of 'small' is not in runs/\n"
        "  - an answer is to the point 'small/try/1', which no colleague of the round made\n"
    )
    missing = run("round", SET, "round-9")
    assert (missing.code, missing.err) == (
        2,
        f"refused: {SET} holds no colleague round 'round-9' (it holds: {ROUND})\n",
    )
