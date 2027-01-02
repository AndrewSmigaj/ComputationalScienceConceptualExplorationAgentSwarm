"""Guards: what the Text page says. Every state of the owner's yes and of the ten conditions has its words."""

from __future__ import annotations

from datetime import timedelta
from typing import Any

import pytest

from suite.domain import desk
from suite.domain.ready import RECORDED, Condition, Facts, How, Stands, TextNow, text_now
from suite.domain.texts import HOLD, TAKE_BACK, Line, Posted, Reading, Yes, mark_of
from suite.views import text as view
from suite.views.text import Brief, Choice, HowKnown, Listed, Piece, PointRow, Step
from tests.domain.test_ready import a_stop
from tests.support import NOON
from tests.texts import HUB_OFF, MARK, QUESTION, SENTENCES, WORDS, a_text, some_facts

TITLES = {"C1": "The gear count", "C2": "The gear bound"}


def now(facts: Facts | None = None) -> TextNow:
    return text_now(facts or some_facts(), QUESTION)


def shown(facts: Facts | None = None) -> view.Waiting:
    one = now(facts)
    return view.waiting(one, TITLES, mark_of(one.question))


def test_every_condition_is_said_in_plain_words_with_the_process_pages_own_behind_it() -> None:
    steps = shown().steps
    assert [step.state for step in steps] == ["done"] * 10
    assert tuple(step.words for step in steps) == view.IN_PLAIN_WORDS
    assert tuple(step.recorded for step in steps) == RECORDED
    assert shown().met == "10 of 10"


@pytest.mark.parametrize(
    ("changes", "n", "step", "met"),
    [
        ({"hub": HUB_OFF}, 9, ("hold", ("when the hub is back",)), "9 of 10"),
        ({"text": a_text(yes=None)}, 10, ("now", ("waits for you",)), "9 of 10"),
        ({"held": a_stop()}, 10, ("now", ("waits for you",)), "9 of 10"),
        (
            {"held": a_stop(lifted=True)},
            10,
            ("now", ("counts from your next message to Claude",)),
            "9 of 10",
        ),
        (
            {"private": ()},
            8,
            ("wrong", ("the list of private strings is not there, so the check cannot be made",)),
            "9 of 10",
        ),
    ],
)
def test_a_condition_that_waits_or_fails_says_for_what(
    changes: dict[str, Any], n: int, step: tuple[str, tuple[str, ...]], met: str
) -> None:
    text = changes.pop("text", None)
    made = shown(some_facts(text, **changes))
    assert (made.steps[n - 1].state, made.steps[n - 1].small) == step
    assert made.steps[n - 1] == Step(step[0], view.IN_PLAIN_WORDS[n - 1], RECORDED[n - 1], step[1])
    assert made.met == met


def test_an_open_point_is_called_a_point_here_as_on_every_other_page() -> None:
    # The record's word is "objection". A critic met it on this page alone (2027-01-02).
    open_point = Condition(3, Stands.NOT_MET, ("C2: an open objection", "C3: refuted"))
    assert view.in_the_pages_words(open_point) == ("C2: a point is open", "C3: a point stands against it")
    other = Condition(2, Stands.NOT_MET, ("count: an open objection",))
    assert view.in_the_pages_words(other) == other.says  # only the condition on points is reworded


def test_while_the_yes_stands_the_card_says_so_and_offers_the_two_stops() -> None:
    card = shown(some_facts(hub=HUB_OFF)).yes
    assert card is not None
    assert (card.head, card.state, card.stopped, card.note, card.foot) == (
        "Your yes stands",
        "your yes stands",
        False,
        "",
        "",
    )
    assert card.about.startswith(
        "You said yes to this exact text on 2 Jan, 12:00, and the text has not changed since. It goes when "
        "the hub is back, after one fresh look at the question;"
    )
    assert [(one.value, one.label, one.on) for one in card.choices] == [
        ("stand", "My yes stands", True),
        ("take-back", "Take my yes back", False),
        ("hold", "Hold it: I have a question first", False),
    ]
    assert card.choices[0].effect == (
        "The text goes when the hub is back. This is how things are now, and pressing it undoes either "
        "choice below."
    )
    ready = shown().yes
    assert ready is not None and "It goes once every condition on this page is met" in ready.about


def test_what_the_yes_was_said_to_cover_is_told_with_it() -> None:
    yes = Yes(at=NOON, of=MARK, where="in the conversation", note="Your pause does not hold it.")
    card = shown(some_facts(a_text(yes=yes))).yes
    assert card is not None
    assert "Claude reports. Your pause does not hold it. The two choices that stop the post" in card.about


@pytest.mark.parametrize(
    ("what", "head", "on"),
    [
        (TAKE_BACK, "Your yes is taken back: nothing will be posted", [False, True, False]),
        (HOLD, "Your yes is on hold: nothing is posted until you say yes again", [False, False, True]),
    ],
)
def test_a_stop_in_force_heads_the_card_and_is_the_choice_that_is_on(
    what: str, head: str, on: list[bool]
) -> None:
    stop = a_stop(what).model_copy(update={"note": "Why 3 and not 4?"})
    card = shown(some_facts(held=stop)).yes
    assert card is not None
    assert (card.head, card.state, card.stopped, card.note) == (
        head,
        "in force since 2 Jan, 12:00",
        True,
        "Why 3 and not 4?",
    )
    assert [one.on for one in card.choices] == on
    assert card.choices[0].effect.endswith("Pressing it undoes the choice in force below.")
    assert "In force from the press" in card.foot and "“My yes stands” undoes it" in card.foot


def test_a_lifted_stop_says_that_the_yes_counts_from_the_owners_next_message() -> None:
    card = shown(some_facts(held=a_stop(lifted=True).model_copy(update={"note": "An old question."}))).yes
    assert card is not None
    assert card.head == "Your yes stands again: it counts from your next message to Claude"
    assert (card.state, card.stopped, card.note) == ("said on this page, 2 Jan, 12:01", False, "")
    assert [one.on for one in card.choices] == [True, False, False]
    assert "can never arrive while Claude works alone" in card.foot


@pytest.mark.parametrize(
    ("text", "words", "says"),
    [
        (a_text(yes=None), WORDS, "You have not said yes to this text. It goes nowhere until you do."),
        (a_text(), WORDS + " More.", "The text was changed after your yes, so that yes has ended."),
        (a_text(posted=Posted(at=NOON, id="f-1")), WORDS, "This text was posted."),
        (a_text(set_aside="replaced"), WORDS, "This text is set aside: replaced."),
    ],
)
def test_without_a_yes_for_this_exact_text_there_is_no_card_to_press(
    text: Any, words: str, says: str
) -> None:
    made = shown(some_facts(text, words=words))
    assert made.yes is None and made.no_yes.startswith(says)


def test_the_text_is_shown_line_by_line_with_how_each_is_known() -> None:
    made = shown()
    assert [(row.n, row.words, row.ends_part, row.goes_on) for row in made.lines] == [
        (1, "Gears of a widget. (Sizes are counted in parts.)", True, 0),
        (2, "1. The widget of size 3 has 3 gears. [computed]", False, 0),
        (3, "Every widget of size n has at most n gears. [argued]", True, 0),
        (4, "Not covered: widgets without parts.", False, 0),
    ]
    assert made.lines[0].hows == (HowKnown("", "", (Piece("definitions"),), ""),)
    assert made.lines[1].hows == (
        HowKnown(
            "",
            "computed, size 3",
            (Piece("C1", statement="The gear count", href="/openings/widgets/statements/C1"),),
            "Check count: the gears of the widget of size 3.",
        ),
    )
    # A sentence named by the record's number is said by the line it has on the page.
    assert made.lines[2].hows == (
        HowKnown(
            "",
            "argued",
            (
                Piece("C2", statement="The gear bound", href="/openings/widgets/statements/C2"),
                Piece(", steps 1 and 2"),
            ),
            "The proof in C2. Line 2 is its first case.",
        ),
    )
    assert made.lines_aside == "4 lines, in the order they are read"
    assert (made.whole, made.whole_aside) == (
        WORDS,
        f"{len(WORDS)} of 2,000 characters, as the hub would show it",
    )
    assert (made.name, made.mark, made.title, made.trouble) == ("answer", MARK, "The answer on gears", ())


def test_a_line_of_two_sentences_says_which_and_a_sentence_over_two_lines_is_said_once() -> None:
    lines = (
        Line(begins="Gears of a widget.", sentences=(0,)),
        Line(begins="1. The widget", sentences=(1, 2)),
        Line(begins="at most n gears", sentences=(2,)),
        Line(begins="Not covered:", sentences=(3,)),
    )
    made = shown(some_facts(a_text(lines=lines)))
    second, third = made.lines[1], made.lines[2]
    assert [how.lead for how in second.hows] == ["its first sentence:", "its second sentence:"]
    assert (third.words, third.hows, third.goes_on) == ("at most n gears. [argued]", (), 2)
    assert made.by_word == (
        ("computed: a script’s output", (2,)),
        ("argued: a proof by hand in numbered steps, no machine", (2, 3)),
        ("no claim: a definition, a pointer or a limit", (1, 4)),
    )


def test_the_weight_of_the_text_is_said_before_it_is_read() -> None:
    made = shown()
    assert made.hand == "1 of the 2 sentences that assert something are argued by hand only."
    assert (
        made.hand_more
        == "Another model read each argument and its points were tested; no machine has checked them."
    )
    assert made.by_word == (
        ("computed: a script’s output", (2,)),
        ("argued: a proof by hand in numbered steps, no machine", (3,)),
        ("no claim: a definition, a pointer or a limit", (1, 4)),
    )
    none_by_hand = shown(some_facts(a_text(lines=(), sentences=SENTENCES[:2])))
    assert none_by_hand.hand.startswith("0 of the 1") and none_by_hand.hand_more == ""


def test_each_point_is_its_first_sentence_with_the_rest_behind_it() -> None:
    made = shown()
    assert made.points == (
        PointRow(
            point=Brief("The bound is stated and not derived.", "It should say why."),
            verdict="",
            looks=(("asker", view.LOOKS["asker"]),),
            tested=Brief("C2's proof read again.", "It is two steps."),
            changed=Brief("The reason is in line 3."),
        ),
        PointRow(
            point=Brief("What a size is goes unsaid."),
            verdict="Stands for a stranger only",
            looks=(("reader", view.LOOKS["reader"]),),
            tested=Brief("Read against line 1."),
            changed=Brief("Nothing: line 1 says it."),
        ),
    )
    assert made.points_aside == (
        "2 looks by another model raised 2 points; 1 of the 2 tested were right; the other says “When "
        "tested” under it"
    )
    assert (
        shown(some_facts(a_text(points=()))).points_aside == "2 looks by another model; no point is recorded"
    )


def test_claudes_plain_words_are_marked_when_written_for_an_earlier_wording() -> None:
    made = shown()
    assert made.says == view.Said("A widget has no more gears than parts.", ("Part 1: a count.",), False)
    assert made.asks == view.Said("It asks how many gears a widget has.", (), False)
    anew = QUESTION + " And why?"
    asked_anew = view.waiting(text_now(some_facts(), anew), TITLES, mark_of(anew))
    assert asked_anew.asks == view.Said("It asks how many gears a widget has.", (), True)
    earlier = shown(some_facts(a_text(says=Reading(of="another wording", lead="Gears."))))
    assert earlier.says == view.Said("Gears.", (), True)
    assert shown(some_facts(a_text(says=None, answers=None))).says is None


def test_a_record_whose_lines_do_not_cut_the_text_says_so_on_the_page() -> None:
    made = shown(
        some_facts(
            a_text(WORDS.replace("Not covered:", "Left out:")),
            words=WORDS.replace("Not covered:", "Left out:"),
        )
    )
    assert made.trouble == ("line 4: its first words are not in the text after line 3",) and made.lines == ()
    assert shown(some_facts(words=None)).trouble == ("hand-in/answer/text.txt is not there, or is not text",)


def test_the_texts_of_an_opening_are_listed_with_the_one_on_its_way_first() -> None:
    going = now(some_facts(hub=HUB_OFF))
    first = now(some_facts(a_text(name="first", short="The first try", set_aside="not posted · replaced")))
    draft = now(some_facts(a_text(name="draft", short="", title="A draft", set_aside="never approved")))
    assert view.listing((draft, first, going), "answer") == (
        Listed("The answer", "text approved · waits for the hub", current=True, waits=True),
        Listed("The first try", "not posted · replaced"),
        Listed("A draft", "never approved"),
    )


@pytest.mark.parametrize(
    ("facts", "words", "waits"),
    [
        (some_facts(), "text approved · ready to go", True),
        (some_facts(hub=HUB_OFF), "text approved · waits for the hub", True),
        (some_facts(private=()), "text approved · not ready", True),
        (some_facts(a_text(yes=None)), "waits for your yes", False),
        (some_facts(words=WORDS + " More."), "changed since your yes · waits for a new yes", False),
        (some_facts(held=a_stop()), "your yes does not stand · not posted", False),
        (some_facts(held=a_stop(HOLD)), "your yes is on hold · not posted", False),
        (
            some_facts(held=a_stop(lifted=True)),
            "your yes stands again · counts from your next message to Claude",
            False,
        ),
        (some_facts(a_text(posted=Posted(at=NOON + timedelta(days=1), id="f-1"))), "posted 3 Jan", False),
        (some_facts(a_text(set_aside="never approved · on hold")), "never approved · on hold", False),
    ],
)
def test_how_a_text_stands_is_said_in_a_few_words(facts: Facts, words: str, waits: bool) -> None:
    assert (view.in_short(now(facts)), view.waits(now(facts))) == (words, waits)
    assert {how for how in How} == set(How)  # every way a text can stand has its words above


def test_a_stop_pressed_on_the_page_is_a_stop_on_a_post_under_the_texts_name() -> None:
    press = view.stop_press(now(), HOLD, "  Why 3?\n")
    assert press == desk.Press(
        kind=desk.Kind.STOP,
        about=desk.Named(id="text:tasks/widgets/answer", words="The answer on gears"),
        what=desk.Named(id="hold", words="Hold it: I have a question first"),
        note="Why 3?",
        guards=desk.Guarded.POST,
    )
    assert view.stop_press(now(), TAKE_BACK, "").what == desk.Named(id="take-back", words="Take my yes back")
    assert Choice("stand", "My yes stands", "…").on is False


def test_statement_numbers_stand_apart_in_running_words_and_sentences_are_said_as_lines() -> None:
    titles = {"S1": "One", "S12": "Twelve", "W-1": "A worked case"}
    assert view.pieces("S1 (a), and S12; W-1, not S99, XS1 or W-12", titles) == (
        Piece("S1", statement="One"),
        Piece(" (a), and "),
        Piece("S12", statement="Twelve"),
        Piece("; "),
        Piece("W-1", statement="A worked case"),
        Piece(", not S99, XS1 or W-12"),
    )
    assert view.pieces("no statements here", {}) == (Piece("no statements here"),)
    # With the opening named, a statement's number leads to the statement's own page.
    assert view.pieces("S1 and more", titles, "gears") == (
        Piece("S1", statement="One", href="/openings/gears/statements/S1"),
        Piece(" and more"),
    )
    where = {1: [2], 4: [5, 7], 6: [8]}
    assert view.in_lines("Sentence 1, sentences 4 and 6, sentences 1 to 6.", where) == (
        "Line 2, lines 5 and 8, lines 2 to 8."
    )
