"""The pieces every sketch is made of: marks, tables, the frame round a page, and the drawn map of ideas."""

from __future__ import annotations

import html
import re
from collections.abc import Callable, Iterable
from dataclasses import dataclass

from data import LENSES, Records, Row, lens_key

SKETCHED_IDEA = "R-6"
SKETCHED_CLAIM = "S1"
AS_OF = "31 Dec 2026"

# how far a statement can be trusted, in a word: (css class, mark)
STANDING = {
    "checked": ("checked", "✓"),
    "partly checked": ("partly", "◐"),
    "by hand": ("hand", "✎"),
    "cited": ("cited", "❝"),
    "idea only": ("idea", "○"),
    "dead end": ("dead", "✕"),
}
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def e(value: object) -> str:
    return html.escape(str(value), quote=True)


def cut(text: str, width: int) -> str:
    flat = " ".join(str(text).split())
    return flat if len(flat) <= width else flat[: width - 1].rstrip(" ,;:") + "…"


def count(number: int) -> str:
    return f"{number:,}"


FILE_ASIDE = re.compile(r"\s*\([^()]*(?:/|\.md\b|\.json\b|\.txt\b|\.toml\b)[^()]*\)")


def plain(text: str) -> str:
    """A record's entry as running text: no marks, and no aside that only names a file."""
    return FILE_ASIDE.sub("", " ".join(str(text).replace("**", "").replace("`", "").split()))


def first_sentence(text: str, width: int) -> str:
    return cut(re.split(r"(?<=[^A-Z0-9])\. ", plain(text), maxsplit=1)[0], width)


def waiting_item(text: str, width: int) -> str:
    """One thing that waits: what it is about in bold, then how it stands."""
    lead, _, rest = plain(text).partition(": ")
    lead = re.sub(r"\s*\([^()]*\)", "", lead)
    return f'<li><b>{e(cut(lead, 96))}</b><span class="sub dim">{e(cut(rest[:1].upper() + rest[1:], width))}</span></li>'


def day(iso: str) -> str:
    """2026-12-30 as 30 Dec."""
    return f"{int(iso[8:10])} {MONTHS[int(iso[5:7]) - 1]}"


def chip(css: str, mark: str, label: str) -> str:
    return f'<span class="chip {css}"><i>{mark}</i>{e(label)}</span>'


def standing(word: str) -> str:
    css, mark = STANDING.get(word, ("wait", "·"))
    return chip(css, mark, word)


def word_of(status: Row) -> str:
    """The one word shown for a statement. A statement that only reports an opened source shows as cited."""
    if status["in_a_word"] == "idea only" and status["known"].startswith("known"):
        return "cited"
    return str(status["in_a_word"])


def lens(key: str, label: str | None = None) -> str:
    one = LENSES[key]
    words = one.name if label is None else label
    return f'<span class="lens {key}" title="{e(one.owners_words)}"><i>{one.letter}</i>{e(words)}</span>'


def lenses_of(idea: Row, names: bool = False) -> str:
    keys = list(dict.fromkeys(lens_key(frame) for frame in idea["frames"]))
    return " ".join(lens(key, None if names else "") for key in keys)


def idea_ref(idea_id: str) -> str:
    if idea_id == SKETCHED_IDEA:
        return f'<a class="ref" href="attempt.html">{e(idea_id)}</a>'
    return f'<span class="ref" title="its page is not sketched">{e(idea_id)}</span>'


def claim_ref(claim_id: str, in_text: bool = False) -> str:
    css = "ref in-text" if in_text else "ref"
    if claim_id == SKETCHED_CLAIM:
        return f'<a class="{css}" href="statement.html">{e(claim_id)}</a>'
    return f'<span class="{css}" title="its page is not sketched">{e(claim_id)}</span>'


def who(kind: str, label: str) -> str:
    letter = {"claude": "C", "you": "Y", "model": "M"}[kind]
    return f'<span class="who {kind}"><i>{letter}</i>{e(label)}</span>'


def outside(label: str, text: str) -> str:
    return f'<div class="outside"><b>{e(label)}</b><pre>{e(text)}</pre></div>'


def card(title: str, body: str, aside: str = "", css: str = "") -> str:
    head = f'<div class="spread"><h2>{title}</h2><span class="small dim">{aside}</span></div>' if aside else f"<h2>{title}</h2>"
    return f'<section class="card {css}">{head if title else ""}{body}</section>'


def table(head: Iterable[str], rows: Iterable[Iterable[str]], numeric: frozenset[int] = frozenset(), css: str = "") -> str:
    def cells(tag: str, row: Iterable[str]) -> str:
        return "".join(
            f'<{tag}{" class=num" if index in numeric else ""}>{cell}</{tag}>' for index, cell in enumerate(row)
        )

    body = "".join(f"<tr>{cells('td', row)}</tr>" for row in rows)
    return f'<table class="{css}"><thead><tr>{cells("th", head)}</tr></thead><tbody>{body}</tbody></table>'


def bar(parts: Iterable[tuple[str, float, str]], css: str = "") -> str:
    """A stacked bar. Each part: fill class, size, what a pointer over it says."""
    pieces = "".join(
        f'<i class="{fill}" style="flex:{size:g}" title="{e(says)}"></i>' for fill, size, says in parts if size > 0
    )
    return f'<div class="bar {css}">{pieces}</div>'


def legend(items: Iterable[tuple[str, str]]) -> str:
    return '<div class="legend">' + "".join(f'<span><i class="{fill}"></i>{e(label)}</span>' for fill, label in items) + "</div>"


def standing_counts(records: Records) -> list[tuple[str, int]]:
    words = [word_of(records.status[claim["id"]]) for claim in records.claims]
    return [(word, words.count(word)) for word in STANDING if words.count(word)]


def standing_bar(records: Records, css: str = "thick") -> str:
    counts = standing_counts(records)
    drawn = bar(((f"f-{STANDING[word][0]}", number, f"{number} {word}") for word, number in counts), css)
    return drawn + legend((f"f-{STANDING[word][0]}", f"{number} {word}") for word, number in counts)


# ---------- the frame round every page ----------


@dataclass(frozen=True)
class Page:
    file: str
    title: str
    nav: str
    crumb: tuple[tuple[str, str], ...]
    body: Callable[[Records], str]
    tab: str = ""


OPENING_TITLE = "How slowly can a monotone formula shrink under random restrictions?"
TABS = (
    ("summary", "Summary", "opening.html"),
    ("lenses", "Lenses", "lenses.html"),
    ("ideas", "Ideas", "ideas.html"),
    ("map", "Map", "idea-map.html"),
    ("attempts", "Attempts", "attempts.html"),
    ("statements", "Statements", "statements.html"),
    ("checks", "Checks and sources", "checks.html"),
    ("feedback", "Feedback", "feedback.html"),
    ("texts", "Texts", "text.html"),
)


def side_bar(current: str) -> str:
    def item(key: str, label: str, href: str, extra: str = "") -> str:
        return f'<a class="{"on" if key == current else ""}" href="{href}">{e(label)}{extra}</a>'

    def opening(key: str, label: str, state: str, dot: str, href: str = "") -> str:
        css = ("on " if key == current else "") + ("op" if href else "op off")
        target = f' href="{href}"' if href else ' title="not sketched"'
        return f'<a class="{css}"{target}><span class="dot {dot}"></span><span>{e(label)}<small>{e(state)}</small></span></a>'

    return (
        '<nav class="side">'
        '<div class="brand"><i></i><div><b>Research suite</b><span>P ≠ NP · the hub “pnp”</span></div></div>'
        + item("today", "Today", "index.html", '<span class="count">1</span>')
        + "<h4>The hub</h4>"
        + item("hub-board", "Board", "hub-board.html")
        + item("hub-map", "Map of directions", "hub-map.html")
        + "<h4>Openings</h4>"
        + opening("opening", "How slowly can a monotone formula shrink?", "Text approved · waits for the hub", "wait", "opening.html")
        + opening("", "A floor on one slice of clique", "Note written · on hold", "rest")
        + opening("", "Kernel pairs of rank-four Hessians", "Early trial · a finding drafted", "rest")
        + item("new", "+ Find a new problem", "hub-board.html")
        + "<h4>The method</h4>"
        + item("process", "Process and steps", "process.html")
        + item("lenses-operators", "Lenses and operators", "lenses-operators.html")
        + item("techniques", "Techniques", "techniques.html")
        + "<h4>Checking</h4>"
        + item("lab", "Critics and questions", "lab.html")
        + "<h4>The record</h4>"
        + item("decisions", "Decisions", "decisions.html")
        + '<div class="foot"><span class="dot wait"></span> Hub switched off since 30 Dec<br>'
        "Last looked: 31 Dec, 07:09</div></nav>"
    )


def opening_head(records: Records, tab: str) -> str:
    numbers = {
        "ideas": len(records.ideas),
        "statements": len(records.claims),
        "checks": len(records.checks),
        "feedback": len(records.reviews) + len(records.colleagues["responses"]),
        "texts": 3,
    }
    tabs = "".join(
        f'<a class="{"on" if key == tab else ""}" href="{href}">{label}'
        + (f"<small>{numbers[key]}</small>" if key in numbers else "")
        + "</a>"
        for key, label, href in TABS
    )
    lens_tags = " ".join(lens(key) for key in ("ml", "bio", "aero"))
    return (
        f'<header class="ohead"><h1>{e(OPENING_TITLE)}</h1>'
        f'<div class="meta"><span class="ref">{e(records.ideas_meta["opening"])}</span>'
        '<span>a question on the hub, Not-equal side</span><span class="faint">·</span>'
        f"<span>lenses:</span> {lens_tags}<span class=\"faint\">·</span>"
        f'{chip("wait", "◌", "text approved, waits for the hub")}</div>'
        f'<div class="tabs">{tabs}</div></header>'
    )


def frame(page: Page, number: int, total: int, records: Records) -> str:
    crumbs = " <span class=faint>›</span> ".join(
        f'<a href="{href}">{e(label)}</a>' if href else f"<b>{e(label)}</b>" for label, href in page.crumb
    )
    return (
        "<!doctype html>\n<html lang=en><head><meta charset=utf-8>"
        f"<title>{e(page.title)} · sketch</title>"
        '<meta name=viewport content="width=device-width, initial-scale=1">'
        '<link rel=stylesheet href="app.css"></head><body>'
        + side_bar(page.nav)
        + '<div class="main">'
        f'<div class="sketch"><b>Sketch {number} of {total}</b><span>Real records as of {AS_OF}, unless tagged '
        "EXAMPLE</span><span>Nothing here is built; buttons are drawn and do nothing</span>"
        "<span>Dotted = not sketched</span></div>"
        f'<div class="top"><div class="crumb">{crumbs}</div><div class="right">'
        '<span class="pill"><span class="dot wait"></span>Hub switched off</span>'
        '<a class="pill you" href="index.html">1 needs your word</a></div></div>'
        + (opening_head(records, page.tab) if page.tab else "")
        + f'<main class="page">{page.body(records)}</main></div></body></html>\n'
    )


# ---------- the map of ideas, drawn ----------

FILL = {
    "checked": ("#e7f5e9", "#0aac23"),
    "partly checked": ("#fdf3d6", "#d79a00"),
    "by hand": ("#ffffff", "#8a857b"),
    "cited": ("#eaeef3", "#8fa3bd"),
    "idea only": ("#efece5", "#cfc9bc"),
}
LENS_INK = {"ml": "#257de0", "bio": "#f47230", "aero": "#00b894", "own": "#8a857b"}


def idea_map(records: Records) -> str:
    """Lenses on the left, ideas by rank in the middle, what came of each on the right."""
    row_height, top, width = 46, 50, 1100
    height = top + len(records.ideas) * row_height + 8
    in_text = records.in_the_text()
    lens_at: dict[str, float] = {}
    out = [f'<svg class="map" viewBox="0 0 {width} {height}" role="img" aria-label="Map of the ideas of this opening">']
    for x, words in ((16, "LENS"), (300, "IDEA, BY RANK"), (724, "WHAT CAME OF IT")):
        out.append(f'<text x="{x}" y="22" font-size="10.5" font-weight="600" letter-spacing="1" fill="#8a857b">{words}</text>')
    span = len(records.ideas) * row_height / len(LENSES)
    for index, (key, one) in enumerate(LENSES.items()):
        y = top + (index + 0.5) * span
        lens_at[key] = y
        made = sum(1 for idea in records.ideas if key in {lens_key(frame) for frame in idea["frames"]})
        out.append(
            f'<g><title>{e(one.owners_words)}</title>'
            f'<rect x="16" y="{y - 24:.0f}" width="176" height="48" rx="9" fill="#fff" stroke="{LENS_INK[key]}" stroke-width="2"/>'
            f'<rect x="26" y="{y - 9:.0f}" width="34" height="18" rx="5" fill="{LENS_INK[key]}"/>'
            f'<text x="43" y="{y + 4:.0f}" font-size="10" font-weight="700" fill="#fff" text-anchor="middle">{one.letter}</text>'
            f'<text x="68" y="{y - 1:.0f}" font-size="13" font-weight="600" fill="#1d1c1a">{e(one.name)}</text>'
            f'<text x="68" y="{y + 14:.0f}" font-size="11" fill="#5d5952">{made} ideas</text></g>'
        )
    edges, nodes = [], []
    for index, idea in enumerate(records.ideas):
        y = top + index * row_height + row_height / 2
        for key in dict.fromkeys(lens_key(frame) for frame in idea["frames"]):
            edges.append(
                f'<path d="M192 {lens_at[key]:.0f} C262 {lens_at[key]:.0f}, 236 {y:.0f}, 300 {y:.0f}" fill="none" '
                f'stroke="{LENS_INK[key]}" stroke-width="2" opacity=".62"/>'
            )
        quiet = idea["status"] in ("idea only", "dead end")
        mark = STANDING.get(idea["status"], ("", "·"))[1]
        nodes.append(
            f'<g><title>{e(idea["id"] + ": " + idea["title"] + " — " + idea["rank_reason"])}</title>'
            f'<rect x="300" y="{y - 17:.0f}" width="400" height="34" rx="7" fill="{"#f7f5f0" if quiet else "#fff"}" '
            f'stroke="#cfc9bc"/>'
            f'<text x="314" y="{y + 5:.0f}" font-size="13" font-weight="600" fill="#8a857b" text-anchor="middle">{idea["rank"]}</text>'
            f'<text x="330" y="{y + 4:.0f}" font-size="11.5" font-weight="600" font-family="Consolas, monospace" fill="#1d1c1a">{e(idea["id"])}</text>'
            f'<text x="372" y="{y + 4:.0f}" font-size="12.5" fill="{"#5d5952" if quiet else "#1d1c1a"}">{e(cut(idea["title"], 44))}</text>'
            f'<text x="686" y="{y + 4:.0f}" font-size="12" fill="#5d5952" text-anchor="middle">{mark}</text></g>'
        )
        nodes.append(f'<path d="M700 {y:.0f} H720" stroke="#cfc9bc"/>')
        x = 724.0
        for claim in records.claims_of(idea["id"]):
            word = word_of(records.status[claim["id"]])
            fill, stroke = FILL.get(word, FILL["idea only"])
            ring = claim["id"] in in_text
            nodes.append(
                f'<g><title>{e(claim["id"] + ": " + claim["title"] + " — " + word)}{" — used in the text" if ring else ""}</title>'
                f'<rect x="{x:.0f}" y="{y - 12:.0f}" width="40" height="24" rx="5" fill="{fill}" '
                f'stroke="{"#1d1c1a" if ring else stroke}" stroke-width="{2 if ring else 1.2}"/>'
                f'<text x="{x + 20:.0f}" y="{y + 4:.0f}" font-size="11" font-weight="600" font-family="Consolas, monospace" '
                f'fill="#1d1c1a" text-anchor="middle">{e(claim["id"])}</text></g>'
            )
            x += 46
        closing = {"dead end": "dead end, kept for what it explains", "idea only": "not worked on yet"}.get(idea["status"], "")
        if not closing and not records.claims_of(idea["id"]):
            closing = "tried in the run; no statement written yet"
        if idea["id"] == "R-2":
            closing = "a known result; the tool the others use"
        if closing:
            nodes.append(f'<text x="{x + 4:.0f}" y="{y + 4:.0f}" font-size="12" fill="#5d5952">{e(closing)}</text>')
    out.extend(edges)
    out.extend(nodes)
    out.append("</svg>")
    return "".join(out)
