"""The map of an opening's ideas, left to right: where each borrowed its picture, the idea, the statements
it was worked into, and the text that rests on them.

It is a drawing, so everything here is a place on it: the web face draws the shapes and decides nothing.
A line means "came from" or "is used by"; a line that stops is work that stopped there."""

from __future__ import annotations

from dataclasses import dataclass

from suite.domain.ideas import Idea, Ideas, Stage
from suite.views import ideas as ideas_view
from suite.views import marks, site
from suite.views import search as said
from suite.views import text as text_view
from suite.views.ideas import Link
from suite.views.opening import Work
from suite.views.search import OUR_OWN, Tag, tag_of

ROW, TOP = 34, 44
DOMAIN_X, DOMAIN_W = 8, 150
IDEA_X, IDEA_W, IDEA_H = 198, 420, 26
CLAIM_X, CLAIM_W, CLAIM_H, CLAIM_PITCH = 700, 74, 20, 25
# The statements that came from no idea stand apart by this much, with their label ending this far to the
# left of their column.
LOOSE_GAP, LOOSE_LABEL = 14, 12
TEXT_X, TEXT_W = 856, 226
WIDTH = TEXT_X + TEXT_W + 8
READING = (
    "A line that stops is work that stopped there. An idea between two blocks borrowed from both. A grey "
    "box is a dead end. The dot on a statement says how far it is trusted, and a dark outline means the "
    "text rests on it."
)


@dataclass(frozen=True)
class Curve:
    d: str
    kind: str  # faint, plain or dark


@dataclass(frozen=True)
class Block:
    """Where pictures were borrowed from, beside the ideas that borrowed from it alone."""

    y: float
    height: float
    tag: Tag
    tag_width: float
    under: str


@dataclass(frozen=True)
class IdeaBox:
    y: float
    number: str
    name: str
    word: str
    dead: bool
    href: str


@dataclass(frozen=True)
class ClaimBox:
    y: float
    number: str
    says: str
    colour: str
    ringed: bool
    href: str


@dataclass(frozen=True)
class TextLine:
    """One line of words inside the text's box."""

    y: float
    words: str
    title: bool = False


@dataclass(frozen=True)
class TextBox:
    y: float
    height: float
    middle: float
    lines: tuple[TextLine, ...]  # its title on one or two lines, then what it rests on and how it stands
    href: str


@dataclass(frozen=True)
class Heading:
    x: int
    words: str


@dataclass(frozen=True)
class MapPage:
    lead: str
    views: tuple[Link, ...]
    says: str  # the drawing in a sentence, for a reader who cannot see it
    counts: str
    legend: tuple[marks.Trust, ...]
    width: int
    height: int
    headings: tuple[Heading, ...]
    curves: tuple[Curve, ...]
    blocks: tuple[Block, ...]
    ideas: tuple[IdeaBox, ...]
    # The row of the first statement that came from no idea; 0 when there are none. Their label stands on
    # that row and ends at `loose_x`, left of the column, where no line of theirs runs.
    loose_y: float
    claims: tuple[ClaimBox, ...]
    text: TextBox | None
    trouble: tuple[str, ...] = ()
    reading: str = READING
    block_x: int = DOMAIN_X
    block_width: int = DOMAIN_W
    idea_x: int = IDEA_X
    idea_width: int = IDEA_W
    idea_height: int = IDEA_H
    claim_x: int = CLAIM_X
    loose_x: int = CLAIM_X - LOOSE_LABEL
    claim_width: int = CLAIM_W
    claim_height: int = CLAIM_H
    text_x: int = TEXT_X
    text_width: int = TEXT_W


def _curve(x0: float, y0: float, x1: float, y1: float, kind: str) -> Curve:
    bend = (x0 + x1) / 2
    return Curve(
        d=f"M{x0:.0f} {y0:.0f} C{bend:.0f} {y0:.0f}, {bend:.0f} {y1:.0f}, {x1:.0f} {y1:.0f}", kind=kind
    )


def _sources(record: Ideas) -> list[Tag]:
    """Where a picture can come from, top to bottom: the record's domains, then our own earlier work."""
    return [*(tag_of(one) for one in record.domains), OUR_OWN]


TITLE_WIDE, TITLE_LINES, LINE_PITCH = 29, 2, 17  # the text's title: characters a line, lines, their pitch


def _wrapped(words: str, wide: int, most: int) -> tuple[str, ...]:
    """Words broken into lines of at most `wide` characters; what does not fit in `most` lines ends in "…"."""
    lines: list[str] = []
    for word in words.split():
        if lines and len(lines[-1]) + 1 + len(word) <= wide:
            lines[-1] += f" {word}"
        else:
            lines.append(word)
    if len(lines) > most:
        last = " ".join(lines[most - 1 :])
        lines = [*lines[: most - 1], last[: wide - 1].rstrip() + "…"]
    return tuple(one if len(one) <= wide else one[: wide - 1] + "…" for one in lines)


def _text_lines(middle: float, title: str, *under: str) -> tuple[TextLine, ...]:
    """The words in the text's box, set around its middle: the title on one or two lines, then the rest."""
    titles = _wrapped(title, TITLE_WIDE, TITLE_LINES)
    words = [*titles, *under]
    first = middle - (len(words) - 1) * LINE_PITCH / 2 + 4
    return tuple(
        TextLine(y=first + at * LINE_PITCH, words=one, title=at < len(titles)) for at, one in enumerate(words)
    )


BLOCK_ROWS = 2  # the fewest rows a block takes, so its name and the line under it fit inside


@dataclass(frozen=True)
class _Placed:
    """Which row each idea is drawn in, and the rows each place borrowed from stands beside."""

    rows: dict[str, int]
    spans: dict[Tag, tuple[int, int]]  # the first row of its block, and the row after its last
    alone: dict[Tag, int]
    height: int  # rows in all


def _placed(record: Ideas, sources: list[Tag], borrowed: dict[str, tuple[Tag, ...]]) -> _Placed:
    """The ideas top to bottom: those that borrowed from one place beside its block, in the record's order,
    and one that borrowed from two between their blocks, so that no line crosses a block."""
    used = [tag for tag in sources if any(tag in tags for tags in borrowed.values())]
    events: list[tuple[float, int, int, Tag | Idea]] = [
        (float(sources.index(tag)), 0, 0, tag) for tag in used
    ]
    for at, idea in enumerate(record.ideas):
        spots = [sources.index(tag) for tag in borrowed[idea.id]] or [len(sources)]
        events.append((sum(spots) / len(spots), 1 if len(borrowed[idea.id]) == 1 else 2, at, idea))
    rows: dict[str, int] = {}
    spans: dict[Tag, tuple[int, int]] = {}
    alone: dict[Tag, int] = {}
    row, open_block = 0, None
    for _, kind, _, what in [*sorted(events, key=lambda event: event[:3]), (0.0, 0, 0, None)]:
        if kind != 1 and open_block is not None:
            tag, first = open_block
            alone[tag] = row - first
            row = max(row, first + BLOCK_ROWS)
            spans[tag], open_block = (first, row), None
        if isinstance(what, Tag):
            open_block = (what, row)
        elif isinstance(what, Idea):
            rows[what.id] = row
            row += 1
    return _Placed(rows=rows, spans=spans, alone=alone, height=row)


def ideas_map(work: Work) -> MapPage | None:
    """The map of an opening's ideas; None when it has no record of ideas."""
    record = work.claim_set.ideas
    if record is None:
        return None
    here = site.opening_path(work.name, site.IDEAS.key)
    sources = _sources(record)
    borrowed = {one.id: said.borrowed(work, one) for one in record.ideas}
    placed = _placed(record, sources, borrowed)
    ordered = sorted(record.ideas, key=lambda one: placed.rows[one.id])
    idea_y = {idea.id: TOP + placed.rows[idea.id] * ROW + ROW / 2 for idea in ordered}
    curves: list[Curve] = []

    edges: dict[Tag, tuple[float, float]] = {}
    blocks = []
    for tag, (first, end) in placed.spans.items():
        top, bottom = TOP + first * ROW + 3.0, TOP + end * ROW - 3.0
        edges[tag] = (top, bottom)
        number = placed.alone[tag]
        under = "not a domain" if tag.earlier else (f"{number} alone" if number else "none alone")
        blocks.append(
            Block(y=top, height=bottom - top, tag=tag, tag_width=8 + 6.2 * len(tag.tag), under=under)
        )
    right = DOMAIN_X + DOMAIN_W
    boxes = []
    for idea in ordered:
        y = idea_y[idea.id]
        from_ = borrowed[idea.id]
        for tag in from_:
            top, bottom = edges[tag]
            start = y if len(from_) == 1 else (bottom - 9 if y > bottom else top + 9)
            curves.append(_curve(right, start, IDEA_X, y, "faint" if len(from_) == 1 else "plain"))
        stage = work.stage(idea)
        ref = work.idea_ref(idea.id)
        boxes.append(
            IdeaBox(
                y=y,
                number=idea.id,
                name=ref.name,
                word=stage.value,
                dead=stage is Stage.DEAD_END,
                href=ref.href,
            )
        )

    # The statements, packed beside the idea each came from; then those that came from no idea.
    claim_y: dict[str, float] = {}
    free = TOP + CLAIM_PITCH / 2
    for idea in ordered:
        claims = [one.id for one in work.claims_of(idea.id) if one.id not in claim_y]
        start = max(free, idea_y[idea.id] - (len(claims) - 1) * CLAIM_PITCH / 2)
        for row, claim_id in enumerate(claims):
            claim_y[claim_id] = start + row * CLAIM_PITCH
        for one in work.claims_of(idea.id):
            curves.append(_curve(IDEA_X + IDEA_W, idea_y[idea.id], CLAIM_X, claim_y[one.id], "plain"))
        if claims:
            free = start + len(claims) * CLAIM_PITCH
    loose = [one.id for one in work.claim_set.claims if one.id not in claim_y]
    loose_y = 0.0
    if loose:
        free += LOOSE_GAP
        loose_y = free
        for claim_id in loose:
            claim_y[claim_id] = free
            free += CLAIM_PITCH
    in_text = set(work.in_text)
    claims_drawn = tuple(
        ClaimBox(
            y=y,
            number=claim_id,
            says=f"{claim_id}: {work.ref(claim_id).name}. {work.trusts[claim_id].in_a_word.value}.",
            colour=marks.trust(work.trusts[claim_id].in_a_word).colour,
            ringed=claim_id in in_text,
            href=site.statement_path(work.name, claim_id),
        )
        for claim_id, y in claim_y.items()
    )

    current = work.current
    used = sorted(claim_y[claim_id] for claim_id in in_text if claim_id in claim_y)
    text = None
    if used and current is not None:
        height = max(70.0, 16.0 * len(used) + 22)
        middle = sum(used) / len(used)
        top = max(middle - height / 2, 4.0)
        middle = top + height / 2
        for row, y in enumerate(used):
            curves.append(
                _curve(
                    CLAIM_X + CLAIM_W,
                    y,
                    TEXT_X,
                    top + 15 + row * (height - 30) / max(len(used) - 1, 1),
                    "dark",
                )
            )
        text = TextBox(
            y=top,
            height=height,
            middle=middle,
            lines=_text_lines(
                middle,
                current.text.title,
                f"rests on {len(used)} statement{'' if len(used) == 1 else 's'}",
                text_view.in_short(current),
            ),
            href=site.opening_path(work.name, site.TEXT.key),
        )
    height = max(TOP + placed.height * ROW, free, (text.y + text.height) if text else 0) + 8
    stated = sum(1 for one in record.ideas if work.claims_of(one.id))
    rest_on = sum(1 for one in record.ideas if any(claim.id in in_text for claim in work.claims_of(one.id)))
    number = len(record.ideas)
    return MapPage(
        lead=(
            "The map, left to right: where an idea borrowed its picture, the idea, the statements it "
            "became, and the text that rests on them."
        ),
        views=ideas_view.views(here, ideas_view.MAP),
        says=(
            f"From {len(record.domains)} domains to {number} ideas, to {len(work.claim_set.claims)} "
            "statements, to the text"
        ),
        counts=(
            f"{number} idea{'' if number == 1 else 's'}, {stated} with a statement, {rest_on} in the text."
        ),
        legend=tuple(marks.trust(word) for word in marks.TRUST_WORDS[:-1]),
        width=WIDTH,
        height=round(height),
        headings=(
            Heading(DOMAIN_X, "BORROWED FROM"),
            Heading(IDEA_X, f"IDEAS · {number}"),
            Heading(CLAIM_X, f"STATEMENTS · {len(work.claim_set.claims)}"),
            Heading(TEXT_X, "TEXT"),
        ),
        curves=tuple(curves),
        blocks=tuple(blocks),
        ideas=tuple(boxes),
        loose_y=loose_y,
        claims=claims_drawn,
        text=text,
        trouble=work.trouble,
    )
