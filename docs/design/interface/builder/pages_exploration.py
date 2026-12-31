"""The Exploration page of one opening, drawn by the owner's account of the search (D29).

A step starts from the opening or from an idea already found, chains one or more techniques, and brings a domain in
through a frame collision. The page shows the count from ideas found down to candidates, the search as a tree of
starting points, a step as something to build, and what is untried. A second page shows the same at the size of
hundreds of ideas; its figures are made up and it says so.
"""

from __future__ import annotations

import json

from data import DOMAINS, EARLIER, NAMES, Records, Row, by_number, plain
from parts import (
    OPENING_TITLE,
    ask_card,
    banner,
    card,
    counted,
    domain,
    e,
    example,
    first_sentence,
    flat,
    flat_fold,
    head,
    idea_ref,
    kpi,
    reading,
    stage,
    table,
    with_refs,
)
from search import (
    COLLISION,
    OPENING,
    OPENING_WORDS,
    Step,
    by_level,
    collided,
    collision_words,
    counts,
    start_words,
    started_at,
    step_words,
    steps_of,
    steps_with,
    tried_key,
)

# The page's one standing question, and the choice in it that the owner fills with steps built on the page.
NEXT_STEP = "explore-next"
UNWRITTEN = (
    "Not written in the log. The step borrowed a picture from the domain shown, and by your account of 31 Dec "
    "that is a frame collision. Claude’s reading."
)
# The size of a search after it has gone on. Every figure here is made up, to show how the pages hold that size;
# the pages that use them say so, and name no idea that is not in the record.
MANY = {
    "runs": 3,
    "steps": 298,
    "ideas": 312,
    "aside": 251,
    "kept": 61,
    "candidates": 6,
    "stated": 4,
    "in_text": 1,
    "deep": 5,
    "starts": 38,
    "techniques": 21,
    "never": 274,
    "under": {"R-2": (41, 3), "R-6": (58, 2), "R-7": (23, 1), "R-12": (17, 0), "R-9": (12, 0), "R-1": (9, 0)},
    "more_from_opening": 87,
    "more_under": 17,
    "collisions_from_ideas": (71, 228),
}


def idea_mark(records: Records, idea: Row) -> str:
    """An idea inside a table: its number and name, and how far it got."""
    return f'<span class="imark">{idea_ref(idea["id"])} <span class="faint">· {e(records.stage_of(idea))}</span></span>'


def domains_html(step: Step) -> str:
    tags = [domain(key) for key in step.domains] + ([domain(EARLIER.key)] if step.earlier else [])
    return ' <span class="x">×</span> '.join(tags)


def chain_html(step: Step) -> str:
    """A step's chain, in order: each technique, and the domains inside the frame collision that brought them in."""
    parts = []
    for link in step.chain:
        if link.code != COLLISION:
            parts.append(f'<span class="tech">{e(link.name)}</span>')
        elif link.written:
            parts.append(f'<span class="tech collide">{e(link.name)} {domains_html(step)}</span>')
        else:
            parts.append(f'<span class="tech collide unwritten" title="{e(UNWRITTEN)}">{e(link.name)}<sup>†</sup> {domains_html(step)}</span>')
    said = '<i class="then">then</i>'.join(parts)
    if step.earlier and not step.collides:
        said += f' <span class="faint small">on</span> {domain(EARLIER.key)}'
    return f'<span class="chain">{said}</span>'


def came_by(step: Step) -> str:
    """Where an idea came from, in one line: the step, its start and its chain."""
    start = "the opening" if step.start == OPENING else idea_ref(step.start)
    return f'<span class="cameby">step {step.n} · from {start} · {chain_html(step)}</span>'


def step_of(records: Records, idea_id: str) -> Step:
    return next(step for step in steps_of(records) if step.idea["id"] == idea_id)


# ---------- the count ----------


def the_count(boxes: tuple[tuple[str, str, str, str], ...]) -> str:
    """The search as a count that narrows, left to right. Each box opens the list it counts."""
    return '<div class="funnel">' + "".join(f'<a href="{href}"><b>{e(number)}</b><span>{e(label)}</span><small>{e(small)}</small></a>' for number, label, small, href in boxes) + "</div>"


def count_boxes(numbers: Row) -> tuple[tuple[str, str, str, str], ...]:
    """The count of the opening as it is: with fourteen ideas no line was drawn, so every idea kept is a candidate."""
    return (
        (str(numbers["ideas"]), "ideas found", f"by {numbers['steps']} steps of run 1", "ideas.html"),
        (str(numbers["kept"]), "kept after filtering", f"{numbers['aside']} set aside, each with its reason", "ideas.html#aside"),
        (str(numbers["kept"]), "candidates", "no line drawn: every idea kept", "ideas.html#candidates"),
        (str(numbers["stated"]), "worked into a statement", "something that can be checked", "statements.html"),
        (str(numbers["in_text"]), "in a text", "the text that waits", "text.html"),
    )


def many_boxes(ideas_page: str) -> tuple[tuple[str, str, str, str], ...]:
    return (
        (str(MANY["ideas"]), "ideas found", f"by {MANY['steps']} steps in {MANY['runs']} runs", ideas_page),
        (str(MANY["kept"]), "kept after filtering", f"{MANY['aside']} set aside, each with its reason", ideas_page + "#aside"),
        (str(MANY["candidates"]), "candidates", "above the line; the line is yours to move", ideas_page + "#candidates"),
        (str(MANY["stated"]), "worked into a statement", "something that can be checked", "statements.html"),
        (str(MANY["in_text"]), "in a text", "the text that waits", "text.html"),
    )


# ---------- the tree ----------


def start_button(start: str) -> str:
    """A place in the tree as the start of a step the owner builds."""
    label = start_words(start)
    return f'<button type="button" class="startbtn" data-start="{e(label)}" title="Build a step that starts from {e(label)}">Start a step here</button>'


def began(number: int) -> str:
    return f'<span class="began">{number} step{"" if number == 1 else "s"} started here</span>' if number else ""


def node(records: Records, step: Step, under: dict[str, list[Step]]) -> str:
    idea = step.idea
    kids = under.get(idea["id"], [])
    row = (
        f'<div class="node" id="tree-{step.n}"><span class="stepno">step {step.n}</span>{chain_html(step)}'
        f'<span class="made"><i class="arrow">→</i>{idea_ref(idea["id"])} {stage(records.stage_of(idea))}</span>'
        f'<span class="nodeend">{began(len(kids))}{start_button(idea["id"])}</span></div>'
    )
    below = f'<ul>{"".join(node(records, kid, under) for kid in kids)}</ul>' if kids else ""
    return f"<li>{row}{below}</li>"


def root(steps_here: int) -> str:
    return (
        f'<div class="node root"><span class="stepno">start</span><span><b>The opening</b> <span class="dim">{e(OPENING_TITLE)}</span></span>'
        f'<span></span><span class="nodeend">{began(steps_here)}{start_button(OPENING)}</span></div>'
    )


def tree(records: Records) -> str:
    """The search as it went: the opening at the root, each idea under the step that made it, and under an idea the steps that started from it."""
    under = started_at(steps_of(records))
    top = under.get(OPENING, [])
    return f'<ul class="searchtree"><li>{root(len(top))}<ul>{"".join(node(records, step, under) for step in top)}</ul></li></ul>'


TREE_KEY = (
    '<p class="treekey small dim"><b>Reading a line:</b> the step, its techniques in order, the idea it made and how far that idea got. '
    "A domain stands inside the frame collision that brought it in: one domain is set against the starting point itself, two against each other. "
    f'<span class="tech collide unwritten">Frame Collision<sup>†</sup></span> {e(UNWRITTEN)}</p>'
)


# ---------- a step, built ----------


def builder(records: Records) -> str:
    """A step put together from its three parts. Domains show only once a frame collision is in the chain."""
    steps = steps_of(records)
    names = dict(records.operators)
    starts = [(OPENING_WORDS, "The opening"), *((start_words(idea["id"]), f'{idea["id"]} · {NAMES[idea["id"]]}') for idea in by_number(records.ideas))]
    options = "".join(f'<option value="{e(value)}">{e(label)}</option>' for value, label in starts)
    levels = "".join(
        f'<div class="lvl"><code>L{level}</code>'
        + "".join(f'<button type="button" class="pickchip" data-b-tech="{e(name)}"{" data-b-collision" if code == COLLISION else ""}>{e(name)}</button>' for code, name in techniques)
        + "</div>"
        for level, techniques in by_level(records).items()
    )
    lent = "".join(f'<button type="button" class="pickchip" data-b-domain="{e(one.name.lower())}">{domain(key)}</button>' for key, one in DOMAINS.items())
    tried = {tried_key(step.start, [link.name for link in step.chain], step.domains): f"step {step.n}, which made {step.idea['id']} {NAMES[step.idea['id']]}" for step in steps}
    body = (
        f'<div data-builder="{NEXT_STEP}" data-collision="{e(names[COLLISION])}" data-tried="{e(json.dumps(tried))}">'
        '<div class="brow"><span class="bnum">1</span><div><b>Start from</b><span class="sub">the opening, or any idea already found. '
        'Starting from an idea is how the search goes deeper.</span></div>'
        f'<div><select data-b-start aria-label="Start from">{options}</select></div></div>'
        '<div class="brow"><span class="bnum">2</span><div><b>Techniques</b><span class="sub">one, or several chained in the order you press them. '
        'Press one again to take it out.</span></div>'
        f'<div class="techs">{levels}</div></div>'
        '<div class="brow" data-b-domains hidden><span class="bnum">3</span><div><b>Domains to collide</b>'
        '<span class="sub">one: set against the starting point itself. Two: set against each other.</span></div>'
        f'<div class="techs"><div class="lvl">{lent}</div></div></div>'
        f'<p class="bneed small faint" data-b-need>A domain comes in with {e(names[COLLISION])}: choose it under 2 and your domains appear here.</p>'
        '<div class="bfoot"><p class="bline" data-b-line data-none="Nothing chosen yet. A step needs at least one technique."></p>'
        '<button type="button" class="btn go small" data-b-add disabled>Add this step</button></div>'
        "</div>"
    )
    return card("Build a step of your own", body, "it goes into the question above, under “Steps of my choice”", css="can", tag="You can", anchor="build")


# ---------- what is untried ----------


def try_button(start: str, combo: tuple[str, ...], collision: str) -> str:
    """A collision not tried from one start, as something to press: it goes into the page's question as a step of the owner's choice."""
    item = step_words(start, [collision], combo, collision)
    return f'<button type="button" class="try" data-add="{NEXT_STEP}" data-item="{e(item)}" title="{e(item)}">+</button>'


def with_what(step: Step) -> str:
    others = [link.name for link in step.chain if link.code != COLLISION]
    return f"step {step.n}" + (f" · then {', then '.join(others)}" if others else "")


def collision_table(records: Records, start: str) -> str:
    """Your domains against your domains, for one start: on the diagonal a domain alone, set against the start itself."""
    made = collided(steps_of(records), start)
    collision = dict(records.operators)[COLLISION]
    keys = list(DOMAINS)
    rows = []
    for at, row_key in enumerate(keys):
        cells = ""
        for other, column_key in enumerate(keys):
            if other < at:
                cells += '<td class="cell blank"></td>'
                continue
            combo = (row_key,) if other == at else (row_key, column_key)
            here = "".join(f'<div>{idea_ref(step.idea["id"])}<span class="sub">{e(with_what(step))}</span></div>' for step in made[combo])
            label = '<span class="celllabel">alone, against the start itself</span>' if other == at else ""
            cells += f'<td class="cell">{label}{here or try_button(start, combo, collision)}</td>'
        rows.append(f'<tr><td class="op">{domain(row_key)}</td>{cells}</tr>')
    headings = "<th>Frame collisions from the opening</th>" + "".join(f'<th class="l">{domain(key)}</th>' for key in keys)
    return f'<table class="grid collisions"><thead><tr>{headings}</tr></thead><tbody>{"".join(rows)}</tbody></table>'


def other_starts(records: Records, numbers: Row) -> str:
    """The ideas a step has started from, with the collisions tried from each; and how many ideas were never a start."""
    steps = steps_of(records)
    rows = []
    for start in numbers["starts"]:
        made = collided(steps, start)
        tried = [f"{collision_words(combo)} ({', '.join(step.idea['id'] for step in here)})" for combo, here in made.items() if here]
        left = sum(1 for here in made.values() if not here)
        rows.append((idea_ref(start), e("; ".join(tried)), f"{left} of {len(made)}", start_button(start)))
    never = numbers["ideas"] - len(numbers["starts"])
    rows.append((f"<b>{never} ideas</b> never started from", '<span class="faint">none</span>', f"all {numbers['collisions']}, from each", '<a class="small" href="#build">build a step</a>'))
    return table(("Started from an idea already found", "Collisions tried from it", "Not tried", ""), rows, css="starts")


def technique_table(records: Records) -> str:
    """Every technique of the manual by level: the steps whose chain it was in, what it was chained with, and the ideas those steps made."""
    steps = steps_of(records)
    rows = []
    for level, techniques in by_level(records).items():
        unused = []
        for code, name in techniques:
            used = steps_with(steps, code)
            if not used:
                unused.append(name)
                continue
            beside = sorted({link.name for step in used for link in step.chain if link.code != code})
            unwritten = sum(1 for step in used for link in step.chain if link.code == code and not link.written)
            note = f'<span class="sub">{unwritten} of them not written in the log †</span>' if unwritten else ""
            marks = "".join(idea_mark(records, step.idea) for step in used)
            rows.append(
                f'<tr><td class="op"><code>L{level}</code>{e(name)}</td><td class="num">{len(used)}{note}</td>'
                f'<td class="small">{e(", ".join(beside)) or "<span class=faint>alone</span>"}</td><td>{marks}</td></tr>'
            )
        if unused:
            rows.append(f'<tr class="untried"><td colspan="4"><code>L{level}</code>not used yet: {e(", ".join(unused))}</td></tr>')
    return (
        '<table class="grid"><thead><tr><th>Exploration technique, by level of your manual</th><th class=num>Steps</th>'
        f'<th>Chained with</th><th>Ideas made, and how far each got</th></tr></thead><tbody>{"".join(rows)}</tbody></table>'
    )


# ---------- the page's question ----------


def next_step(records: Records) -> Row:
    """The page's one standing question, as a card the owner answers where the work is."""
    numbers = counts(records)
    collision = dict(records.operators)[COLLISION]
    deeper = numbers["steps"] - numbers["from_opening"]
    options = []
    if numbers["untried"]:
        combo = numbers["untried"][0]
        options.append(
            {
                "label": f"Collide {collision_words(combo).replace(' × ', ' with ')}, from the opening",
                "cost": "1 step",
                "effect": f"The one frame collision of your domains not tried from the opening. It becomes step {numbers['steps'] + 1} of run 1 and is written into the log. No other model is asked.",
                "pick": True,
            }
        )
    options += [
        {
            "label": "Steps of my choice",
            "cost": "1 step each",
            "effect": f"Build each one below: where it starts, its techniques in order and, with {collision}, its domains. Or press + on a collision not tried, in the table further down. What you chose is listed here.",
            "own": True,
        },
        {
            "label": "Go deeper: one step from each idea still to work on",
            "cost": f"{numbers['to_work_on']} steps",
            "effect": f"Each of the {numbers['to_work_on']} ideas still to work on becomes a starting point, once. For each, Claude chooses the collision and the techniques to chain and gives its reason in the log. "
            "One step at a time; you can stop after any step.",
        },
        {
            "label": "A new domain first",
            "cost": f"{len(DOMAINS) + 1} steps to begin with",
            "effect": "Name it in the note. It joins your library, and from the opening it is collided alone and against each domain you have, before anything else.",
        },
        {"label": "Nothing for now", "cost": "no steps", "effect": "The opening rests and the work stays on the suite, as you decided on 29 Dec.", "pick": not numbers["untried"]},
    ]
    return {
        "id": NEXT_STEP,
        "topic": "This opening",
        "question": "What is tried next on this opening?",
        "about": f"The search has made {numbers['ideas']} ideas in {numbers['steps']} steps: {numbers['from_opening']} started from the opening and {deeper} from an idea already found. "
        "Nothing runs until you choose. A step is one start, a chain of one or more techniques and, for a frame collision, its domains; each is written into the log. "
        f"Run 1 took {numbers['steps']} of them in one day. Its log holds no time for a single step, so each choice gives its cost in steps.",
        "options": options,
        "why": "It is the one collision of your domains not tried from the opening, and it costs one step." if numbers["untried"] else "Every collision from the opening is tried; what is next is yours to say.",
        "more": [["D13", ""], ["D28", ""], ["D29", ""]],
    }


# ---------- the page ----------


def run_log(records: Records) -> str:
    return table(
        ("Step", "The techniques and domains, what went in, what came out", "Made"),
        ((f'<span id="step-{step["n"]}">{step["n"]}</span>', with_refs(plain(step["text"])), "".join(f"<div>{idea_ref(idea)}</div>" for idea in step["ideas"])) for step in records.run_steps),
        css="runlog",
    )


def exploration(records: Records) -> str:
    numbers = counts(records)
    line = " → ".join([OPENING_WORDS, *numbers["line"]])
    untried = " · ".join(collision_words(combo) for combo in numbers["untried"])
    tiles = (
        kpi(f"{len(numbers['line'])} deep", "the furthest line of the search", line),
        kpi(f"{len(numbers['starts'])} of {numbers['ideas']}", "ideas used as a starting point", f"{numbers['ideas'] - len(numbers['starts'])} have never been started from"),
        kpi(
            f"{numbers['collisions'] - len(numbers['untried'])} of {numbers['collisions']}",
            "collisions of your domains tried from the opening",
            f"not tried: {untried}" if untried else "each domain alone and each pair",
        ),
        kpi(f"{numbers['used']} of {numbers['techniques']}", "exploration techniques used in a chain", "the rest are listed under “What is untried”"),
    )
    return (
        head(
            "Exploration",
            "How the search on this opening has gone: where each step started, the techniques it chained, the domains it collided, and what is untried.",
            counted(),
            asks=f'what is tried next, in <a href="#ask-{NEXT_STEP}">the question below</a>. Nobody is asking now, and nothing runs until you choose.',
        )
        + '<div class="tools"><span class="field sel" style="min-width:210px">Run 1 · 29 Dec</span>'
        f'<span class="dim small">{numbers["steps"]} steps · {numbers["ideas"]} ideas · no other model took part</span>'
        '<span class="grow"></span><a class="small" href="run.html">How a run looks while it is going</a></div>'
        + the_count(count_boxes(numbers))
        + '<p class="small dim under">With 14 ideas there was no filter step: Claude ranked each by hand, and 2 were set aside after work. '
        'A search is meant to make hundreds and keep a handful: <a href="exploration-many.html">how these pages hold that size</a>.</p>'
        + f'<div class="row c4 stretch">{"".join(tiles)}</div>'
        '<p class="small dim under">None of these is a share of the whole search. Every idea found is a new place to start, so the search grows with each step.</p>'
        + ask_card(next_step(records), {}, folded=False, mark="yours to choose, any time")
        + '<div class="choosing">'
        f'<p class="ownstatus" data-own-status="{NEXT_STEP}" data-none="No step chosen. Build one below, press “Start a step here” in the tree, or press + on a collision not tried."></p>'
        + builder(records)
        + '<div class="gap"></div>'
        + flat(
            "The search so far",
            f"{numbers['steps']} steps: {numbers['from_opening']} from the opening, {numbers['steps'] - numbers['from_opening']} from an idea already found",
            tree(records) + TREE_KEY,
            anchor="tree",
        )
        + '<div class="gap"></div>'
        + flat(
            "What is untried: your domains, collided from the opening",
            f"{numbers['collisions'] - len(numbers['untried'])} of {numbers['collisions']} tried; press + to choose one that is not",
            collision_table(records, OPENING) + other_starts(records, numbers),
            more='A tried collision can be tried again with another picture, or chained with another technique. Your library: <a href="domains.html">Domains</a>',
            anchor="collisions",
        )
        + "</div>"
        + '<div class="gap"></div>'
        + flat_fold(
            "What is untried: the techniques",
            f"{numbers['used']} of {numbers['techniques']} used in a chain; the rest are named under each level",
            technique_table(records),
            more='They are described in <a href="doc-conceptual-exploration-field-manual.html">your field manual</a>. Across every opening: <a href="exploration-techniques.html">Exploration techniques</a>',
            anchor="techniques",
        )
        + '<div class="gap"></div>'
        + flat_fold("Run 1, step by step", f"{len(records.run_steps)} steps, as the opening's log has them", run_log(records), anchor="log")
    )


# ---------- the same page at the size of hundreds (an example) ----------


def many_node(records: Records, idea_id: str, open_: bool, inside: str = "") -> str:
    """A branch of a large tree, folded: the idea, how much lies under it, and how many of those are candidates."""
    under, candidates = MANY["under"][idea_id]
    step = step_of(records, idea_id)
    made = "no candidate" if not candidates else f"{candidates} candidate{'' if candidates == 1 else 's'}"
    summary = (
        f'<span class="node"><span class="stepno">step {step.n}</span>{chain_html(step)}'
        f'<span class="made"><i class="arrow">→</i>{idea_ref(idea_id)} {stage(records.stage_of(step.idea))}</span>'
        f'<span class="nodeend"><span class="began">{under} ideas under it · {made}</span>{start_button(idea_id)}</span></span>'
    )
    return f'<li><details class="branch"{" open" if open_ else ""}><summary>{summary}</summary>{inside}</details></li>'


def many_tree(records: Records) -> str:
    under = started_at(steps_of(records))
    real = "".join(node(records, step, under) for step in under["R-2"])
    more = f'<li class="morehere"><span class="faint">+ {MANY["more_under"]} more steps from here, folded</span> <span class="btn small quiet">Show them</span></li>'
    first = many_node(records, "R-2", True, f"<ul>{real}{more}</ul>")
    rest = "".join(many_node(records, idea_id, False) for idea_id in MANY["under"] if idea_id != "R-2")
    tail = f'<li class="morehere"><span class="faint">+ {MANY["more_from_opening"]} more steps from the opening, folded</span> <span class="btn small quiet">Show 25 more</span></li>'
    top = (
        f'<div class="node root"><span class="stepno">start</span><span><b>The opening</b> <span class="dim">{e(OPENING_TITLE)}</span></span>'
        f'<span></span><span class="nodeend"><span class="began">{MANY["ideas"]} ideas under it · {MANY["candidates"]} candidates</span>{start_button(OPENING)}</span></div>'
    )
    return f'<ul class="searchtree"><li>{top}<ul>{first}{rest}{tail}</ul></li></ul>'


def where_next(records: Records) -> str:
    """Where a recursive search starts next: the candidates no step has started from yet, best first."""
    work, _, _ = records.ranked()
    used = set(counts(records)["starts"])
    fresh = [idea for idea in work if idea["id"] not in used]
    rows = (
        (
            f'<b class="place">{place}</b>',
            idea_ref(idea["id"]) + f'<span class="sub">{came_by(step_of(records, idea["id"]))}</span>',
            reading(first_sentence(records.readings["ideas"][idea["id"]]["gain"]), ""),
            start_button(idea["id"]),
        )
        for place, idea in enumerate(fresh[:4], start=1)
    )
    return table(("", "A candidate nothing has started from", "What is gained if it holds", ""), rows, css="ranked")


def exploration_many(records: Records) -> str:
    tried, possible = MANY["collisions_from_ideas"]
    tiles = (
        kpi(f"{MANY['deep']} deep", "the furthest line of the search", "the opening → R-2 → R-3 → R-4 → two ideas more"),
        kpi(f"{MANY['starts']} of {MANY['ideas']}", "ideas used as a starting point", f"{MANY['never']} have never been started from"),
        kpi(f"{tried} of {possible}", "collisions tried from those starting points", "all 6 are tried from the opening"),
        kpi(f"{MANY['techniques']} of 26", "exploration techniques used in a chain", "5 not used yet"),
    )
    return (
        banner(
            "Example",
            f"The same page after the search has gone on: {MANY['ideas']} ideas from {MANY['runs']} runs. Every figure on this page is made up, to show how the page holds a search of that size. "
            "The ideas named are the real ones of run 1; no made-up idea is named, and the question and the step builder are left out here.",
        )
        + head("Exploration", "A search of hundreds: the count that narrows, where to start next, and the tree folded so that a branch says what lies under it.")
        + '<div class="tools"><span class="field sel" style="min-width:210px">All 3 runs</span>'
        f'<span class="dim small">{MANY["steps"]} steps · {MANY["ideas"]} ideas</span><span class="grow"></span>'
        '<a class="small" href="exploration.html">The page as it is today</a></div>'
        + the_count(many_boxes("ideas-many.html"))
        + f'<div class="row c4 stretch gap">{"".join(tiles)}</div>'
        + flat(
            "Where to start next",
            "the candidates no step has started from yet, best first",
            where_next(records),
            more=f"A recursive search goes on from what it found. Claude ranks the places to start by what is gained if the idea holds; the order is yours to change. "
            f"{MANY['never']} ideas were never a start, and an idea that was set aside can still be one.",
            anchor="where",
        )
        + '<div class="gap"></div>'
        + flat(
            "The search so far",
            "folded: a branch says how many ideas lie under it, and how many of them are candidates",
            '<div class="tools intree"><span class="seg"><span class="on">Lines that reach a candidate</span><span>Everything</span></span>'
            '<span class="field sel">Open to: 2 deep</span><span class="field sel">Domain: all</span><span class="field grow">Search the ideas in the tree…</span></div>'
            + many_tree(records)
            + TREE_KEY,
            anchor="tree",
        )
        + '<div class="gap"></div>'
        + card(
            "What stays the same at this size",
            '<ul class="bul small"><li>A step is still a start, a chain of techniques and, for a frame collision, its domains.</li>'
            "<li>What is untried is still shown by start: your domains against your domains, from the opening and from any idea you choose.</li>"
            '<li>The ideas themselves are on <a href="ideas-many.html">the Ideas page at this size</a>: the handful of candidates first, and everything set aside behind its reason.</li></ul>',
            example(),
        )
    )
