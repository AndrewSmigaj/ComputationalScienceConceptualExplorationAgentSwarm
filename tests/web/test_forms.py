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
