"""Guards: the forms of the pages, read. Only the fields a page sends, each once, as text."""

from __future__ import annotations

from urllib.parse import urlencode

import pytest

from suite.web import forms
from suite.web.forms import NotAForm, YesPress

NEEDED, MAY = frozenset({"text", "choice"}), frozenset({"note"})


def body(*fields: tuple[str, str]) -> bytes:
    return urlencode(fields).encode()


def test_a_form_is_read_as_its_fields_and_the_token_is_not_one_of_them() -> None:
    sent = body(("token", "t"), ("text", "answer"), ("choice", "hold"), ("note", "Why 3? & why not 4 = ?"))
    assert forms.fields(sent, NEEDED, MAY) == {
        "text": "answer",
        "choice": "hold",
        "note": "Why 3? & why not 4 = ?",
    }
    assert forms.fields(body(("text", "a"), ("choice", "")), NEEDED, MAY) == {"text": "a", "choice": ""}


@pytest.mark.parametrize(
    "sent",
    [
        body(("text", "answer")),  # a needed field is missing
        body(("text", "a"), ("choice", "hold"), ("choice", "stand")),  # said twice: which one?
        body(("text", "a"), ("choice", "hold"), ("post", "now")),  # a field the page does not send
        b"text=a&choice=%FF",  # bytes that are no text
        b"text=a&choice",  # not a form
        b"",
    ],
)
def test_a_form_that_is_not_what_the_page_sends_is_refused(sent: bytes) -> None:
    with pytest.raises(NotAForm, match="not the form this page sends"):
        forms.fields(sent, NEEDED, MAY)


def test_the_owners_word_on_a_text_is_read_with_its_note_as_they_wrote_it() -> None:
    sent = body(
        ("token", "t"), ("text", "answer"), ("mark", "m"), ("choice", "hold"), ("note", "One.\r\nTwo.")
    )
    assert forms.yes_press(sent) == YesPress(text="answer", mark="m", choice="hold", note="One.\nTwo.")
    assert forms.yes_press(body(("text", "answer"), ("mark", "m"), ("choice", "stand"))).note == ""
    with pytest.raises(NotAForm):
        forms.yes_press(body(("text", "answer"), ("choice", "stand")))


def test_a_press_on_a_questions_card_is_a_choice_or_keep_note_never_both() -> None:
    chosen = forms.answer_press(
        body(("token", "t"), ("question", "colour"), ("choice", "red"), ("note", "A\r\nB"))
    )
    assert chosen == forms.AnswerPress(question="colour", choice="red", note="A\nB")
    noted = forms.answer_press(body(("question", "colour"), ("keep", "note"), ("note", "")))
    assert noted == forms.AnswerPress(question="colour", choice="", note="")
    for sent in (
        body(("question", "colour"), ("note", "A note.")),  # neither
        body(("question", "colour"), ("choice", "red"), ("keep", "note")),  # both
        body(("question", "colour"), ("choice", "")),  # a choice that names nothing
        body(("question", "colour"), ("keep", "all")),
        body(("choice", "red")),
        body(("question", "colour"), ("choice", "red"), ("guards", "")),  # a field the page does not send
    ):
        with pytest.raises(NotAForm):
            forms.answer_press(sent)


def test_a_note_names_its_place_and_a_taking_back_its_entry() -> None:
    assert forms.note_press(body(("place", "page:key"), ("note", "Plainer."))) == forms.NotePress(
        place="page:key", note="Plainer."
    )
    assert forms.take_back_press(body(("entry", "d-3"))) == forms.TakeBackPress(entry="d-3", to_place=False)
    assert forms.take_back_press(body(("entry", "d-3"), ("back", "place"))).to_place
    for read, sent in (
        (forms.note_press, body(("place", "page:key"))),  # a note needs its words
        (forms.note_press, body(("place", "page:key"), ("note", "x"), ("back", "/elsewhere"))),
        (forms.take_back_press, body(("entry", "d-3"), ("back", "https://elsewhere.example/"))),
        (forms.take_back_press, body(("back", "place"))),
    ):
        with pytest.raises(NotAForm):
            read(sent)


def test_send_picks_and_clear_carry_nothing_but_the_token() -> None:
    forms.bare_press(body(("token", "t")))
    forms.bare_press(b"")
    with pytest.raises(NotAForm):
        forms.bare_press(body(("token", "t"), ("entry", "d-1")))


def test_a_request_names_what_it_is_asked_of_and_what_is_asked() -> None:
    press = forms.request_press(body(("token", "t"), ("about", "checks:widgets"), ("what", "run-all")))
    assert (press.about, press.what) == ("checks:widgets", "run-all")
    for sent in (
        body(("about", "checks:widgets")),
        body(("what", "run-all")),
        body(("about", "a"), ("what", "b"), ("note", "and a note")),
        body(("about", "a"), ("about", "b"), ("what", "c")),
    ):
        with pytest.raises(NotAForm):
            forms.request_press(sent)


@pytest.mark.parametrize(
    ("query", "read"),
    [
        ("", ("", "", "")),
        ("trusted=by+hand&idea=I-2&q=gears+of+a+widget", ("by hand", "I-2", "gears of a widget")),
        ("trusted=&idea=&q=", ("", "", "")),
        ("q=first&q=second&other=1", ("", "", "first")),  # nothing is refused: the page only reads
        ("q=" + "x" * 500, ("", "", "x" * 200)),
        ("q=%ff", ("", "", "")),  # bytes that are no text
    ],
)
def test_the_filter_of_the_statements_is_read_from_the_address_and_never_refused(
    query: str, read: tuple[str, str, str]
) -> None:
    narrowed = forms.statements_filter(query)
    assert (narrowed.trusted, narrowed.idea, narrowed.search) == read


def test_a_stop_names_what_it_stops_with_the_owners_reason_and_a_lift_names_it_alone() -> None:
    stop = forms.stop_press(body(("token", "t"), ("about", "idea:widgets/I-3"), ("note", " Not now. ")))
    assert (stop.about, stop.reason) == ("idea:widgets/I-3", " Not now. ")
    assert forms.stop_press(body(("about", "idea:widgets/I-3"))).reason == ""
    assert forms.lift_press(body(("token", "t"), ("about", "idea:widgets/I-3"))).about == "idea:widgets/I-3"
    for read, sent in (
        (forms.stop_press, body(("note", "a reason and nothing it is about"))),
        (forms.stop_press, body(("about", "a"), ("what", "stop"))),
        (forms.stop_press, body(("about", "a"), ("about", "b"))),
        (forms.lift_press, body(("about", "a"), ("note", "a lift takes no note"))),
        (forms.lift_press, body(("entry", "e-1"))),
    ):
        with pytest.raises(NotAForm):
            read(sent)


@pytest.mark.parametrize(
    ("query", "read"),
    [
        ("", ("", "", "", "", {})),
        ("view=map", ("map", "", "", "", {})),
        ("domain=weather&stage=in+a+text&q=two+gears", ("", "weather", "in a text", "two gears", {})),
        ("below=50&aside0=75&aside12=25", ("", "", "", "", {"below": 50, "aside0": 75, "aside12": 25})),
        # What is no count of a long list is left out, and nothing is refused: the page only reads.
        ("below=many&aside=50&above=50&aside1=-5&aside2=5e3&aside3=²", ("", "", "", "", {})),
        ("below=999999&aside1=99999", ("", "", "", "", {"aside1": 99999})),
        ("view=map&view=attempts&other=1", ("map", "", "", "", {})),
        ("q=" + "x" * 500, ("", "", "", "x" * 200, {})),
        ("q=%ff", ("", "", "", "", {})),  # bytes that are no text
    ],
)
def test_what_the_ideas_page_is_asked_to_show_is_read_from_the_address_and_never_refused(
    query: str, read: tuple[str, str, str, str, dict[str, int]]
) -> None:
    asked = forms.ideas_asked(query)
    assert (asked.view, asked.domain, asked.stage, asked.search, dict(asked.shown)) == read
