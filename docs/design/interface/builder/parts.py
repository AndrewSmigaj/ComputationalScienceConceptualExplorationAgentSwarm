"""The pieces every sketch is made of: marks, tables, cards, drawn controls, and the frame round a page.

The rules the marks keep: a trust colour is used for trust and nothing else; anything that waits or is blocked has
a dashed outline and no colour; a domain is an ink tag (our earlier work, which is no domain, a hollow one); words from the hub, and a reading of Claude's, each have
their own mark; a hatched tag is the sketch speaking (EXAMPLE, REPLAY) and is not part of the product.
"""

from __future__ import annotations

import html
import json
import re
from collections.abc import Callable, Iterable
from dataclasses import dataclass

from data import (
    DEAD_END,
    EARLIER,
    MONTHS,
    NAMES,
    STAGES,
    TRUST_WORDS,
    Records,
    Row,
    domain_keys,
    model_of,
    plain,
    source,
)

SKETCHED_IDEA = "R-6"
SKETCHED_CLAIM = "S1"
SKETCHED_DECISION = "D24"
VERSION = 7
AS_OF = "31 Dec 2026"
TRUST_CSS = {"checked": "checked", "partly checked": "partly", "by hand": "hand", "cited": "cited", "idea only": "idea"}
OPENING_TITLE = "How slowly can a monotone formula shrink under random restrictions?"
NEW_QUESTION = "002a3b14235f"
# What the example opening is called. An opening has no title on its first day; Claude gives it a working one
# from the words of the hub's question, and the owner can rename it.
NEW_TITLE = "Biased restrictions on Read-2 2-DNFs on cycles"
# The looks another model can take, and what each is shown.
LOOKS = {
    "attack": "one statement with its proof: argue against it, step by step",
    "scope": "a statement beside what its evidence covers: does it say more?",
    "reader": "the text alone: what would a reader take it to claim?",
    "asker": "the text beside the hub's question, word for word: what is missing?",
    "blind forecast": "the question only: the model works out its own answer",
}
# The stages of an opening, in one list for every page that names them.
OPENING_STAGES = ("Chosen", "Read", "Explored", "Ideas ranked", "Checked", "Looked at", "Text", "On the hub")
# How far a statement is trusted: what holds a statement that carries the word, and what a sentence resting on it may say.
TRUST_KEY = {
    "checked": ("a machine covers every part: a Lean file compiles, or a script's output settles it", "proved (Lean) or computed (script)"),
    "partly checked": ("a machine covers a part; the rest is a proof by hand", "proved or computed for that part, argued for the rest"),
    "by hand": ("a proof in numbered steps; no machine", "argued"),
    "cited": ("an opened source says it, and the passage is kept", "cited"),
    "idea only": ("nothing holds it yet", "nothing: the sentence is left out, or says “not checked”"),
}
# The first words of Claude's recorded answer to a point that was right: the statement was reworded because of it.
POINT_STOOD = "It stood against the earlier wording"


def e(value: object) -> str:
    return html.escape(str(value), quote=True)


def cut(text: str, width: int) -> str:
    flat = " ".join(str(text).split())
    return flat if len(flat) <= width else flat[: width - 1].rstrip(" ,;:") + "…"


def count(number: int) -> str:
    return f"{number:,}"


def first_and_rest(text: str) -> tuple[str, str]:
    """A record's entry as its first sentence, whole, and what follows it."""
    parts = re.split(r"(?<=[^A-Z0-9])\. ", plain(text), maxsplit=1)
    return parts[0].rstrip(".") + ".", parts[1] if len(parts) > 1 else ""


def first_sentence(text: str) -> str:
    """The first sentence of a record's entry, whole."""
    return first_and_rest(text)[0]


def brief(text: str, label: str = "more") -> str:
    """A record's entry as its first sentence, with what follows one press away. What opens never repeats the first sentence."""
    first, rest = first_and_rest(text)
    if not rest:
        return e(first)
    return f'{e(first)} <details class="rest"><summary>{e(label)}</summary>{e(rest)}</details>'


def behind(text: str, label: str) -> str:
    """A record's entry kept one press away, under a label that says what it is."""
    return f'<details class="rest"><summary>{e(label)}</summary>{e(plain(text))}</details>'


def minutes(seconds: float) -> str:
    """How long something took: seconds under a minute, minutes above."""
    return f"{seconds:.0f} s" if seconds < 60 else f"{seconds / 60:.0f} min"


def counted() -> str:
    """The day the figures on a page were counted."""
    return f'<span class="chip">counted on {AS_OF}</span>'


def when(stamp: str) -> str:
    """Every date on the pages in one form: 30 Dec, or 30 Dec, 22:28."""
    match = re.match(r"(\d{4})-(\d\d)-(\d\d)(?:[T, ]+(\d\d):(\d\d))?", stamp)
    if not match:
        return stamp
    text = f"{int(match.group(3))} {MONTHS[int(match.group(2)) - 1]}"
    return text + (f", {match.group(4)}:{match.group(5)}" if match.group(4) else "")


def looker(run_id: str) -> tuple[str, str]:
    """When a look was taken and by which model, read from the name of its record."""
    return f"{int(run_id[6:8])} {MONTHS[int(run_id[4:6]) - 1]}, {run_id[9:11]}:{run_id[11:13]}", model_of(run_id)


def was_right(point: Row) -> bool:
    """Whether a point stood when it was tested: read from the first words of Claude's recorded answer."""
    return first_and_rest(point["answer"])[0].startswith(POINT_STOOD)


def became_of(point: Row, said_once: bool = False) -> str:
    """What became of a point a look raised: the outcome in plain words, then what changed, in one line with the rest one press away.

    A point that stood against the wording it was raised on was right, and the statement was reworded on the day
    the answer gives. Where every row of a table has that same outcome it is said once above the table, not here.
    """
    first, rest = first_and_rest(point["answer"])
    if not was_right(point):
        return f'<b>{e(point["state"].capitalize())}.</b> {brief(point["answer"])}'
    day = re.search(r"\d{4}-\d\d-\d\d", point["answer"])
    reworded = f"reworded{' on ' + when(day.group(0)) if day else ''}"
    lead = f'<span class="small dim nw">{reworded}</span> ' if said_once else f"<b>The point was right.</b> The statement was {reworded}. "
    return lead + (brief(rest) if rest else "")


def raised_table(raised: Iterable[tuple[Row, Row]]) -> str:
    """The points that looks raised on statements, each with what became of it. A row is (the look, the point)."""
    rows = list(raised)
    same_outcome = len(rows) > 1 and all(was_right(point) for _, point in rows)
    said = same("each point was right when it was tested, and its statement was reworded.") if same_outcome else ""
    return said + table(
        ("On which statement, and who looked", "The point, as Claude recorded it", "What changed" if same_outcome else "What became of it"),
        (
            (
                f'{claim_ref(review["claim"])}<span class="sub">{who("model", looker(review["run"])[1] + ", as a " + review["by"])} '
                f'<span class="nw">{looker(review["run"])[0]}</span></span>',
                brief(point["text"]),
                became_of(point, same_outcome),
            )
            for review, point in rows
        ),
        css="raised",
    )


# ---------- marks ----------


def chip(label: str, css: str = "", mark: str = "") -> str:
    lead = f"<i>{mark}</i>" if mark else ""
    return f'<span class="chip {css}">{lead}{e(label)}</span>'


def trust(word: str) -> str:
    """How far a statement is trusted: a square of the trust colour and the word, always both."""
    return f'<span class="chip trust"><i class="f-{TRUST_CSS.get(word, "idea")}"></i>{e(word)}</span>'


def stage(word: str) -> str:
    """How far an idea has got: five boxes, filled up to the stage reached, and the word."""
    if word == DEAD_END:
        return '<span class="chip stage dead"><i>✕</i>dead end</span>'
    reached = max(STAGES.index(word) - 1, 0)
    meter = "".join(f'<i class="{"on" if step < reached else ""}"></i>' for step in range(5))
    return f'<span class="chip stage"><span class="meter">{meter}</span>{e(word)}</span>'


def waits(label: str) -> str:
    return chip(label, "dashed", "◌")


def in_hand(label: str = "in hand") -> str:
    """Something Claude is working on now: the violet dot of the stage in hand, and a word. It waits for nobody, so it is never dashed."""
    return f'<span class="inhand"><i></i>{e(label)}</span>'


def done(label: str) -> str:
    return f'<span class="okmark">✓ {e(label)}</span>'


def domain(key: str, words: str | None = None) -> str:
    """A domain as an ink tag with its name. Our earlier work, which is no domain, gets a hollow tag."""
    one = source(key)
    label = one.name if words is None else words
    css = "domain earlier" if one is EARLIER else "domain"
    return f'<span class="{css}" title="{e(one.owners_words)}"><i>{one.tag}</i>{e(label)}</span>'


def standing_domain(key: str) -> str:
    """One of the owner's domains, with their own words for it where those say more than its name."""
    one = source(key)
    more = "" if one.owners_words == one.name.lower() else f' <span class="faint small">{e(one.owners_words)}</span>'
    return domain(key) + more


def domains_of(idea: Row, names: bool = False) -> str:
    return " ".join(domain(key, None if names else "") for key in domain_keys(idea))


def ref_of(number: str, page: str, css: str, bare: bool, whole: bool = False) -> str:
    """A thing by its number and the one name it has on every page. Bare, the number stands alone and says its
    name to a pointer. Whole, a long name is not cut. With no page of its own in the sketches the number is
    underlined in dots."""
    name = NAMES.get(number, "")
    if page:
        ref = f'<a class="{css}" href="{page}" title="{e(name)}">{e(number)}</a>'
    else:
        ref = f'<span class="{css} off" title="{e(name + ": " if name else "")}its page is not sketched">{e(number)}</span>'
    return ref if bare or not name else f'<span class="named">{ref} {e(name if whole else cut(name, 72))}</span>'


def idea_ref(idea_id: str, bare: bool = False) -> str:
    return ref_of(idea_id, "idea.html" if idea_id == SKETCHED_IDEA else "", "ref", bare)


def claim_ref(claim_id: str, in_text: bool = False, bare: bool = False) -> str:
    return ref_of(claim_id, "statement.html" if claim_id == SKETCHED_CLAIM else "", "ref in-text" if in_text else "ref", bare)


def with_refs(text: str) -> str:
    """Running text in which the number of every idea and statement says its name to a pointer, and opens the page it has."""

    def ref(found: re.Match[str]) -> str:
        number = found.group(0)
        return idea_ref(number, bare=True) if number.startswith("R") else claim_ref(number, bare=True)

    return re.sub(r"\bR-\d+\b|\bS\d+\b", ref, e(text))


def decision_ref(number: str, bare: bool = True, whole: bool = False) -> str:
    return ref_of(number, "decision.html" if number == SKETCHED_DECISION else "", "ref", bare, whole)


def check_name(check_id: str) -> str:
    """A check by what it settles, in a few words. The name of its file is the suite's own and is not shown."""
    return f'<span class="checkname">{e(NAMES.get(check_id, check_id))}</span>'


def who(kind: str, label: str) -> str:
    letter = {"claude": "C", "you": "Y", "model": "M"}[kind]
    return f'<span class="who {kind}"><i>{letter}</i>{e(label)}</span>'


def hub_box(text: str, label: str = "From the hub: another account's words, shown as text only") -> str:
    return f'<div class="outside"><b>{e(label)}</b><pre>{e(text)}</pre></div>'


def hub_line(text: str) -> str:
    """Words of the hub inside a table or a list."""
    return f'<span class="hubw"><i>hub</i>{e(text)}</span>'


def hub_name(text: str) -> str:
    """A name the hub gave, inside a line of our own words."""
    return f'<span class="hubn"><i>hub</i>{e(text)}</span>'


def reading(text: str, label: str = "Claude's reading") -> str:
    """A line Claude wrote to explain something; not a record, and checked by nobody.

    With no label the line stands without its tag: for a column of a table whose heading carries the tag once.
    """
    tag = f"<i>{e(label)}</i>" if label else ""
    return f'<span class="reading">{tag}{e(text)}</span>'


def reading_head(words: str, label: str = "Claude's reading") -> str:
    """The heading of a column that holds readings of Claude's: the tag once, in place of once a row."""
    return f'{e(words)} <span class="reading inhead"><i>{e(label)}</i></span>'


def example(words: str = "Example") -> str:
    return f'<span class="tag sketchy">{e(words)}</span>'


def banner(kind: str, text: str) -> str:
    return f'<p class="banner sketchy"><b>{e(kind)}</b>{text}</p>'


# ---------- cards, tables, bars, controls ----------


def card(title: str, body: str, aside: str = "", css: str = "", tag: str = "", anchor: str = "") -> str:
    top = f'<span class="tag {"" if "yours" in css else "grey"}">{tag}</span>' if tag else ""
    head = ""
    if title:
        head = f'<div class="spread"><h2>{title}</h2><span class="small dim">{aside}</span></div>' if aside else f"<h2>{title}</h2>"
    mark = f' id="{anchor}"' if anchor else ""
    return f'<section class="card {css}"{mark}>{top}{head}{body}</section>'


def yours(tag: str, title: str, body: str, anchor: str = "") -> str:
    """Something that waits for the owner. Only such a card has the coloured rule."""
    return card(title, body, css="yours", tag=tag, anchor=anchor)


def can(title: str, body: str) -> str:
    """Controls that are always there. Nothing in such a card waits."""
    return card(title, body, css="can", tag="You can")


def flat(title: str, aside: str, body: str, more: str = "", anchor: str = "") -> str:
    foot = f'<div class="more">{more}</div>' if more else ""
    mark = f' id="{anchor}"' if anchor else ""
    return f'<section class="card flat"{mark}><div class="spread"><h2>{title}</h2><span class="small dim">{aside}</span></div>{body}{foot}</section>'


def table(head: Iterable[str], rows: Iterable[Iterable[str]], numeric: frozenset[int] = frozenset(), css: str = "") -> str:
    def cells(tag: str, row: Iterable[str]) -> str:
        return "".join(
            f'<{tag}{" class=num" if index in numeric else ""}>{cell}</{tag}>' for index, cell in enumerate(row)
        )

    body = "".join(f"<tr>{cells('td', row)}</tr>" for row in rows)
    return f'<table class="{css}"><thead><tr>{cells("th", head)}</tr></thead><tbody>{body}</tbody></table>'


def same(text: str, label: str = "The same in every row") -> str:
    """What every row of the table below has in common, said once in place of a column."""
    return f'<p class="same"><b>{e(label)}:</b> {text}</p>'


def bar(parts: Iterable[tuple[str, float, str]], css: str = "") -> str:
    """A stacked bar. Each part: fill class, size, what a pointer over it says."""
    pieces = "".join(
        f'<i class="{fill}" style="flex:{size:g}" title="{e(says)}"></i>' for fill, size, says in parts if size > 0
    )
    return f'<div class="bar {css}">{pieces}</div>'


def legend(items: Iterable[tuple[str, str]]) -> str:
    return '<div class="legend">' + "".join(f'<span><i class="{fill}"></i>{e(label)}</span>' for fill, label in items) + "</div>"


def trust_counts(records: Records) -> list[tuple[str, int]]:
    words = [records.trust_of(claim["id"]) for claim in records.claims]
    return [(word, words.count(word)) for word in TRUST_WORDS if words.count(word)]


def trust_bar(records: Records, css: str = "thick") -> str:
    counts = trust_counts(records)
    drawn = bar(((f"f-{TRUST_CSS[word]}", number, f"{number} {word}") for word, number in counts), css)
    return drawn + legend((f"f-{TRUST_CSS[word]}", f"{number} {word}") for word, number in counts)


def stepper(steps: Iterable[tuple[str, str, str]]) -> str:
    """A row of stages. Each: done, now, hold or empty; its name; a note."""
    return '<ol class="steps">' + "".join(f'<li class="{css}"><b>{e(name)}</b><span>{e(note)}</span></li>' for css, name, note in steps) + "</ol>"


# What comes right after the press of a drawn button, and when it counts. A press that stops something counts at
# once; a press that asks for new work waits until the owner sends it with their answers.
ASKS_WHY = "After the press: a box asks for your reason, with “Do it” and “Cancel”."
AT_ONCE = "In force from “Do it”, and it can be undone from the list of your requests."
ON_SEND = "It waits with your other answers until you send them; until then nothing changes."


def act(label: str, effect: str, css: str = "", then: str = "") -> str:
    """A drawn button with what pressing it would do, and what comes right after the press. The effect is HTML."""
    after = f'<small class="then">{e(then)}</small>' if then else ""
    return f'<div class="act"><span class="btn {css}">{e(label)}</span><span>{effect}{after}</span></div>'


def acts(*items: str) -> str:
    return '<div class="acts">' + "".join(items) + "</div>"


def note(where: str, label: str = "Note on this", small: bool = False) -> str:
    """A place where the owner leaves a note. It works in the sketch: the note is kept in the browser and goes out with their answers.

    The small one sits on a single row, step or cell, and stays quiet until it is used.
    """
    css = "notes tiny" if small else "notes"
    return f'<div class="{css}" data-note="{e(where)}"><button type="button" class="btn small" data-do="note">✎ {e(label)}</button></div>'


def note_act(where: str, effect: str) -> str:
    """A note to Claude about one thing, beside what becomes of it. Unlike the drawn buttons next to it, it works."""
    return f'<div class="act">{note(where)}<span>{effect}</span></div>'


def fold(summary: str, body: str, open_: bool = False, anchor: str = "", css: str = "") -> str:
    """A first line with the rest behind it. The summary is HTML and must say what is inside."""
    mark = f' id="{anchor}"' if anchor else ""
    return f'<details class="fold {css}"{mark}{" open" if open_ else ""}><summary>{summary}</summary>{body}</details>'


def flat_fold(title: str, aside: str, body: str, more: str = "", anchor: str = "", open_: bool = False) -> str:
    """A table or a list that is detail: its title and what is inside show, the rest opens."""
    foot = f'<div class="more">{more}</div>' if more else ""
    return fold(f'<b class="h">{title}</b><span class="sub">{aside}</span>', body + foot, open_=open_, anchor=anchor, css="card flat")


def head(title: str, lead: str = "", meta: str = "", asks: str = "") -> str:
    """The top of a page. A page that asks something of the owner says so in one line; one that asks nothing says nothing. `asks` is HTML."""
    return (
        f'<div class="head"><h1>{title}</h1>'
        + (f'<p class="lead">{lead}</p>' if lead else "")
        + (f'<p class="asksyou">{who("you", "Yours on this page:")} {asks}</p>' if asks else "")
        + (f'<div class="meta">{meta}</div>' if meta else "")
        + "</div>"
    )


def kpi(number: str, label: str, small: str = "", href: str = "", under: str = "") -> str:
    """One figure with what it counts, and a line under it. With a page to lead to, the whole tile opens that page.

    `under` is HTML drawn below the line, such as a bar.
    """
    below = (f"<small>{e(small)}</small>" if small else "") + under
    tag, target = ("a", f' href="{href}"') if href else ("div", "")
    return f'<{tag} class="card kpi"{target}><b>{e(number)}</b><span>{e(label)}</span>{below}</{tag}>'


# ---------- one question, with its choices and a note ----------


def option(ask: Row, one: Row, numbers: dict[str, str], given: str = "") -> str:
    """One choice. A choice marked "own" is filled by the owner from the page: what they pressed is listed inside it.

    A choice may name what it costs. In a question whose choices are in force when pressed, one choice is how things
    stand ("stands") and each other one names the heading the card carries once it is taken ("head").
    """
    picked = bool(one.get("pick")) and not given
    fixed = (" disabled" + (" checked" if one["label"] == given else "")) if given else ""
    pick = f'<span class="pick">{who("claude", "Claude would pick this")}</span>' if picked else ""
    why = f'<small class="why">Why: {e(ask["why"])}</small>' if picked else ""
    own = '<span class="own" data-own-list></span>' if one.get("own") else ""
    cost = f'<span class="cost">{e(one["cost"])}</span>' if one.get("cost") else ""
    marks = (
        (" data-pick" if picked else "")
        + (" data-own" if one.get("own") else "")
        + (" data-stands checked" if one.get("stands") and not given else "")
        + (f' data-head="{e(one["head"])}"' if one.get("head") else "")
    )
    return (
        f'<label class="opt"><input type="radio" name="{e(ask["id"])}" value="{e(one["label"])}"{marks}{fixed}>'
        f'<span><b>{e(one["label"])}</b>{cost}{pick}<small>{e(one["effect"].format(**numbers))}</small>{own}{why}</span></label>'
    )


def ask_form(ask: Row, numbers: dict[str, str], given: str = "", drawn: bool = False) -> str:
    """The choices and the note. With an answer given, it is a question as it was answered: nothing in it can be changed.
    Drawn, it is an example: it can be pressed and keeps nothing."""
    links = "".join(
        "<div>" + (f'<a href="{e(href)}">{e(label)}</a>' if href else decision_ref(label, bare=False, whole=True)) + "</div>" for label, href in ask.get("more", [])
    )
    bound = "" if given or drawn else f' data-ask="{e(ask["id"])}" data-q="{e(ask["question"])}"{" data-force" if ask.get("force") else ""}'
    field = "" if given else '<label class="notefield"><span>Note, if you like</span><textarea name="note" rows="1" placeholder="In your own words"></textarea></label>'
    return (
        f'<form{bound}><p class="about">{e(ask["about"].format(**numbers))}</p>'
        f'<div class="opts">{"".join(option(ask, one, numbers, given) for one in ask["options"])}</div>'
        + field
        + ("" if given or drawn else '<p class="sendline small" data-send hidden></p>')
        + (f'<div class="askfoot small dim"><b>More on this</b>{links}</div>' if links else "")
        + "</form>"
    )


def ask_card(ask: Row, numbers: dict[str, str], folded: bool, mark: str = "asked for now", given: str = "", said: str = "", drawn: bool = False) -> str:
    """A question with its choices and a note. Folded, it is one line: the question and what Claude would pick.

    The mark says how it stands: asked for now on the owner's desk, or a standing choice on a page of the work.
    With an answer given and when it was said, the card shows a question the owner has answered. A question may
    name how it stands while nothing is chosen ("rest"): a yes on record stands until it is changed. A question
    marked "force" holds choices that stop something: each is in force when pressed and does not wait to be sent.
    """
    rest = e(ask.get("rest", "not answered"))
    state = f'<span class="askstate" data-state data-rest="{rest}">{rest}</span>'
    if given:
        state = f'<span class="askstate">answered {e(said)}</span>'
    elif drawn:
        state = '<span class="askstate">an example: nothing is kept</span>'
    topic = f'<span class="tag">{e(ask["topic"])}</span>'
    if not folded:
        return (
            f'<section class="card ask{" answered" if given else ""}" id="ask-{e(ask["id"])}"><div class="askhead">{topic}{chip(mark, "nowchip", "●")}{state}</div>'
            f'<h2 data-head>{e(ask["question"])}</h2>{ask_form(ask, numbers, given, drawn)}</section>'
        )
    pick = next(one["label"] for one in ask["options"] if one.get("pick"))
    return fold(
        f'<span class="askhead">{topic}{state}</span><b class="q">{e(ask["question"])}</b>'
        f'<span class="sub">{who("claude", "would pick:")} {e(pick)}</span>',
        ask_form(ask, numbers),
        anchor="ask-" + ask["id"],
        css="card ask",
    )


# The owner's yes on the text that waits. Wherever a page says how that yes stands, it says so in two wordings.
YES_ASK = "text-yes"


def unless_stopped(stands: str, stopped: str, ask: str = YES_ASK) -> str:
    """Something that says how a yes stands: one wording while it stands, the other from the moment it is taken back or held. Both are HTML."""
    return f'<span data-force-hide="{ask}">{stands}</span><span data-force-show="{ask}" hidden>{stopped}</span>'


def untried(label: str) -> str:
    """Something that has not been tried. It waits for nobody, so it is plain and never dashed."""
    return f'<span class="faint small">{e(label)}</span>'


def marks_key() -> str:
    """Every mark, every kind of number and every word of the pages, each with its one meaning.

    Each mark is drawn by the same function the pages use, so the key cannot show a mark the pages do not.
    """
    track = stepper((("done", "done", ""), ("now", "in hand", ""), ("hold", "waits", ""), ("", "not reached", "")))
    conditions = (
        '<ol class="vsteps"><li class="done"><span class="n">✓</span><div>met</div></li>'
        '<li class="hold"><span class="n">…</span><div>waits for something outside</div></li>'
        '<li class="now"><span class="n">…</span><div>waits for you</div></li></ol>'
    )
    marks = (
        (waits("waits for the hub"), "A dashed outline: it waits, for you, for the hub, or for a check to be run again. Nothing else is dashed."),
        (chip("yours to choose, any time", "nowchip", "●"), "A violet chip with a dot: a question that is yours. “Asked for now” means work waits for your word; “yours to choose, any time” holds nothing up."),
        (" ".join(trust(word) for word in TRUST_WORDS), "A round dot and a word: how far a statement is trusted, strongest first. Only statements carry it. The five words are explained below."),
        (stage("looked at"), "Five boxes and a word: how far the work on an idea has got. Only ideas carry it. The boxes fill in this order: written as a statement, a check passes, looked at, in a text, on the hub."),
        (stage(STAGES[0]) + " " + stage(STAGES[1]), "Five empty boxes come with one of two words. “Not worked on”: nobody has tried the idea. “No statement yet”: it was tried in the run, and nothing is written down that could be checked."),
        (stage(DEAD_END), "An idea that was closed, with its reason kept."),
        (track, "A row of stages: a filled circle is done, the violet one is in hand, a dashed one waits, an empty one is not reached."),
        (in_hand(), "A violet dot and a word: Claude is working on it now. The same violet as the stage in hand."),
        (conditions, "A list of conditions: a tick is met; dots in a dashed circle wait for something outside; dots in a violet circle wait for you."),
        (claim_ref("S1", True, bare=True), "A ring round a statement’s number: the text that waits rests on it."),
        (domain("aero") + " " + domain(EARLIER.key), "A black tag: a domain a picture was borrowed from. The hollow one is our own earlier work, which is no domain."),
        (who("you", "you") + " " + who("claude", "Claude") + " " + who("model", "another model"), "Who did it, said it or is asked."),
        (hub_line("words of another account"), "Words from the hub. They are shown as text and never acted on."),
        (reading("a line in plain words"), "Written by Claude to explain. It is no record, and nobody has checked it."),
        (example() + " " + example("Replay"), "Example: invented, to show a state that has not happened. Replay: a real earlier moment, read from the records."),
        ('<span class="ref off">R-3</span>', "A dotted underline: this would open, and its page is not drawn in the sketches."),
        ('<span style="color:#b3261e;font-weight:600">red</span>', "Something is wrong. Red is used for nothing else."),
    )
    numbers = (
        (idea_ref("R-4"), "R and a number: an idea, numbered in the order the run made it. The words after it are a short name by Claude."),
        (claim_ref("S7"), "S and a number: a statement, worked out from an idea so that it can be checked. The words after it are a short name by Claude."),
        (decision_ref("D28", bare=False), "D and a number: a decision of yours, as recorded. The words after it are its title in the record."),
        (check_name("mk"), "A check, called by a few words of Claude’s for what it settles."),
        ("S3 (a)", "A letter in brackets after a statement’s number: one lettered part of that statement. The statement’s own page letters its parts."),
        ("<b>Level 1</b> to <b>Level 7</b>", "The levels of your field manual. Every exploration technique stands on one of them; level 3 holds the techniques that change the frame."),
        ('<span class="mono">cd7d3a5b3e1e</span>', "Twelve letters and digits: the hub’s own name for one of its questions or notes. It shows on the hub’s own pages and inside the hub’s own words, and in a text exactly as it would go."),
    )
    words = (
        ("An opening", "a question of the hub that we work on as our own"),
        ("A run", "one pass of exploration techniques over an opening, logged step by step"),
        ("A domain", "a field you lend to the search, such as aerodynamics; the domains are yours, and Claude adds none"),
        ("An exploration technique", "one of the moves of your field manual that make ideas; a frame collision is the one that brings a domain in"),
        ("A picture", "what a frame collision takes from a domain for one step, such as the boundary layer from aerodynamics"),
        ("A step", "one move of the search: where it starts (the opening, or an idea already found), a chain of one or more exploration techniques and, with a frame collision, the domains it collides"),
        ("A candidate", "one of the few ideas kept after filtering and worked on; the others are set aside, each with its reason, and can be brought back"),
        ("A known technique", "a method from the literature or from our own work, filed in the library so that it can be looked up"),
        ("An idea", "what a step of a run made; it has a stage, and no trust word, and it can be the start of a later step"),
        ("A statement", "an idea worked out far enough to be checked: what is claimed, and its proof in numbered steps"),
        ("A check", "something a machine runs: a script whose output must come out as declared, or a Lean file that must compile"),
        ("Lean", "a proof checker: a proof written in it is checked by the machine, line by line"),
        ("A look", "one model shown one statement, or one text, and asked to break it"),
        ("A critic", "another model that sees only the statement or the text, never how we got there; only a critic’s looks count toward trust"),
        ("A colleague", "another model that is shown the log and the ideas as well; it suggests, and its agreement never raises trust"),
        ("A point", "one thing a look raised; every point is tested before anything changes"),
        ("An open point", "a point Claude has not answered yet; while one is open on a statement, no text that rests on the statement can go"),
        ("In part", "a look, a check or a source that covers one part of a statement and not all of it; the statement’s own page says which part"),
        ("Instances", "single cases a script worked through, such as depth 1 and depth 2; they support a statement about every depth, and do not prove it"),
        *((f"The look “{name}”", what) for name, what in LOOKS.items()),
        ("A text", "what would be posted on the hub, word for word"),
        ("A line of a text", "one row of the table that sets a text out sentence by sentence, numbered in the order it is read"),
        ("A trial", "a rehearsal of getting a text ready for the hub, done by hand; nothing is posted in it"),
        ("The hub", "the public site where accounts work on P against NP; ours is one of the accounts"),
        ("The lead", "the account that leads a question on the hub"),
        ("The lead’s measure", "the lead’s own way of scoring how fast a formula shrinks, on a fixed window of p; the records call it the lead’s yardstick"),
        ("A tier", "the hub’s rank of an account; a question may ask for a higher one before it can be taken. We take nothing: we work on a question as our own"),
        ("As written", "counting the leaves of a formula as it is written down, not of the smallest formula for the same function"),
        ("A thread", "what accounts have written under one question on the hub"),
        ("A request", "something you asked for from a page: a note, a move in the ranking, a stop. It is “sent” when you have sent it with your answers, “picked up” when Claude has read it, and “answered” when Claude has done it or replied"),
        ("Kept, and sent", "kept: in this browser only, and Claude has not seen it. Sent: it has reached Claude"),
        ("In force", "a choice that stops something, such as a yes taken back or held, does not wait to be sent: it counts from the press"),
        ("Moved by you", "a row of the ranking whose place you set; Claude works from your order"),
    )
    # The words of the mathematics that recur on this opening's pages. Claude's wording, checked by nobody.
    maths = (
        ("A formula", "a yes-or-no function written out with AND, OR and NOT. Its size is the number of places where it reads an input, called its leaves"),
        ("Monotone", "written without NOT"),
        ("A random restriction", "each input is left free with a chance p, and otherwise fixed to 0 or to 1 by a fair coin; the formula is then simplified"),
        ("To shrink, and the exponent", "after a random restriction a formula is smaller. If about p to the power g of its leaves are left, g is its exponent; a larger g means it shrinks faster"),
        ("Worst case", "a bound that holds for every formula. The known value 2 is of this kind, so a single family may shrink much faster without any conflict"),
        ("The family", "the hub’s formulas for majority of three nested level upon level; each level is written with five leaves, so depth k has 5 to the power k of them"),
        ("Read-once", "a formula that reads every input exactly once"),
        ("The one-level map", "the rule that gives the figures of the family at one depth from those at the depth below"),
        ("Influence", "how strongly a function depends on its inputs: on average, how many single inputs would change the output if they alone were changed"),
        ("A tower", "one small gate nested inside itself level upon level, as the family nests majority of three"),
        ("Noise", "each input flipped with a small chance; a function is sensitive to noise if that often changes its output"),
    )
    trusted = ((trust(word), e(TRUST_KEY[word][0])) for word in TRUST_WORDS)
    return (
        flat("What the marks mean", "each has one meaning, everywhere", table(("The mark", "What it means"), marks), anchor="key")
        + '<div class="gap"></div>'
        + flat("The numbers and the names", "every kind of number these pages show", table(("It looks like", "What it is"), numbers), anchor="numbers")
        + '<div class="gap"></div>'
        + flat("How far a statement is trusted", "the five words, strongest first; worked out each time, typed by nobody", table(("The word", "What holds a statement that carries it"), trusted), anchor="trust")
        + '<div class="gap"></div>'
        + flat("The words these pages use", f"{len(words)} words", table(("The word", "What it means here"), ((f"<b>{e(word)}</b>", e(means)) for word, means in words)), anchor="words")
        + '<div class="gap"></div>'
        + flat(
            "Words of the mathematics on this opening",
            reading("", "Claude’s reading: written to explain, checked by nobody"),
            table(("The word", "What it means, in plain words"), ((f"<b>{e(word)}</b>", e(means)) for word, means in maths)),
            anchor="maths",
        )
    )


# ---------- the owner's requests to Claude, and what came back ----------

# Invented, to show the three states a request goes through. No page is built, so no request exists yet.
REQUESTS = (
    ("answered", "A note on the idea “Reading a variable twice”: what would a counterexample look like, in plain words?", "31 Dec, 09:40", "Answered on the idea's page in two lines. Nothing else changed."),
    ("picked up", "A note on the statement “The family among two-level formulas”: say in one line what the lead’s measure is", "31 Dec, 09:52", "Claude is on it. The line shows on the statement's page when it is written."),
    ("sent", "Move “Best shape by the lead’s own measure” above “Design the slowest shrinker” in the ranking", "31 Dec, 10:05", "Not picked up yet, so the order on Ideas is still Claude's."),
)
REQUEST_MARK = {"answered": done("answered"), "picked up": chip("picked up", "", "●"), "sent": waits("sent")}


def requests_card(rows: Iterable[tuple[str, str, str, str]] = REQUESTS, title: str = "Your requests to Claude", explain: bool = True) -> str:
    """What the owner asked for from the pages, newest last: where each stands, what came back, and a way to take it back.

    It is the history of the owner's own moves. How a request goes is explained once, on the page that is its home;
    elsewhere the card leads to the key.
    """
    def back_button(state: str) -> str:
        return "" if state == "answered" else ' · <span class="btn small quiet">Take it back</span>'

    items = "".join(
        f'<li><div class="spread"><b>{e(what)}</b>{REQUEST_MARK[state]}</div>'
        f'<span class="sub"><span class="nw">{e(at)}</span> · {e(back)}{back_button(state)}</span></li>'
        for state, what, at, back in rows
    )
    note = (
        '<p class="small dim" style="margin-top:10px">Every button on these pages leaves a request here, so a press never has to be chased in the conversation. '
        "Claude reads requests at the start of its next turn. Taking one back: before Claude has picked it up it is simply gone; "
        "after that, Claude stops at the end of the step in hand and says what was already done.</p>"
        if explain
        else '<p class="small dim" style="margin-top:10px"><a href="states.html#words">How a request goes, and how to take one back</a></p>'
    )
    return card(title, f'<ul class="list small">{items}</ul>{note}', example("Example rows"))


# ---------- the frame round every page ----------


@dataclass(frozen=True)
class Page:
    file: str
    title: str
    nav: str
    crumb: tuple[tuple[str, str], ...]
    body: Callable[[Records], str]
    tab: str = ""
    opening: str = ""


TABS = (
    ("summary", "Summary", "opening.html"),
    ("exploration", "Exploration", "exploration.html"),
    ("ideas", "Ideas", "ideas.html"),
    ("statements", "Statements", "statements.html"),
    ("evidence", "Evidence", "checks.html"),
    ("feedback", "Feedback", "feedback.html"),
    ("texts", "Text", "text.html"),
)


def side_bar(current: str, waiting_now: int) -> str:
    def item(key: str, label: str, href: str, extra: str = "") -> str:
        return f'<a class="{"on" if key == current else ""}" href="{href}">{e(label)}{extra}</a>'

    def opening(key: str, label: str, state: str, href: str = "", drawn: bool = False) -> str:
        css = ("on " if key == current else "") + ("op" if href else "op off")
        target = f' href="{href}"' if href else ' title="not sketched"'
        return f'<a class="{css}"{target}><span>{e(label)}<small>{state if drawn else e(state)}</small></span></a>'

    return (
        '<nav class="side">'
        '<div class="brand"><i></i><div><b>Research suite</b><span>P ≠ NP · the hub “pnp”</span></div></div>'
        + item("today", "Today", "index.html")
        + item("for-you", "For you", "for-you.html", f'<span class="count" title="needs your word now">{waiting_now}</span>')
        + "<h4>Openings</h4>"
        + opening(
            "opening",
            "How slowly can a monotone formula shrink?",
            unless_stopped("Text approved · waits for the hub", "Your yes does not stand · not posted"),
            "opening.html",
            drawn=True,
        )
        + opening("", "A floor on one slice of clique", "Note written · on hold")
        + opening("", "Kernel pairs of rank-four Hessians", "First try · a finding drafted")
        + opening("new", NEW_TITLE, "EXAMPLE · handed over, day 1", "opening-new.html")
        + item("start", "+ Start one from the hub", "hub-board.html#shortlist")
        + "<h4>The hub</h4>"
        + item("hub-board", "Board", "hub-board.html")
        + item("hub-map", "Directions", "hub-map.html")
        + "<h4>The method</h4>"
        + item("process", "Process", "process.html")
        + item("exploration-techniques", "Exploration techniques", "exploration-techniques.html")
        + item("domains", "Domains", "domains.html")
        + item("techniques", "Known techniques", "techniques.html")
        + item("states", "Marks and words", "states.html")
        + "<h4>The record</h4>"
        + item("decisions", "Decisions", "decisions.html")
        + item("documents", "Documents", "documents.html")
        + item("lab", "Asked of other models", "lab.html")
        + "</nav>"
    )


def opening_bar(which: str, tab: str) -> str:
    """One line that says which opening the page belongs to, and its tabs. The page's own subject comes below."""
    if which == "new":
        tabs = "".join(f'<span class="{"on" if key == tab else ""}">{label}</span>' for key, label, _ in TABS)
        return (
            f'<header class="obar"><div class="line"><span class="label">Opening</span><b>{e(NEW_TITLE)}</b>'
            f'{chip("handed to Claude · day 1", "", "●")}{example()}</div><div class="tabs">{tabs}</div></header>'
        )
    tabs = "".join(f'<a class="{"on" if key == tab else ""}" href="{href}">{label}</a>' for key, label, href in TABS)
    state = (
        done("posted, 2 Jan") + waits("1 correction waits for your yes") + example()
        if which == "posted"
        else unless_stopped(waits("text approved · waits for the hub"), waits("your yes does not stand · nothing will be posted"))
    )
    return (
        f'<header class="obar"><div class="line"><span class="label">Opening</span><b>{e(OPENING_TITLE)}</b>'
        f'{state}</div><div class="tabs">{tabs}</div></header>'
    )


# The state of the hub, in the bar of every page. It leads to the text that waits for it.
HUB_OFF = (
    '<a class="pill dashed go" href="text.html" title="Switched off at its own end since 30 Dec. Last looked: 31 Dec, 07:09. Opens the text that waits.">◌ The hub is switched off · '
    + unless_stopped("1 text waits", "no text waits")
    + " ›</a>"
)
HUB_BACK = '<a class="pill go" href="hub-reply.html" title="An example: the hub is switched off.">● The hub is back · 1 reply ›</a>'


def frame(page: Page, number: int, total: int, records: Records) -> str:
    now, later = records.waiting_counts()
    # The example state travels in the page as data; a closing tag inside it must not end the script element.
    example = json.dumps(records.example_state()).replace("</", "<" + chr(92) + "/")
    crumbs = " <span class=faint>›</span> ".join(
        f'<a href="{href}">{e(label)}</a>' if href else f"<b>{e(label)}</b>" for label, href in page.crumb
    )
    return (
        "<!doctype html>\n<html lang=en><head><meta charset=utf-8>"
        f"<title>{e(page.title)} · sketch</title>"
        '<meta name=viewport content="width=device-width, initial-scale=1">'
        '<link rel=stylesheet href="app.css">'
        f'<script type="application/json" id="example-state">{example}</script>'
        '<script src="app.js" defer></script></head><body>'
        + side_bar(page.nav, now)
        + '<div class="main">'
        f'<div class="sketch sketchy"><b>{f"Sketch {number} of {total}" if number else "A document on the reading page"}, version {VERSION}</b><span>Real records as of {AS_OF}, unless tagged '
        "EXAMPLE or REPLAY</span><span>Nothing is built. Choices and notes work and stay in this browser; other buttons are drawn</span>"
        "<span>Dotted underline = no page of its own in the sketches</span></div>"
        f'<div class="top"><div class="crumb">{crumbs}</div><div class="right">'
        + (HUB_BACK if page.opening == "posted" else HUB_OFF)
        + '<a class="pill" href="states.html#key">Key</a>'
        f'{note("The page “" + page.title + "”", "Note on this page")}'
        '<a class="pill dashed send" href="for-you.html#yours" data-unsent hidden></a>'
        f'<a class="pill you" href="for-you.html">For you: {now} now · {later} when you like</a></div></div>'
        + (opening_bar(page.opening, page.tab) if page.opening else "")
        + '<div class="pagenote" data-pagenote></div>'
        + f'<main class="page">{page.body(records)}</main></div></body></html>\n'
    )
