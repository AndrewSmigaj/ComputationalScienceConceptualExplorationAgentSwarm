"""Turns the small part of Markdown the project's documents use into HTML, one section at a time.

It knows headings of the second and third level, paragraphs, numbered and plain lists (a plain list may sit inside
a point), tables, fenced code, bold, emphasis and code. A picture is named, not shown. It is written for the
sketches and is not a general Markdown reader.
"""

from __future__ import annotations

import html
import re
from dataclasses import dataclass

ITEM = re.compile(r"^(\d+\.|-) +(.*)$")
INNER = re.compile(r"^\s+- +(.*)$")
RULE = re.compile(r"^\|[\s:|-]+\|$")
FENCE = "```"
INLINE = (
    (re.compile(r"!\[([^\]]*)\]\([^)]+\)"), r'<span class="faint">[picture: \1]</span>'),
    (re.compile(r"\[([^\]]+)\]\([^)]+\)"), r"\1"),
    (re.compile(r"`([^`]+)`"), r"<code>\1</code>"),
    (re.compile(r"\*\*(.+?)\*\*"), r"<b>\1</b>"),
    (re.compile(r"(?<![\w*])\*([^*]+?)\*(?![\w*])"), r"<em>\1</em>"),
)


@dataclass(frozen=True)
class Section:
    title: str
    place: str  # its name inside the page's address
    body: str  # HTML
    size: str  # what is inside, in a few words
    opens: str = ""  # how it begins: the first sentence of its first paragraph, in the document's own words


@dataclass(frozen=True)
class Document:
    title: str
    lead: Section  # what stands before the first heading
    sections: tuple[Section, ...]


def inline(text: str) -> str:
    out = html.escape(" ".join(text.split()), quote=False)
    for pattern, put in INLINE:
        out = pattern.sub(put, out)
    return out


def first_words(paragraph: str) -> str:
    """A paragraph's first sentence as plain text, cut at a word when it is long."""
    plain = re.sub(r"[`*_]|\[([^\]]*)\]\([^)]*\)", r"\1", " ".join(paragraph.split()))
    first = re.split(r"(?<=[a-z0-9)])[.:] ", plain, maxsplit=1)[0].rstrip(".:")
    return first if len(first) <= 150 else first[:150].rsplit(" ", 1)[0] + " …"


def table(rows: list[str]) -> str:
    cells = [[cell.strip() for cell in row.strip().strip("|").split("|")] for row in rows if not RULE.match(row.strip())]
    head = "".join(f"<th>{inline(cell)}</th>" for cell in cells[0])
    body = "".join("<tr>" + "".join(f"<td>{inline(cell)}</td>" for cell in row) + "</tr>" for row in cells[1:])
    return f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"


def listing(lines: list[str], start: int) -> tuple[str, str, int]:
    """One list starting at a line. Returns its HTML, its size in words, and the line after it."""
    ordered = lines[start][0].isdigit()
    items: list[tuple[str, list[str]]] = []
    at = start
    while at < len(lines):
        line = lines[at]
        item, inner = ITEM.match(line), INNER.match(line)
        if item and item.group(1)[0].isdigit() == ordered:
            items.append((item.group(2), []))
        elif inner and items:
            items[-1][1].append(inner.group(1))
        elif line.startswith(" ") and line.strip() and items:
            text, inside = items[-1]
            if inside:
                inside[-1] += " " + line.strip()
            else:
                items[-1] = (text + " " + line.strip(), inside)
        else:
            break
        at += 1
    tag = "ol" if ordered else "ul"
    body = "".join(
        f"<li>{inline(text)}" + ("<ul>" + "".join(f"<li>{inline(one)}</li>" for one in inside) + "</ul>" if inside else "") + "</li>"
        for text, inside in items
    )
    return f"<{tag}>{body}</{tag}>", f"{len(items)} numbered points" if ordered else f"{len(items)} points", at


def render(lines: list[str]) -> tuple[str, str, str]:
    """A section's lines as HTML, its size (the first list or table in it, or its paragraphs), and how it begins."""
    opens = ""
    out: list[str] = []
    sizes: list[str] = []
    paragraphs = 0
    at = 0
    while at < len(lines):
        line = lines[at]
        if not line.strip() or re.match(r"^-{3,}\s*$", line):
            at += 1
        elif line.startswith(FENCE):
            end = at + 1
            while end < len(lines) and not lines[end].startswith(FENCE):
                end += 1
            out.append('<pre class="exact">' + html.escape("\n".join(lines[at + 1 : end]), quote=False) + "</pre>")
            at = end + 1
        elif line.startswith("### "):
            out.append("<h4>" + inline(line.lstrip("#")) + "</h4>")
            at += 1
        elif line.startswith("|"):
            end = at
            while end < len(lines) and lines[end].startswith("|"):
                end += 1
            out.append(table(lines[at:end]))
            sizes.append(f"a table of {end - at - 2} rows")
            at = end
        elif ITEM.match(line):
            drawn, size, at = listing(lines, at)
            out.append(drawn)
            sizes.append(size)
        else:
            end = at
            while end < len(lines) and lines[end].strip() and not lines[end].startswith(("|", FENCE, "### ")) and not ITEM.match(lines[end]):
                end += 1
            out.append("<p>" + inline(" ".join(lines[at:end])) + "</p>")
            opens = opens or first_words(" ".join(lines[at:end]))
            paragraphs += 1
            at = end
    size = sizes[0] if sizes else f"{paragraphs} paragraph" + ("" if paragraphs == 1 else "s")
    return "".join(out), size, opens


def read(text: str, lead_title: str) -> Document:
    """A document split at its second-level headings."""
    title = ""
    parts: list[tuple[str, list[str]]] = [(lead_title, [])]
    fenced = False
    for line in text.splitlines():
        fenced = fenced != line.startswith(FENCE)
        if fenced:
            parts[-1][1].append(line)
        elif line.startswith("# ") and not title:
            title = line[2:].strip()
        elif line.startswith("## "):
            parts.append((line[3:].strip(), []))
        else:
            parts[-1][1].append(line)
    sections = []
    for heading, lines in parts:
        body, size, opens = render(lines)
        place = re.sub(r"[^a-z0-9]+", "-", heading.lower()).strip("-")
        sections.append(Section(re.sub(r"\s*\([^()]*\)\s*$", "", heading), place, body, size, opens))
    return Document(title, sections[0], tuple(sections[1:]))
