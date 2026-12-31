"""The map of a run's ideas: which domain each borrowed from, the statements it became, and what reached a text."""

from __future__ import annotations

from data import DEAD_END, DOMAINS, EARLIER, NAMES, SOURCES, Records, Row, domain_keys, source
from parts import TRUST_CSS, e

ROW, TOP = 34, 44
DOMAIN_X, DOMAIN_W = 8, 150
IDEA_X, IDEA_W, IDEA_H = 198, 420, 26
CLAIM_X, CLAIM_W, CLAIM_H, CLAIM_PITCH = 700, 74, 20, 25
TEXT_X, TEXT_W = 856, 226
INK, DIM, LINE = "#1d1c1a", "#5d5952", "#cfc9bc"
MONO = 'style="font-family:Consolas,monospace"'


def in_order(records: Records) -> list[Row]:
    """The ideas grouped by where their picture came from. One from two domains sits between the two groups, so no line crosses."""

    def place(idea: Row) -> tuple[float, int]:
        spots = [SOURCES.index(key) for key in domain_keys(idea)]
        return sum(spots) / len(spots), int(idea["id"].split("-")[1])

    return sorted(records.ideas, key=place)


def curve(x0: float, y0: float, x1: float, y1: float, ink: str = DIM, width: float = 1.5) -> str:
    bend = (x0 + x1) / 2
    return f'<path d="M{x0:.0f} {y0:.0f} C{bend:.0f} {y0:.0f}, {bend:.0f} {y1:.0f}, {x1:.0f} {y1:.0f}" fill="none" stroke="{ink}" stroke-width="{width}"/>'


def heading(x: float, words: str) -> str:
    return f'<text x="{x:.0f}" y="18" font-size="10.5" font-weight="700" fill="{DIM}" letter-spacing="1">{e(words.upper())}</text>'


def domain_block(key: str, top: float, bottom: float, alone: int) -> str:
    one = source(key)
    earlier = one is EARLIER
    tag_w = 8 + 6.2 * len(one.tag)
    tag = (
        f'<rect x="{DOMAIN_X + 10}" y="{top + 9:.0f}" width="{tag_w:.0f}" height="15" rx="3" fill="{"#fff" if earlier else INK}" stroke="{DIM if earlier else INK}"/>'
        f'<text x="{DOMAIN_X + 10 + tag_w / 2:.0f}" y="{top + 20:.0f}" font-size="9.5" font-weight="700" fill="{DIM if earlier else "#fff"}" text-anchor="middle">{one.tag}</text>'
    )
    under = "not a domain" if earlier else f"{alone} alone"
    return (
        f'<rect x="{DOMAIN_X}" y="{top:.0f}" width="{DOMAIN_W}" height="{bottom - top:.0f}" rx="8" fill="{"#fbfaf7" if earlier else "#fff"}" stroke="{LINE}"/>'
        f'{tag}<text x="{DOMAIN_X + 10}" y="{top + 41:.0f}" font-size="12.5" font-weight="600" fill="{INK}">{e(one.name)}</text>'
        f'<text x="{DOMAIN_X + 10}" y="{top + 57:.0f}" font-size="11" fill="{DIM}">{under}</text>'
    )


def idea_box(records: Records, idea: Row, y: float, page: str) -> str:
    word = records.stage_of(idea)
    dead = word == DEAD_END
    ink = DIM if dead else INK
    box = (
        f'<g><title>{e(idea["id"] + ": " + NAMES[idea["id"]] + ". " + word + ".")}</title>'
        f'<rect x="{IDEA_X}" y="{y - IDEA_H / 2:.0f}" width="{IDEA_W}" height="{IDEA_H}" rx="6" fill="{"#f1eee7" if dead else "#fff"}" stroke="{LINE}"/>'
        f'<text x="{IDEA_X + 10}" y="{y + 4:.0f}" font-size="11.5" font-weight="700" fill="{ink}" {MONO}>{e(idea["id"])}</text>'
        f'<text x="{IDEA_X + 50}" y="{y + 4:.0f}" font-size="12.5" font-weight="600" fill="{ink}"{" text-decoration=underline" if page else ""}>{e(NAMES[idea["id"]])}</text>'
        f'<text x="{IDEA_X + IDEA_W - 10}" y="{y + 4:.0f}" font-size="11" fill="{DIM}" text-anchor="end">{e(word)}</text></g>'
    )
    return f'<a href="{page}">{box}</a>' if page else box


def claim_box(records: Records, claim_id: str, y: float, ringed: bool) -> str:
    """A statement by its number, with the dot of how far it is trusted. Ringed, the text that waits rests on it."""
    word = records.trust_of(claim_id)
    edge = f'stroke="{INK}" stroke-width="2"' if ringed else f'stroke="{LINE}"'
    return (
        f"<g><title>{e(claim_id + ': ' + NAMES[claim_id] + '. ' + word + '.')}</title>"
        f'<rect x="{CLAIM_X}" y="{y - CLAIM_H / 2:.0f}" width="{CLAIM_W}" height="{CLAIM_H}" rx="4" fill="#fff" {edge}/>'
        f'<rect x="{CLAIM_X + 7}" y="{y - 4.5:.1f}" width="9" height="9" rx="4.5" style="fill:var(--{TRUST_CSS[word]})"/>'
        f'<text x="{CLAIM_X + 23}" y="{y + 4:.0f}" font-size="11.5" font-weight="600" fill="{INK}" {MONO}>{e(claim_id)}</text></g>'
    )


def path_map(records: Records, idea_page: dict[str, str]) -> str:
    """Four columns, left to right: the domains, the ideas, the statements, the text. A line means "came from" or "is used by"."""
    ideas = in_order(records)
    idea_y = {idea["id"]: TOP + row * ROW + ROW / 2 for row, idea in enumerate(ideas)}
    parts = [heading(DOMAIN_X, "Borrowed from"), heading(IDEA_X, f"Ideas · {len(ideas)}"), heading(CLAIM_X, f"Statements · {len(records.claims)}"), heading(TEXT_X, "Text")]

    # The domains, each beside the ideas that borrowed from it alone.
    edges: dict[str, tuple[float, float]] = {}
    for key in SOURCES:
        alone = [idea_y[idea["id"]] for idea in ideas if domain_keys(idea) == [key]]
        if not alone:
            continue
        top, bottom = min(alone) - ROW / 2 + 3, max(alone) + ROW / 2 - 3
        edges[key] = (top, bottom)
        parts.append(domain_block(key, top, bottom, len(alone)))
    right = DOMAIN_X + DOMAIN_W
    for idea in ideas:
        y = idea_y[idea["id"]]
        keys = [key for key in domain_keys(idea) if key in edges]
        for key in keys:
            top, bottom = edges[key]
            start = y if len(keys) == 1 else (bottom - 9 if y > bottom else top + 9)
            parts.append(curve(right, start, IDEA_X, y, LINE if len(keys) == 1 else DIM))
        parts.append(idea_box(records, idea, y, idea_page.get(idea["id"], "")))

    # The statements, packed beside the idea each came from; then those that came from no idea.
    claim_y: dict[str, float] = {}
    free = TOP + CLAIM_PITCH / 2
    for idea in ideas:
        claims = [claim["id"] for claim in records.claims_of(idea["id"])]
        start = max(free, idea_y[idea["id"]] - (len(claims) - 1) * CLAIM_PITCH / 2)
        for row, claim_id in enumerate(claims):
            claim_y[claim_id] = start + row * CLAIM_PITCH
            parts.append(curve(IDEA_X + IDEA_W, idea_y[idea["id"]], CLAIM_X, claim_y[claim_id]))
        if claims:
            free = start + len(claims) * CLAIM_PITCH
    loose = [claim["id"] for claim in records.claims if claim["id"] not in claim_y]
    if loose:
        free += 26
        parts.append(f'<text x="{CLAIM_X}" y="{free - 16:.0f}" font-size="11" fill="{DIM}">from no idea of the run</text>')
        for claim_id in loose:
            claim_y[claim_id] = free
            free += CLAIM_PITCH
    in_text = records.in_the_text()
    parts.extend(claim_box(records, claim_id, y, claim_id in in_text) for claim_id, y in claim_y.items())

    # The one text that waits, and the statements it rests on.
    used = sorted(claim_y[claim_id] for claim_id in in_text if claim_id in claim_y)
    if used:
        height = max(70.0, 16.0 * len(used) + 22)
        middle = sum(used) / len(used)
        top = middle - height / 2
        for row, y in enumerate(used):
            parts.append(curve(CLAIM_X + CLAIM_W, y, TEXT_X, top + 15 + row * (height - 30) / max(len(used) - 1, 1), INK))
        parts.append(
            f'<a href="text.html"><rect x="{TEXT_X}" y="{top:.0f}" width="{TEXT_W}" height="{height:.0f}" rx="8" fill="{INK}"/>'
            f'<text x="{TEXT_X + 14}" y="{middle - 12:.0f}" font-size="13" font-weight="700" fill="#fff">The answer, second trial</text>'
            f'<text x="{TEXT_X + 14}" y="{middle + 6:.0f}" font-size="11" fill="#d6d0c3">rests on {len(used)} statements</text>'
            f'<text x="{TEXT_X + 14}" y="{middle + 22:.0f}" font-size="11" fill="#d6d0c3">your yes, 30 Dec · waits for the hub</text></a>'
        )
    height = max(TOP + len(ideas) * ROW, free) + 8
    return (
        f'<svg class="map" viewBox="0 0 {TEXT_X + TEXT_W + 8} {height:.0f}" role="img" '
        f'aria-label="From {len(DOMAINS)} domains to {len(ideas)} ideas, to {len(records.claims)} statements, to the text">' + "".join(parts) + "</svg>"
    )
