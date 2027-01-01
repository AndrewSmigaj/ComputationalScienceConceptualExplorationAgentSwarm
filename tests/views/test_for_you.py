"""Guards: what For you shows of a question and of the owner's desk, and what a press on a card keeps."""

from __future__ import annotations

from suite.domain import waiting
from suite.domain.desk import Kind, Named, Press
from suite.views import for_you as view
from suite.views import notes
from tests.support import ADesk, a_press
from tests.waiting import HELPER, LOOK, an_ask, some_questions

ASK = an_ask()
BLUE, RED = ASK.options
NOT_NOW, ONE_LOOK = LOOK.options
THE_POST = Named(id="text:tasks/widgets/answer", words="the post of “The answer on gears”")


def a_note(words: str = "Why not green?") -> Press:
    return notes.press(waiting.on_the_desk(ASK), words)


def ids(has: view.Held) -> list[str]:
    """The numbers of what a question holds: the choice not sent, the note alone, the choice that was sent."""
    return [one.entry.id if one else "" for one in (has.unsent, has.note, has.standing)]


# ---------- what a question holds ----------


def test_a_question_holds_the_choice_not_sent_and_the_one_that_was() -> None:
    desk = ADesk()
    assert view.held(ASK, desk.shown) == view.Held()
    sent = desk.keep(waiting.answer(ASK, BLUE))
    desk.send()
    kept = desk.keep(waiting.answer(ASK, RED))
    desk.keep(waiting.answer(LOOK, NOT_NOW))  # another question's
    desk.keep(notes.press(notes.of_page("key", "Marks and words"), "Elsewhere."))
    assert ids(view.held(ASK, desk.shown)) == [kept.id, "", sent.id]
    desk.send()  # the new choice takes the earlier one's place
    assert ids(view.held(ASK, desk.shown)) == ["", "", kept.id]


def test_a_choice_taken_back_after_claude_read_it_no_longer_stands() -> None:
    desk = ADesk()
    sent = desk.keep(waiting.answer(ASK, BLUE))
    desk.send()
    desk.read()
    desk.take_back(sent.id)
    assert ids(view.held(ASK, desk.shown)) == ["", "", ""]
    assert view.open_counts(some_questions(), desk.shown) == (1, 1)


# ---------- what a press on a card keeps ----------


def test_a_choice_is_kept_as_the_answer_with_the_note_beside_it() -> None:
    assert view.pressed(ASK, view.Held(), "red", "  Not blue.  ") == (
        (),
        waiting.answer(ASK, RED, "Not blue."),
    )


def test_keep_note_without_a_choice_keeps_a_note_alone_and_an_empty_one_nothing() -> None:
    assert view.pressed(ASK, view.Held(), "", "Why not green?") == ((), a_note())
    assert view.pressed(ASK, view.Held(), "", "  \n ") == ((), None)


def test_a_note_alone_gives_way_to_whatever_is_pressed_next() -> None:
    desk = ADesk()
    note = desk.keep(a_note())
    has = view.held(ASK, desk.shown)
    assert ids(has) == ["", note.id, ""]
    assert view.pressed(ASK, has, "blue", "Why not green?") == (
        (note.id,),
        waiting.answer(ASK, BLUE, "Why not green?"),
    )
    assert view.pressed(ASK, has, "", "Or yellow?") == ((note.id,), a_note("Or yellow?"))
    assert view.pressed(ASK, has, "", "") == ((note.id,), None)  # the field was emptied: the note goes


def test_keep_note_goes_with_the_choice_that_stands() -> None:
    desk = ADesk()
    desk.keep(waiting.answer(ASK, RED, "First."))
    kept = view.held(ASK, desk.shown)
    assert view.pressed(ASK, kept, "", "Second.") == ((), waiting.answer(ASK, RED, "Second."))
    desk.send()
    sent = view.held(ASK, desk.shown)
    assert view.pressed(ASK, sent, "", "Third.") == ((), waiting.answer(ASK, RED, "Third."))


def test_pressing_exactly_what_was_sent_keeps_nothing_new_and_drops_a_change_not_sent() -> None:
    desk = ADesk()
    desk.keep(waiting.answer(ASK, RED, "First."))
    desk.send()
    sent = view.held(ASK, desk.shown)
    assert view.pressed(ASK, sent, "", "First.") == ((), None)
    assert view.pressed(ASK, sent, "red", " First. ") == ((), None)
    change = desk.keep(waiting.answer(ASK, BLUE, "First."))
    changed = view.held(ASK, desk.shown)
    assert view.pressed(ASK, changed, "red", "First.") == ((change.id,), None)  # back to what was sent
    assert view.pressed(ASK, changed, "", "First.") == ((), waiting.answer(ASK, BLUE, "First."))


def test_a_choice_the_question_no_longer_has_carries_no_note() -> None:
    desk = ADesk()
    desk.keep(waiting.answer(ASK, RED))
    fewer = an_ask(options=(BLUE, BLUE.model_copy(update={"id": "green", "label": "Green"})))
    has = view.held(fewer, desk.shown)
    assert view.pressed(fewer, has, "", "Where did red go?") == ((), a_note("Where did red go?"))


# ---------- the card ----------


def test_a_question_nobody_has_answered_shows_its_choices_and_claudes_pick() -> None:
    card = view.card(ASK, ())
    assert (card.id, card.topic, card.now, card.question) == ("colour", "The widget", True, ASK.question)
    assert card.choices == (
        view.Choice(
            value="blue", label="Blue", effect=BLUE.effect, pick=True, why="Blue hides the scratches."
        ),
        view.Choice(value="red", label="Red", effect=RED.effect),
    )
    assert (card.would_pick, card.chose, card.state) == ("Blue", "", view.NOT_ANSWERED)
    assert (card.answered, card.unsent, card.note, card.foot, card.reply) == (False, False, "", "", "")
    assert card.more == ("D7",)


def test_a_choice_that_is_a_yes_to_one_of_the_three_says_from_when_it_counts() -> None:
    quiet, yes = view.card(LOOK, ()).choices
    assert quiet.guarded == ""
    assert yes.guarded == (
        "A yes to a question to another model counts only once you have written to Claude in the "
        "conversation after sending it, so it can never arrive while Claude works alone."
    )


def test_a_card_follows_the_owners_answer_from_the_press_to_claudes_reply() -> None:
    desk = ADesk()
    answer = desk.keep(waiting.answer(ASK, RED, "Not blue."))  # 12:01
    card = view.card(ASK, desk.shown)
    assert [one.on for one in card.choices] == [False, True]
    assert (card.state, card.chose, card.note) == (view.ANSWERED_NOT_SENT, "Red", "Not blue.")
    assert (card.answered, card.unsent, card.foot) == (True, True, view.KEPT_NOT_SENT)
    desk.send()  # 12:02
    card = view.card(ASK, desk.shown)
    assert (card.state, card.answered, card.unsent) == ("sent 2 Jan, 12:02", True, False)
    assert card.foot == "Sent 2 Jan, 12:02. To change it, press another choice and send again."
    assert card.note == "Not blue."  # the field holds the note as it stands
    desk.read()  # 12:03
    desk.answer(answer.id, "Red it is.")  # 12:04
    card = view.card(ASK, desk.shown)
    assert (card.state, card.reply) == ("answered 2 Jan, 12:04", "Red it is.")
    # A change of mind is shown as the choice; Claude's reply was to the earlier one, and is not shown on it.
    desk.keep(waiting.answer(ASK, BLUE))
    card = view.card(ASK, desk.shown)
    assert [one.on for one in card.choices] == [True, False]
    assert (card.state, card.chose, card.reply, card.note) == (view.ANSWERED_NOT_SENT, "Blue", "", "")


def test_a_note_alone_leaves_the_question_unanswered() -> None:
    desk = ADesk()
    desk.keep(a_note())
    card = view.card(ASK, desk.shown)
    assert (card.state, card.answered, card.unsent, card.note) == (
        view.NOTE_ONLY,
        False,
        True,
        "Why not green?",
    )
    assert card.foot == view.KEPT_NOT_SENT and not any(one.on for one in card.choices)


def test_a_sent_yes_to_one_of_the_three_waits_on_its_card_for_the_owners_message() -> None:
    desk = ADesk()
    desk.keep(waiting.answer(LOOK, ONE_LOOK))
    desk.send()  # 12:02
    assert view.card(LOOK, desk.shown).state == "sent 2 Jan, 12:02 · counts from your next message to Claude"
    desk.writes()
    assert view.card(LOOK, desk.shown).state == "sent 2 Jan, 12:02"


# ---------- how much waits, and what one press would answer ----------


def test_a_question_waits_until_a_choice_of_the_owners_is_sent() -> None:
    record = some_questions(ASK, LOOK, HELPER)
    desk = ADesk()
    assert view.open_counts(record, desk.shown) == (1, 2)
    desk.keep(waiting.answer(ASK, RED))
    desk.keep(notes.press(waiting.on_the_desk(LOOK), "Later."))
    assert view.open_counts(record, desk.shown) == (1, 2)  # kept is not sent
    desk.send()
    assert view.open_counts(record, desk.shown) == (0, 2)  # and a note alone is no answer


def test_one_press_takes_claudes_pick_only_where_the_owner_has_no_choice() -> None:
    record = some_questions(ASK, LOOK, HELPER)
    desk = ADesk()
    # Claude's pick on the helper is a yes to an agent: such a yes is given one at a time, never in a sweep.
    assert view.rest(record, desk.shown) == ((ASK, LOOK), 1)
    desk.keep(waiting.answer(ASK, RED))
    desk.keep(notes.press(waiting.on_the_desk(LOOK), "Later."))  # a note alone is no choice
    assert view.rest(record, desk.shown) == ((LOOK,), 1)
    desk.send()
    desk.keep(waiting.answer(HELPER, HELPER.options[1]))
    assert view.rest(record, desk.shown) == ((LOOK,), 0)


# ---------- the whole page ----------


def test_the_page_lists_what_is_kept_with_where_each_was_left() -> None:
    desk = ADesk()
    answer = desk.keep(waiting.answer(LOOK, ONE_LOOK, "Two lines, please."))
    note = desk.keep(notes.press(notes.of_line("widgets", "answer", "The answer on gears", 4), "Plainer."))
    page = view.for_you(some_questions(), desk.shown, ())
    assert page.mine == (
        view.Mine(
            id=answer.id,
            head=LOOK.question,
            choice="Yes, one look",
            note="Two lines, please.",
            guarded=view.GUARDED_KEPT.format(what="a question to another model"),
        ),
        view.Mine(id=note.id, head="Note on “The answer on gears”, line 4", note="Plainer.", is_note=True),
    )
    assert (page.unsent, page.rest, page.left_out, page.sent) == (2, 1, 0, ())
    assert [card.id for card in page.now] == ["colour"] and [card.id for card in page.later] == ["look"]
    assert (page.desk, page.trouble) == (True, "")


def test_what_claude_decided_and_what_comes_later_are_shown_with_a_place_for_a_note() -> None:
    desk = ADesk()
    record = some_questions()
    place = view.decided_place(record.decided[0])
    assert place == Named(id="decided:rounded", words="Claude decided: Gear counts are rounded down.")
    note = desk.keep(notes.press(place, "Why down?"))
    page = view.for_you(record, desk.shown, ())
    (row,) = page.decided
    assert (row.id, row.what, row.why) == (
        "rounded",
        "Gear counts are rounded down.",
        "A widget has no half gear.",
    )
    assert (row.place.id, row.place.label) == ("decided:rounded", "✎ Disagree, or add a note")
    assert row.place.kept == (notes.KeptNote(id=note.id, words="Why down?", state="not sent", unsent=True),)
    assert page.parked == (
        view.LaterRow(
            what="Which tasks come next", when="when the pause ends", so_far="Nothing is taken meanwhile."
        ),
    )


def test_what_was_sent_is_listed_newest_first_with_how_each_stands() -> None:
    desk = ADesk()
    answer = desk.keep(waiting.answer(ASK, RED, "Not blue."))  # d-1
    yes = desk.keep(waiting.answer(LOOK, ONE_LOOK))  # d-2
    desk.send()  # 12:03
    desk.read()  # 12:04
    desk.answer(answer.id, "Red it is.")  # 12:05
    note = desk.keep(notes.press(notes.of_page("key", "Marks and words"), "Plainer."))  # d-3
    desk.send()  # 12:07
    page = view.for_you(some_questions(), desk.shown, ())
    assert page.sent == (
        view.Sent(
            id=note.id,
            head="Note on The page “Marks and words”",
            what="",
            note="Plainer.",
            mark="sent",
            state="sent 2 Jan, 12:07",
            sub="sent 2 Jan, 12:07",
            can_take_back=True,
        ),
        view.Sent(
            id=yes.id,
            head=LOOK.question,
            what="→ Yes, one look",
            note="",
            mark="picked",
            state="read by Claude 2 Jan, 12:04 · counts from your next message to Claude",
            sub="sent 2 Jan, 12:03",
            can_take_back=True,
        ),
        view.Sent(
            id=answer.id,
            head=ASK.question,
            what="→ Red",
            note="Not blue.",
            mark="answered",
            state="answered 2 Jan, 12:05",
            sub="sent 2 Jan, 12:03",
            reply="Red it is.",
            can_take_back=False,  # Claude has answered it
        ),
    )
    assert (page.mine, page.unsent) == ((), 0)


def test_a_stop_is_listed_at_once_and_is_changed_on_its_own_page() -> None:
    desk = ADesk()
    stop = desk.keep(
        a_press(Kind.STOP, about=THE_POST, what=Named(id="hold", words="Hold it: I have a question first"))
    )  # 12:01
    (row,) = view.for_you(some_questions(), desk.shown, ()).sent
    assert (row.head, row.what) == (
        "Hold it: I have a question first",
        "on the post of “The answer on gears”",
    )
    assert (row.mark, row.state, row.sub) == ("stop", "in force since 2 Jan, 12:01", "pressed 2 Jan, 12:01")
    assert (row.can_take_back, row.href) == (False, "/openings/widgets/text#your-word")
    desk.take_back(stop.id)  # 12:02: lifting a stop on a post is a yes to the post
    (row,) = view.for_you(some_questions(), desk.shown, ()).sent
    assert (row.mark, row.state) == ("waits", "lifted 2 Jan, 12:02 · counts from your next message to Claude")
    desk.writes()
    (row,) = view.for_you(some_questions(), desk.shown, ()).sent
    assert (row.mark, row.state) == ("back", "lifted 2 Jan, 12:02")


def test_the_page_says_when_it_has_no_desk_or_cannot_read_its_questions() -> None:
    bare = view.for_you(waiting.NOTHING, (), (), with_desk=False, trouble="desk/questions.json: not JSON")
    assert (bare.desk, bare.trouble, bare.now, bare.later) == (False, "desk/questions.json: not JSON", (), ())
    assert (bare.unsent, bare.rest, bare.left_out) == (0, 0, 0)
