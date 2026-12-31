"""The pages of one opening: summary, lenses, ideas, map, attempts, statements, checks, feedback, texts."""

from __future__ import annotations

from itertools import combinations

from data import LENSES, Records, Row, frame_detail, lens_key
from parts import (
    MONTHS,
    SKETCHED_CLAIM,
    SKETCHED_IDEA,
    bar,
    card,
    chip,
    claim_ref,
    count,
    cut,
    e,
    idea_map,
    idea_ref,
    legend,
    lens,
    lenses_of,
    outside,
    plain,
    standing,
    standing_bar,
    table,
    who,
    word_of,
)

LANES = ("No statement yet", "Worked out by hand", "Checked by machine", "Attacked by a critic", "In a text", "On the hub")
EMPTY_LANE = '<p class="small faint" style="padding:4px">nothing here</p>'


def looker(run_id: str) -> tuple[str, str]:
    """When a look was taken and by which model, read from the name of its record."""
    when = f"{int(run_id[6:8])} {MONTHS[int(run_id[4:6]) - 1]}, {run_id[9:11]}:{run_id[11:13]}"
    for mark, name in (("opus-5-5", "Opus 5.5"), ("fable", "Fable 5.2"), ("opus", "Opus 5.6"), ("sonnet", "Sonnet 5.6")):
        if mark in run_id:
            return when, name
    return when, "another model"


def part_of(review: Row) -> str:
    """What a look covered; a look that names no part covered the whole statement."""
    return str(review.get("part") or "the whole statement")


def found_of(review: Row) -> str:
    """What a look found, in a few words."""
    points = review.get("objections") or []
    if not points:
        return "found nothing"
    left = sum(1 for point in points if point.get("state") != "answered")
    return f"raised {len(points)} point{'s' if len(points) != 1 else ''}, " + (f"{left} still open" if left else "answered")


def support_of(row: Row) -> str:
    """What holds a statement, in a line; one that reports a source rests on the source alone."""
    return "an opened source says it; nothing of ours to check" if word_of(row) == "cited" else str(row["support"])


POINT_KINDS = {"try": "something to try", "weak": "a weak spot", "known": "a known result"}


def point_label(point: str) -> str:
    """A colleague's point, named by who made it and what kind it is."""
    model, kind, number = point.split("/")
    name = {"opus-5-5": "Opus 5.5", "fable": "Fable 5.2"}.get(model, model)
    return who("model", name) + f'<span class="sub nw">{e(POINT_KINDS.get(kind, kind))}, {e(number)}</span>'


def lens_keys(idea: Row) -> list[str]:
    return list(dict.fromkeys(lens_key(frame) for frame in idea["frames"]))


def operator_names(idea: Row) -> str:
    return " + ".join(name.split(" ", 1)[1] for name in idea["operators"])


def lane_of(records: Records, idea: Row) -> int:
    """The furthest column an idea has reached; -1 for a dead end."""
    if idea["status"] == "dead end":
        return -1
    claims = records.claims_of(idea["id"])
    if not claims:
        return 0
    rows = [records.status[claim["id"]] for claim in claims]
    if any(claim["id"] in records.in_the_text() for claim in claims):
        return 4
    if any(row["attack"].startswith("attacked") for row in rows):
        return 3
    if any(word_of(row) in ("checked", "partly checked") for row in rows):
        return 2
    return 1


def all_fresh(records: Records) -> bool:
    return all(row["freshness"] in ("fresh", "nothing to run") for row in records.status.values())


def checks_pass(records: Records) -> int:
    return sum(1 for check in records.checks if records.results[check["id"]]["verdict"]["outcome"] == "pass")


def open_objections(records: Records) -> int:
    return sum(len(row["objections"]) for row in records.status.values())


# ---------- summary ----------


def summary(records: Records) -> str:
    first = records.ideas[0]
    critics = sum(1 for review in records.reviews if review["by"] == "critic")
    points = len(records.colleagues["responses"])
    steps = (
        ("done", "Chosen", "picked with you"),
        ("done", "Read", "the whole thread"),
        ("done", "Lenses run", f"3 lenses, {len(records.run_steps)} steps"),
        ("done", "Ideas ranked", f"{len(records.ideas)} ideas"),
        ("done", "Checked", f"{checks_pass(records)} of {len(records.checks)} checks pass"),
        ("done", "Looked at", f"{critics} looks, {points} points"),
        ("done", "Text", "your yes, 30 Dec"),
        ("hold", "On the hub", "waits: hub is off"),
    )
    stepper = '<ol class="steps">' + "".join(f'<li class="{css}"><b>{name}</b><span>{e(note)}</span></li>' for css, name, note in steps) + "</ol>"
    ideas_by = [(word, sum(1 for idea in records.ideas if idea["status"] == word)) for word in ("checked", "partly checked", "idea only", "dead end")]
    idea_bar = bar((f"f-{word.split()[0] if word != 'dead end' else 'dead'}", number, f"{number} {word}") for word, number in ideas_by)
    kpis = (
        f'<div class="card kpi"><b>{len(records.ideas)}</b><span>ideas from 3 lenses</span>{idea_bar}'
        f'<small>{", ".join(f"{number} {word}" for word, number in ideas_by if number)}</small></div>'
        f'<div class="card kpi"><b>{len(records.claims)}</b><span>statements</span>{standing_bar(records, "")}</div>'
        f'<div class="card kpi"><b>{checks_pass(records)} / {len(records.checks)}</b><span>checks pass</span>'
        f'<small>{"all up to date" if all_fresh(records) else "some are out of date"} · 1 in Lean, {len(records.checks) - 1} by script</small></div>'
        f'<div class="card kpi"><b>{open_objections(records)}</b><span>open objections</span>'
        f"<small>{len(records.reviews)} looks at statements so far · {len(records.references)} sources opened</small></div>"
    )
    top = table(
        ("", "Idea", "Lens", "Standing"),
        (
            (str(idea["rank"]), f'{idea_ref(idea["id"])} {e(idea["title"])}', lenses_of(idea), standing(idea["status"]))
            for idea in records.ideas[:5]
        ),
    )
    latest = sorted(records.reviews, key=lambda review: review["run"], reverse=True)[:4]
    looks = "".join(
        f'<li><time>{looker(review["run"])[0]}</time><div>{claim_ref(review["claim"])} looked at by {looker(review["run"])[1]} '
        f'as a {review["by"]}<span class="sub">{e(cut(part_of(review), 72))} · <b>{found_of(review)}</b></span></div></li>'
        for review in latest
    )
    ours = records.hub["ours"]
    return (
        card("Where it stands", stepper)
        + '<div class="row c21" style="margin-top:16px">'
        + card(
            "Next",
            f"<p><b>Post the answer to the hub's question</b> {claim_ref('b8327bb1efd7')} when the hub is back. "
            "Claude looks once at the start of each working session. Nothing is needed from you.</p>"
            f'<p class="dim">After that, by the ranking: {idea_ref(first["id"])} {e(first["title"])}{"" if first["title"].endswith("?") else "."} '
            f'Next check: {e(cut(first["next_check"], 150))} <span class="faint">(cost: {e(first["next_cost"])})</span></p>',
        )
        + card(
            "Texts",
            f'<p>{chip("wait", "◌", "waits for the hub")} <a href="text.html">The answer, second trial</a></p>'
            '<p class="small dim">You said yes to the exact text on 30 Dec, 22:28. Two earlier texts are kept and not posted.</p>',
        )
        + "</div>"
        + f'<div class="row c4">{kpis}</div>'
        + '<div class="row c21"><div class="stack">'
        + card("The question, as the hub put it", outside("From the hub: other people's words, shown as text only", ours["475edf736ec8"])
               + '<p class="small dim" style="margin-top:8px">Its child question, the one our text answers:</p>'
               + outside("From the hub", ours["b8327bb1efd7"]))
        + "</div><div class=\"stack\">"
        + f'<section class="card flat"><div class="spread"><h2>Top of the ranking</h2><a class="small" href="ideas.html">all {len(records.ideas)} ideas</a></div>{top}</section>'
        + card("Latest feedback", f'<ul class="feed">{looks}</ul>', '<a href="feedback.html">all feedback</a>')
        + "</div></div>"
    )


# ---------- lenses ----------


def lens_grid(records: Records) -> str:
    keys = list(LENSES)
    head = "<th>Operator</th>" + "".join(
        f'<th class="l">{lens(key)}<small>{e(LENSES[key].owners_words)}</small></th>' for key in keys
    )
    rows, level = [], ""
    for code, name in records.operators:
        if code[5] != level:
            level = code[5]
            rows.append(f'<tr class="lev"><td colspan="{len(keys) + 1}">Level {level}</td></tr>')
        used = [idea for idea in records.ideas if any(text.startswith(code) for text in idea["operators"])]
        cells = ""
        for key in keys:
            here = [idea for idea in used if key in lens_keys(idea)]
            inner = " ".join(idea_ref(idea["id"]) for idea in here) if here else '<span class="try">·</span>'
            cells += f'<td class="cell">{inner}</td>'
        rows.append(
            f'<tr class="{"" if used else "untried"}"><td class="op"><code>{code[4:]}</code>{e(name)}</td>{cells}</tr>'
        )
    def total(key: str) -> str:
        mine = [idea for idea in records.ideas if key in lens_keys(idea)]
        became = sum(1 for idea in mine if records.claims_of(idea["id"]) and idea["status"] != "dead end")
        dead = sum(1 for idea in mine if idea["status"] == "dead end")
        return f'<td class="cell"><b>{len(mine)} ideas</b><span class="sub">{became} became statements' + (f", {dead} a dead end" if dead else "") + "</span></td>"

    foot = '<tfoot><tr><td><b>Each lens so far</b></td>' + "".join(total(key) for key in keys) + "</tr></tfoot>"
    return f'<table class="grid"><thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody>{foot}</table>'


def collisions(records: Records) -> list[tuple[str, str, list[str]]]:
    pairs = []
    for left, right in combinations(("ml", "bio", "aero"), 2):
        made = [idea["id"] for idea in records.ideas if {left, right} <= set(lens_keys(idea))]
        pairs.append((left, right, made))
    return pairs


def lenses(records: Records) -> str:
    untried = [(left, right) for left, right, made in collisions(records) if not made]
    used_codes = {text.split(" ")[0] for idea in records.ideas for text in idea["operators"]}
    never = len(records.operators) - len(used_codes)
    suggestion = ""
    if untried:
        left, right = untried[0]
        suggestion = (
            f"<p><b>Collide {e(LENSES[left].name.lower())} with {e(LENSES[right].name.lower())}.</b> "
            "It is the one pair of your lenses that has not met on this opening.</p>"
        )
    steps = table(
        ("Step", "Operator, lens, what went in and what came out", "Made"),
        ((str(step["n"]), e(cut(step["text"], 300)), " ".join(idea_ref(idea) for idea in step["ideas"])) for step in records.run_steps),
    )
    in_play = "".join(
        f'<p><span class="box on">✓</span>{lens(key)} <span class="faint small">{e(LENSES[key].owners_words)}</span></p>' for key in ("ml", "bio", "aero")
    )
    return (
        '<div class="tools"><span class="field sel" style="min-width:230px">Run 1 · 29 Dec 2026</span>'
        f'<span class="dim small">{len(records.run_steps)} steps · {len(records.ideas)} ideas · no other model took part</span>'
        '<span class="grow"></span><span class="btn dis">Start run 2…</span></div>'
        '<section class="card yours"><span class="tag">Yours to choose</span>'
        '<div style="display:grid;grid-template-columns:3fr 2fr;gap:36px"><div>'
        '<h2 style="font:600 16.5px/1.25 var(--serif);margin-bottom:10px">The next step through the lenses</h2>'
        f"<h3>Claude suggests</h3>{suggestion}"
        '<div class="flex" style="margin-top:10px"><span class="btn go">Run this next</span><span class="btn">Choose another step…</span></div>'
        '<p class="small dim" style="margin-top:10px">A run uses no other model. Asking one to explore alongside is asked for separately, with the model and the cost.</p></div>'
        f'<div><h3>Lenses in play</h3>{in_play}<p style="margin-top:8px"><span class="btn small">+ Add a lens</span></p>'
        '<p class="small dim" style="margin-top:8px">The lenses are yours to give.</p></div></div></section>'
        '<section class="card flat" style="margin-top:16px"><div class="spread"><h2>Which operator, through which lens, gave which idea</h2>'
        f'<span class="small dim">{never} of {len(records.operators)} operators not tried yet: the grey rows</span></div>{lens_grid(records)}</section>'
        f'<section class="card flat" style="margin-top:16px"><div class="spread"><h2>Run 1, step by step</h2><span class="small dim">from the opening\'s log</span></div>{steps}</section>'
    )


# ---------- ideas: the ranked list and the map ----------


def view_switch(current: str) -> str:
    def one(key: str, label: str, href: str) -> str:
        return f'<a class="{"on" if key == current else ""}" href="{href}">{label}</a>'

    return f'<span class="seg">{one("list", "Ranked list", "ideas.html")}{one("map", "Map", "idea-map.html")}</span>'


def ideas(records: Records) -> str:
    in_text = records.in_the_text()
    rows = []
    for idea in records.ideas:
        became = " ".join(claim_ref(claim["id"], claim["id"] in in_text) for claim in records.claims_of(idea["id"]))
        rows.append(
            (
                str(idea["rank"]),
                f'{idea_ref(idea["id"])} <b>{e(idea["title"])}</b><span class="sub">{e(cut(idea["rank_reason"], 170))}</span>',
                lenses_of(idea) + f'<span class="sub">{e(cut(operator_names(idea), 46))}</span>',
                standing(idea["status"]),
                f'<span class="small">{e(cut(idea["known"], 70))}</span>',
                became or '<span class="faint">none yet</span>',
                f'<span class="small">{e(cut(idea["next_check"], 80))}</span><span class="sub">cost: {e(idea["next_cost"])}</span>',
                '<span class="btn small">▲</span> <span class="btn small">▼</span>',
            )
        )
    return (
        f'<div class="tools">{view_switch("list")}<span class="field sel">Lens: all</span><span class="field sel">Standing: all</span>'
        '<span class="field grow">Search the ideas…</span><span class="btn">Note to Claude</span></div>'
        '<p class="note plain" style="margin-bottom:12px">Rank 1 is where Claude would spend the next effort; the reason is written under each idea. '
        "The order is Claude's; move a row and it becomes yours, and Claude works from the top.</p>"
        '<section class="card flat">'
        + table(("Rank", "Idea, and why it sits here", "Lens and operator", "Standing", "Known already?", "Became", "Next check", "Yours"), rows, css="ranked")
        + "</section>"
        + '<p class="small dim" style="margin-top:10px">A ring round a statement means it is used in the text that waits to be posted.</p>'
    )


def idea_map_page(records: Records) -> str:
    by_lens = [(key, sum(1 for idea in records.ideas if key in lens_keys(idea))) for key in LENSES]
    most = max(by_lens, key=lambda pair: pair[1])
    met = [idea["id"] for idea in records.ideas if len([key for key in lens_keys(idea) if key != "own"]) > 1]
    feeding = [idea["id"] for idea in records.ideas if any(claim["id"] in records.in_the_text() for claim in records.claims_of(idea["id"]))]
    waiting = [idea["id"] for idea in records.ideas if idea["status"] == "idea only"]
    reading = (
        f"<li>{e(LENSES[most[0]].name)} gave the most ideas ({most[1]} of {len(records.ideas)}).</li>"
        f"<li>{len(met)} ideas came from two lenses meeting: {' '.join(idea_ref(i) for i in met)}.</li>"
        f"<li>The text that waits to be posted rests on {' '.join(idea_ref(i) for i in feeding)}.</li>"
        f"<li>Not worked on yet: {' '.join(idea_ref(i) for i in waiting)}.</li>"
    )
    lens_bars = "".join(
        f'<div class="hbar" style="grid-template-columns:150px 1fr 30px">{lens(key)}'
        f'<span class="track">{bar(((f"f-{key}", number, ""), ("f-none", most[1] - number, "")))}</span><span class="num">{number}</span></div>'
        for key, number in by_lens
    )
    marks = legend((("f-checked", "checked"), ("f-partly", "partly checked"), ("f-hand", "by hand"), ("f-cited", "cited"), ("f-idea", "idea only")))
    return (
        f'<div class="tools">{view_switch("map")}<span class="field sel">Run: all</span><span class="grow"></span>'
        '<span class="small dim">Point at anything for its full name and the reason for its rank</span></div>'
        f'<section class="card">{idea_map(records)}{marks}'
        '<p class="small dim" style="margin-top:6px">A box on the right is a statement, filled by how far it is trusted. '
        "A dark ring means it is used in the text that waits to be posted. An idea touched by two lenses was made where they met.</p></section>"
        '<div class="row c2" style="margin-top:16px">'
        + card("What the map says", f'<ul class="bul">{reading}</ul>')
        + card("Ideas by lens", lens_bars + '<p class="small dim" style="margin-top:8px">An idea made where two lenses met counts for both.</p>')
        + "</div>"
    )


# ---------- attempts ----------


def tile(records: Records, idea: Row) -> str:
    claims = records.claims_of(idea["id"])
    ids = {claim["id"] for claim in claims}
    in_text = records.in_the_text()
    looks = len(records.reviews_of(ids))
    objections = sum(len(records.status[claim_id]["objections"]) for claim_id in ids)
    tag = "a" if idea["id"] == SKETCHED_IDEA else "div"
    href = ' href="attempt.html"' if tag == "a" else ""
    refs = " ".join(claim_ref(claim["id"], claim["id"] in in_text).replace("<a ", "<span ").replace("</a>", "</span>") for claim in claims)
    return (
        f'<{tag} class="tile"{href}><div class="spread"><span class="ref">{e(idea["id"])}</span><span>{lenses_of(idea)}</span></div>'
        f'<b>{e(cut(idea["title"], 62))}</b><div>{standing(idea["status"])}</div><div class="flex" style="margin-top:6px">{refs}</div>'
        f'<div class="foot">{looks} looks · {objections} open · rank {idea["rank"]}</div></{tag}>'
    )


def attempts(records: Records) -> str:
    lanes: list[list[str]] = [[] for _ in LANES]
    closed = []
    for idea in records.ideas:
        lane = lane_of(records, idea)
        (closed if lane < 0 else lanes[lane]).append(tile(records, idea))
    board = "".join(
        f'<div class="lane"><h3><span>{name}</span><span>{len(tiles)}</span></h3>{"".join(tiles) or EMPTY_LANE}</div>'
        for name, tiles in zip(LANES, lanes, strict=True)
    )
    return (
        '<p class="dim" style="margin-bottom:12px;max-width:860px">Every idea from the lenses is an attempt. A card sits in the furthest column it has '
        "reached; open a card for its path and its feedback. Nothing is on the hub yet: the one text that is ready waits for the hub.</p>"
        '<div class="tools"><span class="field sel">Lens: all</span><span class="field sel">Order: by rank</span><span class="grow"></span>'
        f'{legend((("f-ml", "machine learning"), ("f-bio", "biology"), ("f-aero", "aerodynamics"), ("f-own", "our earlier work")))}</div>'
        f'<div class="board">{board}</div>'
        '<div class="row c21" style="margin-top:16px">'
        + card("Closed", f'<div class="board" style="grid-template-columns:repeat(3,1fr)">{"".join(closed)}</div>'
               '<p class="small dim" style="margin-top:6px">A dead end is kept with its reason; it is a result too.</p>')
        + card("How a card moves", '<ul class="bul small"><li>Worked out: Claude writes a statement with its proof in numbered steps.</li>'
               "<li>Checked by machine: a script or a Lean file passes.</li><li>Attacked: another model was shown the statement and tried to break it.</li>"
               "<li>In a text: your yes is needed before it goes to the hub.</li></ul>")
        + "</div>"
    )


def attempt(records: Records) -> str:
    idea = next(one for one in records.ideas if one["id"] == SKETCHED_IDEA)
    claims = records.claims_of(idea["id"])
    ids = {claim["id"] for claim in claims}
    in_text = records.in_the_text()
    reviews = sorted(records.reviews_of(ids), key=lambda review: review["run"], reverse=True)
    check_ids = sorted({name for claim_id in ids for name in records.status[claim_id]["checks"]})
    made_at = next((step["n"] for step in records.run_steps if idea["id"] in step["ideas"]), 0)
    steps = (
        ("done", "Idea", f"run 1, step {made_at}"),
        ("done", "Worked out", f"{len(claims)} statements"),
        ("done", "Checked by machine", f"{len(check_ids)} checks pass"),
        ("done", "Attacked by a critic", f"{len(reviews)} looks, {sum(len(records.status[i]['objections']) for i in ids)} open"),
        ("done", "In a text", "your yes, 30 Dec"),
        ("hold", "On the hub", "waits: hub is off"),
    )
    stepper = '<ol class="steps">' + "".join(f'<li class="{css}"><b>{name}</b><span>{e(note)}</span></li>' for css, name, note in steps) + "</ol>"
    statements = table(
        ("", "Statement", "Standing", "Attacked?", "Checks"),
        (
            (
                claim_ref(claim["id"], claim["id"] in in_text),
                e(cut(claim["title"], 96)),
                standing(word_of(records.status[claim["id"]])),
                f'<span class="small">{e(records.status[claim["id"]]["attack"])}</span>',
                f'<span class="small mono">{e(", ".join(records.status[claim["id"]]["checks"]))}</span>',
            )
            for claim in claims
        ),
    )
    feedback = table(
        ("When", "Who", "On", "What was looked at", "Found"),
        (
            (
                f'<span class="nw small">{looker(review["run"])[0]}</span>',
                who("model", f'{looker(review["run"])[1]}, {review["by"]}'),
                claim_ref(review["claim"]),
                f'<span class="small">{e(cut(part_of(review), 130))}</span>',
                f'{len(review.get("objections") or [])} points' if review.get("objections") else '<span class="dim">nothing</span>',
            )
            for review in reviews[:7]
        ),
    )
    technique = next((row for row in records.techniques if row["entry"] == "similarity-variable"), None)
    frame = idea["frames"][0]
    return (
        f'<div class="head"><p class="small dim"><a href="attempts.html">Attempts</a> › {e(idea["id"])}</p>'
        f'<h1 style="font-size:22px">{e(idea["title"])}</h1><div class="meta">{lens(lens_key(frame), LENSES[lens_key(frame)].name + ": " + frame_detail(frame))}'
        f'<span class="chip">{e(operator_names(idea))}</span>{standing(idea["status"])}<span class="chip">rank {idea["rank"]} of {len(records.ideas)}</span></div></div>'
        + card("Where this attempt stands", stepper)
        + '<div class="row c21" style="margin-top:16px"><div class="stack">'
        + card("The idea", f'<p class="quote">{e(idea["statement"])}</p><h3>What it gave</h3><p class="quote">{e(cut(idea["result"], 520))}</p>')
        + f'<section class="card flat"><h2>Its statements</h2>{statements}</section>'
        + f'<section class="card flat"><div class="spread"><h2>Feedback on this attempt</h2><span class="small dim">{len(reviews)} looks, latest first</span></div>{feedback}'
        + (f'<div class="more">{len(reviews) - 7} earlier looks</div>' if len(reviews) > 7 else "")
        + "</section></div><div class=\"stack\">"
        + '<section class="card yours"><span class="tag">Yours to do</span><h2>Steer this attempt</h2>'
        '<div class="flex"><span class="btn">Note to Claude</span><span class="btn">Change its rank</span><span class="btn">Stop it</span></div>'
        '<p class="small dim" style="margin-top:10px">A note or a change waits for Claude in the conversation; nothing runs by itself.</p></section>'
        + card("Why it ranks here", f'<p>{e(idea["rank_reason"])}</p><h3>Next check</h3><p>{e(idea["next_check"])}</p><p class="small dim">Cost: {e(idea["next_cost"])}</p>')
        + card("Known already?", f'<p class="small">{e(idea["known"])}</p>'
               + (f'<h3>In the technique library</h3><p><a href="techniques.html">{e(technique["entry"])}</a><span class="sub small dim">{e(technique["origin"])} · {e(technique["trust"])}</span></p>' if technique else ""))
        + card("How far to trust it", '<ul class="bul small">' + "".join(f"<li>{e(line)}</li>" for line in idea["trust"]) + "</ul>")
        + "</div></div>"
    )


# ---------- statements ----------


def statements(records: Records) -> str:
    in_text = records.in_the_text()
    rows = []
    for claim in records.claims:
        row = records.status[claim["id"]]
        rows.append(
            (
                claim_ref(claim["id"], claim["id"] in in_text),
                f'{e(cut(claim["title"], 100))}<span class="sub">{e(cut(support_of(row), 110))}</span>',
                standing(word_of(row)),
                f'<span class="small">{e(row["freshness"])}</span>',
                f'<span class="small">{e(row["attack"])}</span>',
                f'<span class="small">{e(cut(row["known"], 44))}</span>',
                " ".join(idea_ref(i) for i in (claim.get("ideas") or [])) or '<span class="faint">a source</span>',
            )
        )
    return (
        '<div class="row c21">'
        + card("How far the statements are trusted", standing_bar(records)
               + '<p class="small dim" style="margin-top:8px">The standing is worked out from the checks and the looks each time; nobody types it.</p>')
        + card("In the text that waits", " ".join(claim_ref(i, True) for i in sorted(in_text, key=lambda i: int(i[1:])))
               + '<p class="small dim" style="margin-top:8px">These carry a ring wherever they appear.</p>')
        + "</div>"
        '<div class="tools"><span class="field sel">Standing: all</span><span class="field sel">From idea: all</span><span class="field grow">Search the statements…</span></div>'
        '<section class="card flat">'
        + table(("", "Statement, and what holds it", "Standing", "Checks", "Attacked?", "Known already?", "From"), rows)
        + "</section>"
    )


def statement(records: Records) -> str:
    claim = next(one for one in records.claims if one["id"] == SKETCHED_CLAIM)
    row = records.status[claim["id"]]
    proof = "".join(f"<li><b>{step['n']}</b><span>{e(step['text'])}</span></li>" for step in claim["proof"])
    holds = "".join(
        f'<li><b>{e(item["kind"])}</b> <span class="chip">{e(item["covers"])}</span>'
        + (f'<span class="sub small dim">{e(cut(item["what"], 190))}</span>' if item.get("what") else "")
        + (f'<span class="sub small">check <span class="mono">{e(item["check"])}</span></span>' if item.get("check") else "")
        + (f'<span class="sub small dim">{e(item["source"])}</span>' if item.get("source") else "")
        + "</li>"
        for item in claim["evidence"]
    )
    checks = "".join(
        f'<li class="spread"><span class="mono">{e(name)}</span><span>{chip("checked", "✓", outcome)} '
        f'<span class="small dim">{e(records.results[name]["at"][:16].replace("T", " "))}</span></span></li>'
        for name, outcome in row["checks"].items()
    )
    lean = next(check for check in records.checks if check["kind"] == "lean compile")
    reviews = records.reviews_of({claim["id"]})
    looks = "".join(
        f'<li><time>{looker(review["run"])[0]}</time><div>{who("model", looker(review["run"])[1] + ", " + review["by"])}'
        f'<span class="sub small dim">{e(cut(part_of(review), 150))}</span></div></li>'
        for review in reviews
    )
    return (
        f'<div class="head"><p class="small dim"><a href="statements.html">Statements</a> › {e(claim["id"])}</p>'
        f'<h1 style="font-size:22px">{e(claim["title"])}</h1><div class="meta">{standing(word_of(row))}'
        f'<span class="chip">checks {e(row["freshness"])}</span><span class="chip">{e(row["attack"])}</span><span class="chip">{e(row["known"])}</span>'
        f'<span>from {idea_ref(claim["ideas"][0])}</span><span class="ref in-text">used in the text</span></div></div>'
        '<div class="row c21"><div class="stack">'
        + card("The statement", f'<p class="quote">{e(claim["statement"])}</p>')
        + card("The proof, in numbered steps", f'<ol class="proof">{proof}</ol>', "a critic points at a step by its number")
        + "</div><div class=\"stack\">"
        + card("What holds it", f'<ul class="list small">{holds}</ul><h3>In one line</h3><p class="small">{e(row["support"])}</p>')
        + card("Its checks", f'<ul class="list small">{checks}</ul>')
        + card("In Lean", f'<p class="small"><span class="mono">{e(lean["file"])}</span> compiles here, with its audit of axioms.</p>'
               '<pre class="exact" style="font-size:11.5px;margin-top:8px">' + e("\n".join("theorem " + name.split(".")[-1] for name in lean["theorems"])) + "</pre>"
               '<p class="small dim" style="margin-top:6px">It covers one gate. The step from one gate to the family is by hand.</p>')
        + card("Who looked", f'<ul class="feed">{looks}</ul>', f"{len(reviews)} looks, {len(row['objections'])} open")
        + "</div></div>"
    )


# ---------- checks and sources ----------


def checks(records: Records) -> str:
    uses: dict[str, list[str]] = {}
    for claim_id, row in records.status.items():
        for name in row["checks"]:
            uses.setdefault(name, []).append(claim_id)
    seconds = sum(records.results[check["id"]]["verdict"].get("seconds", 0) for check in records.checks)
    rows = []
    for check in records.checks:
        result = records.results[check["id"]]
        rows.append(
            (
                f'<span class="mono">{e(check["id"])}</span>',
                "Lean" if check["kind"].startswith("lean") else "script",
                f'<span class="small">{e(cut(check["what"], 120))}</span>',
                " ".join(claim_ref(i) for i in uses.get(check["id"], [])) or '<span class="faint">a table others read</span>',
                f'<span class="small nw">{e(result["at"][:16].replace("T", " "))}</span>',
                chip("checked", "✓", result["verdict"]["outcome"]),
                f'{result["verdict"].get("seconds", 0):.1f} s',
            )
        )
    sources = table(
        ("Work", "Read on", "Passages kept"),
        ((e(cut(ref["work"], 150)), f'<span class="nw">{e(ref["read_on"])}</span>', str(len(ref["passages"]))) for ref in records.references),
        frozenset({2}),
    )
    return (
        '<div class="row c4">'
        f'<div class="card kpi"><b>{checks_pass(records)} / {len(records.checks)}</b><span>checks pass</span></div>'
        f'<div class="card kpi"><b>{"all" if all_fresh(records) else "some"}</b><span>{"up to date" if all_fresh(records) else "out of date"}</span>'
        "<small>a check goes out of date when a file it read changes</small></div>"
        f'<div class="card kpi"><b>{seconds / 60:.0f} min</b><span>to run them all again</span></div>'
        f'<div class="card kpi"><b>{len(records.references)}</b><span>sources opened</span><small>nothing is cited from memory</small></div></div>'
        '<div class="tools"><span class="btn">Run what is out of date</span><span class="btn">Run all again</span><span class="grow"></span>'
        '<span class="small dim">Running is Claude\'s work; the buttons ask for it</span></div>'
        '<section class="card flat"><h2>Checks</h2>'
        + table(("Check", "Kind", "What it settles", "Holds up", "Last run", "Result", "Took"), rows, frozenset({6}), "checks")
        + "</section>"
        + f'<section class="card flat" style="margin-top:16px"><div class="spread"><h2>Sources opened</h2><span class="small dim">each downloaded, read, and a passage kept</span></div>{sources}</section>'
    )


# ---------- feedback ----------


def feedback(records: Records) -> str:
    responses = records.colleagues["responses"]
    taken = sum(1 for row in responses if row["taken"] == "taken")
    critics = [review for review in records.reviews if review["by"] == "critic"]
    reviews = sorted(records.reviews, key=lambda review: review["run"], reverse=True)
    raised = [(review, point) for review in reviews for point in review.get("objections") or []]
    quiet = [review for review in reviews if not review.get("objections")]
    settled = all(point.get("state") == "answered" for _, point in raised)
    points_raised = table(
        ("When", "Who", "On", "The point", "What became of it"),
        (
            (
                f'<span class="nw small">{looker(review["run"])[0]}</span>',
                who("model", f'{looker(review["run"])[1]}, {review["by"]}'),
                claim_ref(review["claim"]),
                f'<span class="small">{e(cut(plain(point["text"]), 200))}</span>',
                f'{chip("checked", "✓", point["state"])}<span class="sub">{e(cut(plain(point["answer"]), 150))}</span>',
            )
            for review, point in raised
        ),
    )
    looks = table(
        ("When", "Who", "On", "What was looked at", "Found"),
        (
            (
                f'<span class="nw small">{looker(review["run"])[0]}</span>',
                who("model", f'{looker(review["run"])[1]}, {review["by"]}'),
                claim_ref(review["claim"]),
                f'<span class="small">{e(cut(part_of(review), 150))}</span>',
                '<span class="dim">nothing</span>',
            )
            for review in quiet[:5]
        ),
    )
    suggestions = table(
        ("Point", "Taken?", "New?", "What became of it"),
        (
            (
                point_label(row["point"]),
                chip("checked", "✓", "taken") if row["taken"] == "taken" else chip("idea", "–", "not taken"),
                f'<span class="small">{e(row.get("novelty", ""))}</span>',
                f'<span class="small">{e(cut(plain(row["why"]), 210))}</span>',
            )
            for row in responses[:7]
        ),
    )
    return (
        '<div class="row c4">'
        f'<div class="card kpi"><b>{len(critics)}</b><span>looks by critics</span><small>a critic sees only the statement it is given</small></div>'
        f'<div class="card kpi"><b>{len(responses)}</b><span>points from colleagues</span><small>{taken} taken, {len(responses) - taken} not · their agreement never raises trust</small></div>'
        f'<div class="card kpi"><b>{open_objections(records)}</b><span>objections still open</span><small>every point was tested before anything changed</small></div>'
        '<div class="card kpi"><b>0</b><span>replies from the hub</span><small>nothing is posted yet</small></div></div>'
        '<div class="tools"><span class="seg"><span class="on">All</span><span>Critics</span><span>Colleagues</span><span>The hub</span><span>Yours</span></span>'
        '<span class="field sel">Statement: all</span><span class="grow"></span><span class="btn go">Add a note for Claude</span></div>'
        f'<section class="card flat"><div class="spread"><h2>Looks that raised a point</h2><span class="small dim">{len(raised)} points from {len(reviews)} looks'
        f'{"; every one is answered" if settled else ""}</span></div>{points_raised}</section>'
        f'<section class="card flat" style="margin-top:16px"><div class="spread"><h2>Looks that found nothing</h2><span class="small dim">{len(quiet)} looks, latest first</span></div>{looks}'
        f'<div class="more">{len(quiet) - 5} earlier looks</div></section>'
        f'<section class="card flat" style="margin-top:16px"><div class="spread"><h2>Colleague round 1: what they suggested</h2>'
        f'<span class="small dim">Fable 5.2 and Opus 5.5, shown the log and the ideas</span></div>{suggestions}<div class="more">{len(responses) - 7} more points</div></section>'
        '<div class="row c2" style="margin-top:16px">'
        + card("From the hub", '<p class="dim">Nothing yet. Replies and verdicts will show here once the text is posted.</p>')
        + '<section class="card yours"><span class="tag">Yours</span><h2>Your notes</h2><p class="dim">None yet. A note you leave here is read by Claude at the start of its next turn, and answered here.</p></section>'
        + "</div>"
    )


# ---------- texts ----------


def text(records: Records) -> str:
    states = ["done"] * 8 + ["hold", "done"]
    ready = "".join(
        f'<li class="{state}"><span class="n">{"✓" if state == "done" else "…"}</span><div>{e(condition)}'
        + ('<small>when the hub is back</small>' if state == "hold" else "")
        + "</div></li>"
        for state, condition in zip(states, records.ready_when, strict=False)
    )
    sentences = table(
        ("#", "The sentence, in short", "Statement", "Word", "What holds it"),
        (
            (
                row["n"],
                f'<span class="small">{e(cut(row["sentence"], 150))}</span>',
                f'<span class="small">{e(cut(row["claim"], 44))}</span>',
                f'<span class="small">{e(cut(row["word"], 44))}</span>',
                f'<span class="small dim">{e(cut(row["holds"], 150))}</span>',
            )
            for row in records.sentences
        ),
    )
    points = table(
        ("The point", "Look", "Did it stand?", "What changed"),
        ((f'<span class="small">{e(cut(row["point"], 130))}</span>', f'<span class="small mono">{e(row["look"].replace("`", ""))}</span>', e(row["stood"]), f'<span class="small dim">{e(cut(row["changed"], 150))}</span>') for row in records.points),
    )
    listing = (
        f'<li><b>The answer, second trial</b><span class="sub small">{chip("wait", "◌", "your yes · waits for the hub")}</span></li>'
        '<li class="dim">The answer, first trial<span class="sub small">not posted · replaced by the second</span></li>'
        '<li class="dim">An earlier draft finding<span class="sub small">never approved · on hold</span></li>'
    )
    return (
        '<div class="row c12"><div class="stack">'
        + card("Texts of this opening", f'<ul class="list">{listing}</ul>')
        + card("Ready when", f'<ol class="vsteps">{ready}</ol>', "9 of 10")
        + card("What it answers", outside("From the hub", records.question))
        + "</div><div class=\"stack\">"
        + '<p class="note"><b>You said yes to this exact text on 30 Dec, 22:28.</b> It has not changed since. It goes when the hub is back, after one fresh look at the question. '
        "If the question has changed by then, nothing is posted and Claude reports.</p>"
        + card("The text, exactly as it would go", f'<pre class="exact">{e(records.text)}</pre>', f"{count(len(records.text))} of 2,000 characters")
        + '<section class="card yours"><span class="tag">Yours</span><h2>Your word on this text</h2>'
        '<div class="flex"><span class="btn dis">Yes, post it (given 30 Dec)</span><span class="btn">Take my yes back</span><span class="btn">Note to Claude</span></div></section>'
        + "</div></div>"
        + f'<section class="card flat"><div class="spread"><h2>Each sentence, and how we know it</h2><span class="small dim">{len(records.sentences)} sentences</span></div>{sentences}</section>'
        + f'<section class="card flat" style="margin-top:16px"><div class="spread"><h2>What the looks found, and what became of each point</h2><span class="small dim">{len(records.points)} points, all by Opus 5.5</span></div>{points}</section>'
    )
