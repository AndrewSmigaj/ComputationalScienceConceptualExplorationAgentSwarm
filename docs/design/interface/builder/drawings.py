"""The drawing of where the ideas of a run came from: a line of descent, read from the run's own log."""

from __future__ import annotations

from textwrap import wrap

from data import DEAD_END, STAGES, Records, Row, domain_keys, operator_names, source
from parts import cut, e

NODE_W, NODE_H, PITCH, GAP, LEFT, TOP = 300, 74, 86, 44, 176, 14
INK, DIM, LINE = "#1d1c1a", "#5d5952", "#cfc9bc"
MONO = 'style="font-family:Consolas,monospace"'


def node(records: Records, idea: Row, x: float, y: float) -> str:
    """One idea: its name, the exploration technique that made it, its domains, and how far it got."""
    word = records.stage_of(idea)
    dead = word == DEAD_END
    reached = 0 if dead else max(STAGES.index(word) - 1, 0)
    dash = ' stroke-dasharray="4 3"' if dead else ""
    ink = DIM if dead else INK
    lines = wrap(idea["title"], 36)
    if len(lines) > 2:
        lines = [lines[0], cut(" ".join(lines[1:]), 36)]
    top = y - NODE_H / 2 + (0 if len(lines) == 2 else 7)
    by = top + 17 + 15 * len(lines)  # the line that names the operator; the tags and the meter sit under it
    tags, tag_x = "", x + 12
    for key in domain_keys(idea):
        label = source(key).tag
        width = 8 + 6.2 * len(label)
        tags += (
            f'<rect x="{tag_x:.0f}" y="{by + 8:.0f}" width="{width:.0f}" height="14" rx="3" fill="{INK}"/>'
            f'<text x="{tag_x + width / 2:.0f}" y="{by + 18.5:.1f}" font-size="9.5" font-weight="700" fill="#fff" text-anchor="middle">{label}</text>'
        )
        tag_x += width + 5
    meter_x = x + NODE_W - 12 - 50
    meter = ""
    if not dead:
        for step in range(5):
            on = step < reached
            meter += (
                f'<rect x="{meter_x + step * 10:.0f}" y="{by + 9:.0f}" width="8" height="10" rx="1" '
                f'fill="{INK if on else "#fff"}" stroke="{INK if on else DIM}"/>'
            )
    said_x = meter_x - 7 if not dead else x + NODE_W - 12
    said = "✕ dead end" if dead else word
    title = "".join(
        f'<text x="{x + 52:.0f}" y="{top + 17 + 15 * row:.0f}" font-size="12.5" font-weight="600" fill="{ink}">{e(words)}</text>'
        for row, words in enumerate(lines)
    )
    return (
        f'<g><title>{e(idea["id"] + ": " + idea["title"] + ". " + word + ". Rank " + str(idea["rank"]) + ".")}</title>'
        f'<rect x="{x:.0f}" y="{y - NODE_H / 2:.0f}" width="{NODE_W}" height="{NODE_H}" rx="8" fill="#fff" stroke="{LINE}"{dash}/>'
        f'<text x="{x + 12:.0f}" y="{top + 17:.0f}" font-size="11.5" font-weight="700" fill="{ink}" {MONO}>{e(idea["id"])}</text>{title}'
        f'<text x="{x + 12:.0f}" y="{by:.0f}" font-size="11.5" fill="{DIM}">by {e(cut(operator_names(idea), 46))}</text>'
        f'{tags}<text x="{said_x:.0f}" y="{by + 18.5:.1f}" font-size="11" fill="{DIM}" text-anchor="end">{e(said)}</text>{meter}</g>'
    )


def descent(records: Records) -> str:
    """Every idea of the run, each joined to the idea its step started from, or to the question itself."""
    made_at = {idea_id: step["n"] for step in records.run_steps for idea_id in step["ideas"]}
    came_from = {idea_id: step["from"] for step in records.run_steps for idea_id in step["ideas"] if step["from"]}
    kids: dict[str, list[Row]] = {}
    for idea in sorted(records.ideas, key=lambda one: made_at.get(one["id"], 99)):
        kids.setdefault(came_from.get(idea["id"], ""), []).append(idea)
    spots: dict[str, tuple[int, float]] = {}
    rows = 0

    def place(idea: Row, depth: int) -> None:
        nonlocal rows
        mine = kids.get(idea["id"], [])
        if not mine:
            spots[idea["id"]] = (depth, TOP + rows * PITCH + NODE_H / 2)
            rows += 1
            return
        for kid in mine:
            place(kid, depth + 1)
        spots[idea["id"]] = (depth, spots[mine[0]["id"]][1])

    for idea in kids.get("", []):
        place(idea, 0)

    def x_of(depth: int) -> float:
        return LEFT + depth * (NODE_W + GAP)

    height = TOP + rows * PITCH
    width = x_of(max(depth for depth, _ in spots.values())) + NODE_W + 8
    middle = TOP + (rows * PITCH - (PITCH - NODE_H)) / 2
    edges, nodes = [], []
    for idea in records.ideas:
        depth, y = spots[idea["id"]]
        parent = came_from.get(idea["id"], "")
        start_x, start_y = (x_of(depth - 1) + NODE_W, spots[parent][1]) if parent else (140.0, middle)
        bend = (start_x + x_of(depth)) / 2
        edges.append(
            f'<path d="M{start_x:.0f} {start_y:.0f} C{bend:.0f} {start_y:.0f}, {bend:.0f} {y:.0f}, {x_of(depth):.0f} {y:.0f}" '
            f'fill="none" stroke="{DIM if parent else LINE}" stroke-width="{2 if parent else 1.5}"/>'
        )
        nodes.append(node(records, idea, x_of(depth), y))
    root = (
        f'<rect x="8" y="{middle - 34:.0f}" width="132" height="68" rx="8" fill="{INK}"/>'
        f'<text x="74" y="{middle - 6:.0f}" font-size="13" font-weight="700" fill="#fff" text-anchor="middle">The question</text>'
        f'<text x="74" y="{middle + 12:.0f}" font-size="11" fill="#d6d0c3" text-anchor="middle">run 1 starts here</text>'
    )
    return (
        f'<svg class="map" viewBox="0 0 {width:.0f} {height:.0f}" role="img" aria-label="Where the ideas of this run came from">'
        + "".join(edges) + root + "".join(nodes) + "</svg>"
    )
