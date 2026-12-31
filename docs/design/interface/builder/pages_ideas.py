"""The ideas of one opening: the ranked lists, where they came from, how far each got, and one idea."""

from __future__ import annotations

from data import DEAD_END, STAGES, Records, Row, domain_key, operator_names, picture, plain, source
from drawings import descent
from parts import (
    SKETCHED_IDEA,
    TRUST_CSS,
    act,
    acts,
    can,
    card,
    claim_ref,
    domain,
    domains_of,
    e,
    example,
    flat,
    head,
    idea_ref,
    legend,
    note_act,
    raised_table,
    reading,
    stage,
    stepper,
    table,
    trust,
)

VIEWS = (("ranked", "Ranked", "ideas.html"), ("descent", "Where they came from", "idea-map.html"), ("board", "How far each got", "idea-board.html"))
LANE_NOTES = {
    "no statement yet": "an idea, or tried in the run, with nothing written down to check",
    "worked out by hand": "a statement with its proof in numbered steps",
    "checked by machine": "a script or a Lean file passes, at least for a part",
    "looked at": "another model was shown a statement and tried to break it",
    "in a text": "a text rests on it; it goes only with your yes",
    "on the hub": "posted, with what the hub answered",
}
METER_KEY = "The five boxes fill as an idea gets further: worked out by hand, checked by machine, looked at, in a text, on the hub."


def view_switch(current: str) -> str:
    return '<span class="seg">' + "".join(f'<a class="{"on" if key == current else ""}" href="{href}">{label}</a>' for key, label, href in VIEWS) + "</span>"


def cost_of(records: Records, idea: Row) -> str:
    word = idea["next_cost"]
    return f'<b>{e(word)}</b>: {e(records.readings["cost"][word])}'


def claim_chip(records: Records, claim_id: str) -> str:
    """A statement's name with the square of how far it is trusted."""
    word = records.trust_of(claim_id)
    return f'<span class="chip trust" title="{e(word)}"><i class="f-{TRUST_CSS[word]}"></i>{e(claim_id)}</span>'


def the_idea(records: Records, idea: Row) -> str:
    return (
        f'{idea_ref(idea["id"])} <b>{e(idea["title"])}</b>'
        f'<span class="sub">{reading(records.readings["ideas"][idea["id"]]["plain"])}</span>'
        f'<span class="sub">{domains_of(idea, names=True)} · by {e(operator_names(idea))}</span>'
    )


def how_far(records: Records, idea: Row) -> str:
    in_text = records.in_the_text()
    refs = " ".join(claim_ref(claim["id"], claim["id"] in in_text) for claim in records.claims_of(idea["id"]))
    return stage(records.stage_of(idea)) + (f'<span class="sub">{refs}</span>' if refs else "")


def ideas(records: Records) -> str:
    work, in_text, closed = records.ranked()
    to_do = table(
        ("Rank", "The idea", "If it holds", "Next check, and what it costs", "Known already?", "How far it got", "Yours"),
        (
            (
                str(idea["rank"]),
                the_idea(records, idea),
                f'{reading(records.readings["ideas"][idea["id"]]["gain"])}<span class="sub">Why this rank: {e(idea["rank_reason"])}</span>',
                f'{e(idea["next_check"])}<span class="sub">{cost_of(records, idea)}</span>',
                f'<span class="small">{e(plain(idea["known"]))}</span>',
                how_far(records, idea),
                '<span class="btn small">▲</span> <span class="btn small">▼</span>',
            )
            for idea in work
        ),
        css="ranked",
    )
    resting = table(
        ("Rank", "The idea", "Its statements", "In which text", "Still to do"),
        (
            (
                str(idea["rank"]),
                the_idea(records, idea),
                how_far(records, idea),
                '<a href="text.html">The answer, second trial</a><span class="sub">your yes, 30 Dec; waits for the hub</span>',
                f'{e(idea["next_check"])}',
            )
            for idea in in_text
        ),
    )
    kept = table(
        ("Rank", "The idea", "What became of it", "Why it is kept"),
        (
            (
                str(idea["rank"]),
                the_idea(records, idea),
                stage(DEAD_END) if records.stage_of(idea) == DEAD_END else 'filed in the <a href="techniques.html">technique library</a>' + f'<span class="sub">{how_far(records, idea)}</span>',
                e(idea["rank_reason"]),
            )
            for idea in closed
        ),
    )
    scale = records.readings["cost"]
    return (
        head("Ideas", f"{len(records.ideas)} ideas from run 1. Rank 1 is where Claude would spend the next effort; the order is yours to change.")
        + f'<div class="tools">{view_switch("ranked")}<span class="field sel">Domain: all</span><span class="field sel">How far: any</span>'
        '<span class="field grow">Search the ideas…</span></div>'
        '<div class="row c21"><p class="note"><b>How the order is made.</b> Claude sets what is gained if an idea holds against what its next check costs. '
        "Both are written on every row, so you can disagree. Move a row with the arrows and the order is yours: the row is marked “moved by you”, "
        "the move shows under your requests, and Claude works from the top. An idea that is already in a text, or filed, is not ranked for effort and sits in its own list below.</p>"
        f'<p class="note"><b>Cost</b>, in Claude\'s working time. Small: {e(scale["small"])}. Medium: {e(scale["medium"])}. Large: {e(scale["large"])}. '
        f'<span class="faint">{e(records.readings["cost_note"])}</span></p></div>'
        + flat(f"To work on · {len(work)}", "by rank", to_do)
        + '<div class="gap"></div>'
        + flat(f"In a text · {len(in_text)}", "a ring marks a statement the text uses", resting)
        + '<div class="gap"></div>'
        + flat(f"Filed or closed · {len(closed)}", "kept with the reason; a dead end is a result too", kept)
        + '<p class="small dim gap">Lines marked “Claude\'s reading” were written by Claude to say an idea in plain words. Nobody has checked them, and they are not part of the records.</p>'
    )


def idea_descent(records: Records) -> str:
    return (
        head("Ideas", "Where each idea came from. An arrow runs from the idea a step started from; most steps started from the question itself.")
        + f'<div class="tools">{view_switch("descent")}<span class="field sel">Run 1</span><span class="grow"></span>'
        '<span class="small dim">Pointing at an idea shows its full name; pressing it opens the idea</span></div>'
        f'<section class="card">{descent(records)}'
        f'<p class="small dim" style="margin-top:12px">{METER_KEY} A dashed box is a dead end. '
        "The black tags are the domains an idea borrowed a picture from; the line under its name is the exploration technique that made it.</p>"
        '<p class="small" style="margin-top:6px">One chain is three steps long: R-2, then R-3, then R-4, the idea ranked first. '
        "Everything else came straight from the question, so the run went wide more than deep. The run's log records what each step started from; "
        "nothing in this drawing is added by hand.</p></section>"
    )


def tile(records: Records, idea: Row) -> str:
    claims = records.claims_of(idea["id"])
    looks = len(records.reviews_of({claim["id"] for claim in claims}))
    tag = "a" if idea["id"] == SKETCHED_IDEA else "div"
    href = ' href="idea.html"' if tag == "a" else ""
    marks = " ".join(claim_chip(records, claim["id"]) for claim in claims)
    untouched = " · not worked on" if records.stage_of(idea) == STAGES[0] else ""
    return (
        f'<{tag} class="tile"{href}><div class="spread"><span class="ref">{e(idea["id"])}</span><span>{domains_of(idea)}</span></div>'
        f'<b>{e(idea["title"])}</b><div class="flex">{marks}</div>'
        f'<div class="foot">rank {idea["rank"]} · {looks} looks{untouched}</div></{tag}>'
    )


def idea_board(records: Records) -> str:
    lanes: dict[str, list[str]] = {name: [] for name in STAGES[1:]}
    closed = []
    for idea in records.ideas:
        word = records.stage_of(idea)
        if word == DEAD_END:
            closed.append(tile(records, idea))
        else:
            lanes[STAGES[1] if word == STAGES[0] else word].append(tile(records, idea))
    columns = " ".join("minmax(0,1fr)" if tiles else "minmax(0,.5fr)" for tiles in lanes.values())
    board = "".join(
        f'<div class="lane {"" if tiles else "empty"}"><h3><span>{e(name.capitalize())}</span><span>{len(tiles)}</span></h3>'
        f'<p>{e(LANE_NOTES[name])}</p>{"".join(tiles)}</div>'
        for name, tiles in lanes.items()
    )
    marks = legend((f"f-{css}", word) for word, css in TRUST_CSS.items())
    return (
        head("Ideas", "The attempts: how far the work on each idea got. A card sits in the furthest column any of its statements has reached; the squares say how far each statement is trusted.")
        + f'<div class="tools">{view_switch("board")}<span class="field sel">Domain: all</span><span class="grow"></span>{marks}</div>'
        f'<div class="board" style="grid-template-columns:{columns}">{board}</div>'
        '<div class="row c12 gap">'
        + card("Closed", "".join(closed) + '<p class="small dim">A dead end is kept with its reason.</p>')
        + card(
            "Reading the board",
            '<p class="small">A column is a stage, not a verdict: an idea that was looked at can still rest on statements that are only partly checked. '
            "The squares on each card show that. Nothing is on the hub yet: the one text that is ready waits for the hub to come back.</p>",
        )
        + "</div>"
    )


def idea(records: Records) -> str:
    one = records.idea(SKETCHED_IDEA)
    claims = records.claims_of(one["id"])
    ids = {claim["id"] for claim in claims}
    in_text = records.in_the_text()
    reviews = sorted(records.reviews_of(ids), key=lambda review: review["run"], reverse=True)
    raised = [(review, point) for review in reviews for point in review.get("objections") or []]
    check_ids = sorted({name for claim_id in ids for name in records.status[claim_id]["checks"]})
    made_at = next((step["n"] for step in records.run_steps if one["id"] in step["ideas"]), 0)
    steps = (
        ("done", "Idea", f"run 1, step {made_at}"),
        ("done", "Worked out by hand", f"{len(claims)} statements"),
        ("done", "Checked by machine", f"{len(check_ids)} checks pass"),
        ("done", "Looked at", f"{len(reviews)} looks, {len(raised)} points raised"),
        ("done", "In a text", "your yes, 30 Dec"),
        ("hold", "On the hub", "waits: the hub is off"),
    )
    statements = table(
        ("", "Statement", "How far trusted", "Looks", "Its checks"),
        (
            (
                claim_ref(claim["id"], claim["id"] in in_text),
                e(claim["title"]),
                trust(records.trust_of(claim["id"])),
                str(len(records.reviews_of({claim["id"]}))),
                f'<span class="small mono">{e(", ".join(records.status[claim["id"]]["checks"]) or "none")}</span>',
            )
            for claim in claims
        ),
        frozenset({3}),
    )
    points = raised_table(raised)
    technique = next((row for row in records.techniques if row["entry"] == "similarity-variable"), None)
    frame = one["frames"][0]
    filed = (
        f'<h3>In the technique library</h3><p><a href="techniques.html">{e(technique["entry"])}</a>'
        f'<span class="sub">{e(technique["origin"])}</span></p>'
        if technique
        else ""
    )
    quiet = len(reviews) - len({id(review) for review, _ in raised})
    return (
        '<div class="head"><p class="back"><a href="ideas.html">Ideas</a> › one idea</p>'
        f'<h1>{e(one["title"])}</h1><p class="lead">{reading(records.readings["ideas"][one["id"]]["plain"])}</p>'
        f'<div class="meta"><span class="ref">{e(one["id"])}</span>{domain(domain_key(frame), source(domain_key(frame)).name + ": " + picture(frame))}'
        f'<span class="chip">by {e(operator_names(one))}</span>{stage(records.stage_of(one))}<span class="chip">rank {one["rank"]} of {len(records.ideas)}</span></div></div>'
        + card("The attempt on this idea, stage by stage", stepper(steps))
        + '<div class="row c21 gap"><div class="stack">'
        + card("The idea, as recorded", f'<p class="quote">{e(one["statement"])}</p><h3>What it gave</h3><p class="quote">{e(one["result"])}</p>')
        + flat("Its statements", "a ring marks a statement the text uses", statements)
        + flat(
            "Feedback on this idea",
            f"{len(reviews)} looks at its statements",
            points if raised else '<p class="small dim" style="padding:0 18px 14px">No look raised a point.</p>',
            f'{quiet} looks found nothing. <a href="feedback.html">All feedback on this opening</a>',
        )
        + "</div><div class=\"stack\">"
        + can(
            "Steer this idea",
            acts(
                note_act("Idea " + SKETCHED_IDEA, "A question or a steer about this idea. It goes to Claude with your answers and is answered on this page."),
                act("Move it in the ranking", "Up or down. The order becomes yours and Claude works from the top."),
                act("Stop it", "It moves to “Filed or closed” with your reason. Its statements stay, and a text that rests on it is flagged for you. Nothing is deleted."),
            ),
        )
        + card(
            "Your requests on this idea",
            '<ul class="list small"><li><b>A note of yours, in your words</b>'
            '<span class="sub">31 Dec, 09:31 · answered: Claude\'s answer shows here in a few lines, with the statement or the check it rests on.</span></li></ul>',
            example(),
        )
        + card(
            "Why it ranks here",
            f'<p>{e(one["rank_reason"])}</p><h3>If it holds</h3><p>{reading(records.readings["ideas"][one["id"]]["gain"])}</p>'
            f'<h3>Next check</h3><p>{e(one["next_check"])}</p><p class="small dim">Cost: {cost_of(records, one)}</p>',
        )
        + card("Known already?", f'<p class="small">{e(plain(one["known"]))}</p>{filed}')
        + card("How far to trust it", '<ul class="bul small">' + "".join(f"<li>{e(line)}</li>" for line in one["trust"]) + "</ul>")
        + "</div></div>"
    )
