"""The forms of the pages, read: what one press may carry, and nothing else.

A form reaches a page only after the guard has let it through (suite.web.security): it came from a page of
this program, as a plain form, with the token of this run. Here its fields are read by the same rule the
guard read the token by, and a form that is not what the page sent is refused."""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from urllib.parse import parse_qs

from suite.web.security import TOKEN

NOT_THIS_FORM = "This is not the form this page sends. Nothing was changed."


class NotAForm(Exception):
    """A form that is not what a page of this program sends. The message says so in the page's words."""


def _held(body: bytes) -> dict[str, list[str]]:
    """Every field of a form with the values it was given, without the token of this run."""
    try:
        held = parse_qs(body.decode("utf-8"), keep_blank_values=True, strict_parsing=True, errors="strict")
    except ValueError:
        raise NotAForm(NOT_THIS_FORM) from None
    held.pop(TOKEN, None)
    return held


def fields(body: bytes, needed: frozenset[str], may: frozenset[str] = frozenset()) -> dict[str, str]:
    """What a form holds: each field it needs and each it may carry, once, as text. A field given twice,
    one the page does not send, a missing one, or bytes that are no text refuse the form."""
    held = _held(body)
    names = set(held)
    if not needed <= names <= needed | may or any(len(values) != 1 for values in held.values()):
        raise NotAForm(NOT_THIS_FORM)
    return {name: values[0] for name, values in held.items()}


@dataclass(frozen=True)
class YesPress:
    """The owner's word on a text, as the Text page sends it."""

    text: str  # the text's name
    mark: str  # what stands for the exact text the page showed
    choice: str
    note: str


def _note(held: dict[str, str]) -> str:
    # A browser sends a text field's line ends as two signs; a note keeps one.
    return held.get("note", "").replace("\r\n", "\n")


def yes_press(body: bytes) -> YesPress:
    held = fields(body, frozenset({"text", "mark", "choice"}), frozenset({"note"}))
    return YesPress(text=held["text"], mark=held["mark"], choice=held["choice"], note=_note(held))


KEEP_NOTE = "note"  # what the press that keeps a question's note as it is sends


@dataclass(frozen=True)
class AnswerPress:
    """A press on a question's card, as For you sends it."""

    question: str
    choice: str  # the choice pressed; empty when the press keeps the note as it is
    note: str


def answer_press(body: bytes) -> AnswerPress:
    """One of the card's two kinds of press: a choice, or "Keep note". A form that carries both, or
    neither, is not what the page sends."""
    held = fields(body, frozenset({"question"}), frozenset({"choice", "keep", "note"}))
    one_kind = ("choice" in held) != ("keep" in held)
    if not one_kind or held.get("keep", KEEP_NOTE) != KEEP_NOTE or held.get("choice") == "":
        raise NotAForm(NOT_THIS_FORM)
    return AnswerPress(question=held["question"], choice=held.get("choice", ""), note=_note(held))


@dataclass(frozen=True)
class NotePress:
    """A note left at a place, as every page sends it."""

    place: str
    note: str


def note_press(body: bytes) -> NotePress:
    held = fields(body, frozenset({"place", "note"}))
    return NotePress(place=held["place"], note=_note(held))


TO_PLACE = "place"  # a taking back that leads to the place the note was left at


@dataclass(frozen=True)
class TakeBackPress:
    entry: str
    to_place: bool


def take_back_press(body: bytes) -> TakeBackPress:
    held = fields(body, frozenset({"entry"}), frozenset({"back"}))
    if held.get("back", TO_PLACE) != TO_PLACE:
        raise NotAForm(NOT_THIS_FORM)
    return TakeBackPress(entry=held["entry"], to_place="back" in held)


@dataclass(frozen=True)
class RequestPress:
    """A press that asks Claude for something a page offers."""

    about: str  # the thing it is asked of, by its name on the desk
    what: str  # what is asked


def request_press(body: bytes) -> RequestPress:
    held = fields(body, frozenset({"about", "what"}))
    return RequestPress(about=held["about"], what=held["what"])


@dataclass(frozen=True)
class Filter:
    """What narrows the list of statements, as its page's own form sends it in the address."""

    trusted: str = ""
    idea: str = ""
    search: str = ""


FILTER_MOST = 200  # the most characters a search holds; more is cut


def statements_filter(query: str) -> Filter:
    """A filter read from an address. It changes nothing and names no record, so one that is not what the
    page sends is not refused: what it does not understand lets everything through."""
    try:
        held = parse_qs(query, keep_blank_values=True, errors="strict")
    except ValueError:
        return Filter()

    def one(name: str) -> str:
        return held.get(name, [""])[0][:FILTER_MOST]

    return Filter(trusted=one("trusted"), idea=one("idea"), search=one("q"))


@dataclass(frozen=True)
class StopPress:
    """A press that stops something, with the owner's reason, or lifts their stop on it."""

    about: str
    reason: str = ""
    what: str = ""  # which of a thing's stops it is, where it has more than one


def stop_press(body: bytes) -> StopPress:
    held = fields(body, frozenset({"about"}), frozenset({"note", "what"}))
    return StopPress(about=held["about"], reason=_note(held), what=held.get("what", ""))


def lift_press(body: bytes) -> StopPress:
    return StopPress(about=fields(body, frozenset({"about"}))["about"])


@dataclass(frozen=True)
class IdeasAsked:
    """What the Ideas page is asked to show, as its address says it: which view, what narrows it, and how
    many rows of each long list."""

    view: str = ""
    start: str = ""
    domain: str = ""
    technique: str = ""
    stage: str = ""
    search: str = ""
    shown: Mapping[str, int] = field(default_factory=dict)


_A_LONG_LIST = re.compile(r"below|aside\d{1,3}")
_A_COUNT = re.compile(r"[0-9]{1,5}")


def ideas_asked(query: str) -> IdeasAsked:
    """What the Ideas page is asked to show, read from its address. Like every filter it changes nothing
    and names no record, so what it does not understand lets everything through."""
    try:
        held = parse_qs(query, keep_blank_values=True, errors="strict")
    except ValueError:
        return IdeasAsked()

    def one(name: str) -> str:
        return held.get(name, [""])[0][:FILTER_MOST]

    shown = {
        name: int(values[0])
        for name, values in held.items()
        if _A_LONG_LIST.fullmatch(name) and _A_COUNT.fullmatch(values[0])
    }
    return IdeasAsked(
        view=one("view"),
        start=one("start"),
        domain=one("domain"),
        technique=one("technique"),
        stage=one("stage"),
        search=one("q"),
        shown=shown,
    )


@dataclass(frozen=True)
class StepAsked:
    """A step of the search as far as it is built: where it starts, its techniques in the order they
    were pressed, and the domains of its frame collision."""

    start: str = ""
    chain: tuple[str, ...] = ()
    domains: tuple[str, ...] = ()


STEP_PARTS_MOST = 40  # the most techniques, or domains, one step is read with; more is cut


def _step(held: Mapping[str, list[str]]) -> StepAsked:
    def some(name: str) -> tuple[str, ...]:
        return tuple(value[:FILTER_MOST] for value in held.get(name, [])[:STEP_PARTS_MOST])

    return StepAsked(
        start=held.get("start", [""])[0][:FILTER_MOST], chain=some("technique"), domains=some("domain")
    )


def step_asked(query: str) -> StepAsked:
    """The step the Exploration page's address says is being built. Like a filter it changes nothing,
    so what it does not understand is left out and not refused."""
    try:
        return _step(parse_qs(query, keep_blank_values=True, errors="strict"))
    except ValueError:
        return StepAsked()


@dataclass(frozen=True)
class StepPress:
    """A press that adds a built step to the steps of the owner's choice."""

    opening: str
    step: StepAsked


def step_press(body: bytes) -> StepPress:
    """The one form of the pages whose fields repeat: a step names each of its techniques and domains
    in a field of its own. The opening and the start are given once."""
    held = _held(body)
    once = {"opening", "start"}
    if not {"opening"} <= set(held) <= once | {"technique", "domain"}:
        raise NotAForm(NOT_THIS_FORM)
    if any(len(held[name]) != 1 for name in once & set(held)):
        raise NotAForm(NOT_THIS_FORM)
    if any(len(held.get(name, [])) > STEP_PARTS_MOST for name in ("technique", "domain")):
        raise NotAForm(NOT_THIS_FORM)
    return StepPress(opening=held["opening"][0], step=_step(held))


@dataclass(frozen=True)
class StepOutPress:
    """A press that takes one of the steps of the owner's choice out again, by its line."""

    opening: str
    line: str


def step_out_press(body: bytes) -> StepOutPress:
    held = fields(body, frozenset({"opening", "line"}))
    return StepOutPress(opening=held["opening"], line=held["line"])


def bare_press(body: bytes) -> None:
    """A press that carries nothing but the token of this run: Send, Claude's pick for the rest, Clear."""
    fields(body, frozenset())
