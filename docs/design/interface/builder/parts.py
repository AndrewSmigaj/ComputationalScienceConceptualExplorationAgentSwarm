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

from data import DEAD_END, EARLIER, STAGES, TRUST_WORDS, Records, Row, domain_keys, plain, source

SKETCHED_IDEA = "R-6"
SKETCHED_CLAIM = "S1"
SKETCHED_DECISION = "D24"
VERSION = 4
AS_OF = "31 Dec 2026"
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
TRUST_CSS = {"checked": "checked", "partly checked": "partly", "by hand": "hand", "cited": "cited", "idea only": "idea"}
OPENING_TITLE = "How slowly can a monotone formula shrink under random restrictions?"
NEW_QUESTION = "002a3b14235f"
# The looks another model can take, and what each is shown.
LOOKS = {
    "attack": "one statement with its proof: argue against it, step by step",
    "scope": "a statement beside what its evidence covers: does it say more?",
    "reader": "the text alone: what would a reader take it to claim?",
    "asker": "the text beside the hub's question, word for word: what is missing?",
    "blind forecast": "the question only: the model works out its own answer",
}


def e(value: object) -> str:
    return html.escape(str(value), quote=True)


def cut(text: str, width: int) -> str:
    flat = " ".join(str(text).split())
    return flat if len(flat) <= width else flat[: width - 1].rstrip(" ,;:") + "…"


def count(number: int) -> str:
    return f"{number:,}"


def first_sentence(text: str) -> str:
    """The first sentence of a record's entry, whole."""
    return re.split(r"(?<=[^A-Z0-9])\. ", plain(text), maxsplit=1)[0].rstrip(".") + "."


def brief(text: str, label: str = "in full") -> str:
    """A record's entry as its first sentence, with the whole of it one press away."""
    whole, first = plain(text), first_sentence(text)
    if len(whole) <= len(first) + 1:
        return e(first)
    return f'{e(first)} <details class="rest"><summary>{e(label)}</summary>{e(whole)}</details>'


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
    stamp = f"{int(run_id[6:8])} {MONTHS[int(run_id[4:6]) - 1]}, {run_id[9:11]}:{run_id[11:13]}"
    for mark, name in (("opus-5-5", "Opus 5.5"), ("fable", "Fable 5.2"), ("opus", "Opus 5.6"), ("sonnet", "Sonnet 5.6")):
        if mark in run_id:
            return stamp, name
    return stamp, "another model"


def raised_table(raised: Iterable[tuple[Row, Row]]) -> str:
    """The points that looks raised on statements, each with what became of it. A row is (the look, the point)."""
    return table(
        ("The look", "The point, as Claude recorded it", "What became of it"),
        (
            (
                f'{claim_ref(review["claim"])} <span class="small nw">{looker(review["run"])[0]}</span>'
                f'<span class="sub">{who("model", looker(review["run"])[1] + ", as a " + review["by"])}</span>',
                brief(point["text"]),
                f'<b>{e(point["state"])}</b><span class="sub">{brief(point["answer"], "the full account")}</span>',
            )
            for review, point in raised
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


def idea_ref(idea_id: str) -> str:
    if idea_id == SKETCHED_IDEA:
        return f'<a class="ref" href="idea.html">{e(idea_id)}</a>'
    return f'<span class="ref off" title="its page is not sketched">{e(idea_id)}</span>'


def claim_ref(claim_id: str, in_text: bool = False) -> str:
    css = "ref in-text" if in_text else "ref"
    if claim_id == SKETCHED_CLAIM:
        return f'<a class="{css}" href="statement.html">{e(claim_id)}</a>'
    return f'<span class="{css} off" title="its page is not sketched">{e(claim_id)}</span>'


def with_claims(text: str) -> str:
    """Running text in which every statement's name opens the statement."""
    return re.sub(r"S\d+", lambda found: claim_ref(found.group(0)), e(text))


def decision_ref(number: str) -> str:
    if number == SKETCHED_DECISION:
        return f'<a class="ref" href="decision.html">{e(number)}</a>'
    return f'<span class="ref off" title="its page is not sketched">{e(number)}</span>'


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
    """A line Claude wrote to explain something; not a record, and checked by nobody."""
    return f'<span class="reading"><i>{e(label)}</i>{e(text)}</span>'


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


def act(label: str, effect: str, css: str = "") -> str:
    """A drawn button with what pressing it would do. The effect is HTML."""
    return f'<div class="act"><span class="btn {css}">{e(label)}</span><span>{effect}</span></div>'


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


def flat_fold(title: str, aside: str, body: str, more: str = "", anchor: str = "") -> str:
    """A table or a list that is detail: its title and what is inside show, the rest opens."""
    foot = f'<div class="more">{more}</div>' if more else ""
    return fold(f'<b class="h">{title}</b><span class="sub">{aside}</span>', body + foot, anchor=anchor, css="card flat")


def head(title: str, lead: str = "", meta: str = "") -> str:
    return (
        f'<div class="head"><h1>{title}</h1>'
        + (f'<p class="lead">{lead}</p>' if lead else "")
        + (f'<div class="meta">{meta}</div>' if meta else "")
        + "</div>"
    )


def kpi(number: str, label: str, small: str = "") -> str:
    """One figure with what it counts, and a line under it."""
    under = f"<small>{e(small)}</small>" if small else ""
    return f'<div class="card kpi"><b>{e(number)}</b><span>{e(label)}</span>{under}</div>'


# ---------- one question, with its choices and a note ----------


def option(ask: Row, one: Row, numbers: dict[str, str], given: str = "") -> str:
    picked = bool(one.get("pick")) and not given
    fixed = (" disabled" + (" checked" if one["label"] == given else "")) if given else ""
    pick = f'<span class="pick">{who("claude", "Claude would pick this")}</span>' if picked else ""
    why = f'<small class="why">Why: {e(ask["why"])}</small>' if picked else ""
    return (
        f'<label class="opt"><input type="radio" name="{e(ask["id"])}" value="{e(one["label"])}"{" data-pick" if picked else ""}{fixed}>'
        f'<span><b>{e(one["label"])}</b>{pick}<small>{e(one["effect"].format(**numbers))}</small>{why}</span></label>'
    )


def ask_form(ask: Row, numbers: dict[str, str], given: str = "") -> str:
    """The choices and the note. With an answer given, it is a question as it was answered: nothing in it can be changed."""
    links = " ".join(f'<a href="{e(href)}">{e(label)}</a>' if href else decision_ref(label) for label, href in ask.get("more", []))
    bound = "" if given else f' data-ask="{e(ask["id"])}" data-q="{e(ask["question"])}"'
    field = "" if given else '<label class="notefield"><span>Note, if you like</span><textarea name="note" rows="1" placeholder="In your own words"></textarea></label>'
    return (
        f'<form{bound}><p class="about">{e(ask["about"].format(**numbers))}</p>'
        f'<div class="opts">{"".join(option(ask, one, numbers, given) for one in ask["options"])}</div>'
        + field
        + (f'<p class="askfoot small dim">More on this: {links}</p>' if links else "")
        + "</form>"
    )


def ask_card(ask: Row, numbers: dict[str, str], folded: bool, mark: str = "asked for now", given: str = "", said: str = "") -> str:
    """A question with its choices and a note. Folded, it is one line: the question and what Claude would pick.

    The mark says how it stands: asked for now on the owner's desk, or a standing choice on a page of the work.
    With an answer given and when it was said, the card shows a question the owner has answered.
    """
    state = f'<span class="askstate">answered {e(said)}</span>' if given else '<span class="askstate" data-state>not answered</span>'
    topic = f'<span class="tag">{e(ask["topic"])}</span>'
    if not folded:
        return (
            f'<section class="card ask{" answered" if given else ""}" id="ask-{e(ask["id"])}"><div class="askhead">{topic}{chip(mark, "nowchip", "●")}{state}</div>'
            f'<h2>{e(ask["question"])}</h2>{ask_form(ask, numbers, given)}</section>'
        )
    pick = next(one["label"] for one in ask["options"] if one.get("pick"))
    return fold(
        f'<span class="askhead">{topic}{state}</span><b class="q">{e(ask["question"])}</b>'
        f'<span class="sub">{who("claude", "would pick:")} {e(pick)}</span>',
        ask_form(ask, numbers),
        anchor="ask-" + ask["id"],
        css="card ask",
    )


def untried(label: str) -> str:
    """Something that has not been tried. It waits for nobody, so it is plain and never dashed."""
    return f'<span class="faint small">{e(label)}</span>'


def marks_key() -> str:
    """Every mark of the pages with its one meaning. Each mark is drawn by the same function the pages use."""
    rows = (
        (waits("waits for the hub"), "A dashed outline: it waits, for you, for the hub, or for a check to be run again. Nothing else is dashed."),
        (" ".join(trust(word) for word in TRUST_WORDS), "A round dot and a word: how far a statement is trusted. Only statements carry it."),
        (stage("looked at"), "Five boxes and a word: how far the work on an idea has got. Only ideas carry it."),
        (stage(DEAD_END), "An idea that was closed, with its reason kept."),
        (claim_ref("S1", True), "A ring round a statement’s name: the text that waits rests on it."),
        (domain("aero") + " " + domain(EARLIER.key), "A black tag: a domain a picture was borrowed from. The hollow one is our own earlier work, which is no domain."),
        (who("you", "you") + " " + who("claude", "Claude") + " " + who("model", "another model"), "Who did it, said it or is asked."),
        (hub_line("words of another account"), "Words from the hub. They are shown as text and never acted on."),
        (reading("a line in plain words"), "Written by Claude to explain. It is no record, and nobody has checked it."),
        (example() + " " + example("Replay"), "Example: invented, to show a state that has not happened. Replay: a real earlier moment, read from the records."),
        ('<span class="ref off">R-3</span>', "A dotted underline: this would open, and its page is not drawn in the sketches."),
        ('<span style="color:#b3261e;font-weight:600">red</span>', "Something is wrong. Red is used for nothing else."),
    )
    words = (
        ("A look", "one model shown one statement, or one text, and asked to break it"),
        ("A point", "one thing a look raised"),
        ("The lead", "the account that leads a question on the hub"),
        ("A run", "one pass of exploration techniques over an opening, logged step by step"),
        ("An opening", "a question of the hub that we work on as our own"),
    )
    return (
        flat("What the marks mean", "each has one meaning, everywhere", table(("The mark", "What it means"), rows), anchor="key")
        + '<div class="gap"></div>'
        + flat("Five words these pages use", "", table(("The word", "What it means here"), ((f"<b>{e(word)}</b>", e(means)) for word, means in words)))
    )


# ---------- the owner's requests to Claude, and what came back ----------

# Invented, to show the three states a request goes through. No page is built, so no request exists yet.
REQUESTS = (
    ("answered", "A note on R-4: what would a counterexample look like, in plain words?", "31 Dec, 09:40", "Answered on the idea's page in two lines. Nothing else changed."),
    ("picked up", "R-7 moved above R-1 in the ranking", "31 Dec, 09:52", "Claude works from your order from its next step on."),
    ("sent", "A note on statement S9: say in one line what the yardstick is", "31 Dec, 10:05", "Not picked up yet. Claude reads requests at the start of its next turn."),
)
REQUEST_MARK = {"answered": done("answered"), "picked up": chip("picked up", "", "●"), "sent": waits("sent")}


def requests_card(rows: Iterable[tuple[str, str, str, str]] = REQUESTS, title: str = "Your requests to Claude") -> str:
    body = table(
        ("Asked", "What you asked for", "Where it is", "What came back"),
        ((f'<span class="nw small">{e(at)}</span>', e(what), REQUEST_MARK[state], f'<span class="small dim">{e(back)}</span>') for state, what, at, back in rows),
    )
    note = (
        '<p class="small dim" style="padding:10px 18px 14px">Every button on these pages leaves a request here. '
        "It shows when Claude picked it up and what came back, so a press never has to be chased in the conversation. "
        "Nothing runs by itself: Claude acts on a request at the start of its next turn.</p>"
    )
    return f'<section class="card flat"><div class="spread"><h2>{e(title)}</h2>{example("Example rows")}</div>{body}{note}</section>'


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
    ("texts", "Texts", "text.html"),
)


def side_bar(current: str, waiting_now: int) -> str:
    def item(key: str, label: str, href: str, extra: str = "") -> str:
        return f'<a class="{"on" if key == current else ""}" href="{href}">{e(label)}{extra}</a>'

    def opening(key: str, label: str, state: str, href: str = "") -> str:
        css = ("on " if key == current else "") + ("op" if href else "op off")
        target = f' href="{href}"' if href else ' title="not sketched"'
        return f'<a class="{css}"{target}><span>{e(label)}<small>{e(state)}</small></span></a>'

    return (
        '<nav class="side">'
        '<div class="brand"><i></i><div><b>Research suite</b><span>P ≠ NP · the hub “pnp”</span></div></div>'
        + item("today", "Today", "index.html")
        + item("for-you", "For you", "for-you.html", f'<span class="count" title="needs your word now">{waiting_now}</span>')
        + "<h4>Openings</h4>"
        + opening("opening", "How slowly can a monotone formula shrink?", "Text approved · waits for the hub", "opening.html")
        + opening("", "A floor on one slice of clique", "Note written · on hold")
        + opening("", "Kernel pairs of rank-four Hessians", "First try · a finding drafted")
        + opening("new", f"Question {NEW_QUESTION}: no title yet", "EXAMPLE · handed over, day 1", "opening-new.html")
        + item("start", "+ Start one from the hub", "hub-board.html#shortlist")
        + "<h4>The hub</h4>"
        + item("hub-board", "Board", "hub-board.html")
        + item("hub-map", "Directions", "hub-map.html")
        + "<h4>The method</h4>"
        + item("process", "Process", "process.html")
        + item("exploration-techniques", "Exploration techniques", "exploration-techniques.html")
        + item("domains", "Domains", "domains.html")
        + item("techniques", "Known techniques", "techniques.html")
        + item("states", "Marks and states", "states.html")
        + "<h4>The record</h4>"
        + item("decisions", "Decisions", "decisions.html")
        + item("documents", "Documents", "documents.html")
        + item("lab", "Asked of other models", "lab.html")
        + '<div class="foot"><span class="dot off"></span> The hub is switched off at its own end since 30 Dec<br>'
        "Last looked: 31 Dec, 07:09</div></nav>"
    )


def opening_bar(records: Records, which: str, tab: str) -> str:
    """One line that says which opening the page belongs to, and its tabs. The page's own subject comes below."""
    if which == "new":
        tabs = "".join(f'<span class="{"on" if key == tab else ""}">{label}</span>' for key, label, _ in TABS)
        return (
            f'<header class="obar"><div class="line"><span class="label">Opening</span><b>Question {NEW_QUESTION}: no title yet</b>'
            f'{chip("handed to Claude · day 1", "", "●")}{example()}</div><div class="tabs">{tabs}</div></header>'
        )
    numbers = {"ideas": len(records.ideas), "statements": len(records.claims), "texts": 3}
    tabs = "".join(
        f'<a class="{"on" if key == tab else ""}" href="{href}">{label}'
        + (f"<small>{numbers[key]}</small>" if key in numbers else "")
        + "</a>"
        for key, label, href in TABS
    )
    return (
        f'<header class="obar"><div class="line"><span class="label">Opening</span><b>{e(OPENING_TITLE)}</b>'
        f'{waits("text approved · waits for the hub")}</div><div class="tabs">{tabs}</div></header>'
    )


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
        '<span class="pill dashed">◌ The hub is switched off at its own end</span>'
        '<a class="pill" href="states.html#key">Key to the marks</a>'
        f'{note("The page “" + page.title + "”", "Note on this page")}'
        '<a class="pill unsent" href="for-you.html#yours" data-unsent hidden></a>'
        f'<a class="pill you" href="for-you.html">For you: {now} now · {later} when you like</a></div></div>'
        + (opening_bar(records, page.opening, page.tab) if page.opening else "")
        + f'<main class="page">{page.body(records)}</main></div></body></html>\n'
    )
