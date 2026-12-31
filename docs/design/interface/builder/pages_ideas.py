"""The ideas of one opening: the ranked lists, where they came from, how far each got, and one idea."""

from __future__ import annotations

from data import (
    DEAD_END,
    NAMES,
    STAGES,
    TRUST_WORDS,
    Records,
    Row,
    domain_key,
    operator_names,
    picture,
    plain,
    source,
)
from drawings import path_map
from parts import (
    ASKS_WHY,
    AT_ONCE,
    ON_SEND,
    SKETCHED_IDEA,
    TRUST_CSS,
    act,
    acts,
    can,
    card,
    check_name,
    claim_ref,
    domain,
    domains_of,
    e,
    example,
    first_sentence,
    flat,
    flat_fold,
    head,
    idea_ref,
    legend,
    note_act,
    raised_table,
    reading,
    reading_head,
    stage,
    stepper,
    table,
    trust,
    waits,
    with_refs,
)

VIEWS = (("ranked", "Ranked", "ideas.html"), ("descent", "Map", "idea-map.html"), ("board", "Attempts", "idea-board.html"))
LANE_NOTES = {
    "no statement yet": "an idea, or tried in the run, with nothing written down to check",
    "written as a statement": "a statement with its proof in numbered steps",
    "a check passes": "a script or a Lean file passes, at least for a part",
    "looked at": "another model was shown a statement and tried to break it",
    "in a text": "a text rests on it; it goes only with your yes",
    "on the hub": "posted, with what the hub answered",
}


def view_switch(current: str) -> str:
    return '<span class="seg">' + "".join(f'<a class="{"on" if key == current else ""}" href="{href}">{label}</a>' for key, label, href in VIEWS) + "</span>"


def cost_of(records: Records, idea: Row) -> str:
    """What an idea's next check costs: the record's word, and beside it the unit Claude proposes for the word."""
    word = idea["next_cost"]
    return f'<b>{e(word)}</b> <span class="small dim">{e(records.readings["cost"][word])}</span>'


def claim_chip(records: Records, claim_id: str) -> str:
    """A statement's number with the dot of how far it is trusted."""
    word = records.trust_of(claim_id)
    return f'<span class="chip trust" title="{e(word)}"><i class="f-{TRUST_CSS[word]}"></i>{e(claim_id)}</span>'


def the_idea(records: Records, idea: Row) -> str:
    """An idea as the subject of a row: its name, what it says in plain words, and where it came from."""
    return (
        f'{idea_ref(idea["id"], bare=True)} <b>{e(NAMES[idea["id"]])}</b>'
        f'<span class="sub">{reading(records.readings["ideas"][idea["id"]]["plain"], "")}</span>'
        f'<span class="sub">{domains_of(idea, names=True)} · by {e(operator_names(idea))}</span>'
    )


def how_far(records: Records, idea: Row) -> str:
    in_text = records.in_the_text()
    refs = " ".join(claim_ref(claim["id"], claim["id"] in in_text, bare=True) for claim in records.claims_of(idea["id"]))
    return stage(records.stage_of(idea)) + (f'<span class="sub">its statements: {refs}</span>' if refs else "")


def place_of(records: Records, idea: Row) -> str:
    """Where an idea stands in the order of work: its place among those to work on, or why it has none."""
    work, in_text, _ = records.ranked()
    if idea in work:
        return f"ranked {work.index(idea) + 1} of {len(work)}"
    return "in a text, not ranked" if idea in in_text else "filed or closed, not ranked"


def named(idea: Row) -> str:
    """An idea in a list: its name, and under it where its picture came from and the technique that made it."""
    return (
        f'{idea_ref(idea["id"], bare=True)} <b>{e(NAMES[idea["id"]])}</b>'
        f'<span class="sub">{domains_of(idea, names=True)} · by {e(operator_names(idea))}</span>'
    )


def ideas(records: Records) -> str:
    work, in_text, closed = records.ranked()
    came_from = {idea_id: step["from"] for step in records.run_steps for idea_id in step["ideas"]}

    def started(idea: Row) -> str:
        return f'started from {idea_ref(came_from[idea["id"]])}' if came_from.get(idea["id"]) else "started from the question itself"

    to_do = table(
        ("", reading_head("The idea"), reading_head("Why it stands here, and what is gained if it holds", "the gain is Claude’s reading"), "The next check, and its cost", "How far it got", "Yours"),
        (
            (
                f'<b class="place">{place}</b>',
                the_idea(records, idea) + f'<span class="sub">{started(idea)}</span>',
                with_refs(plain(idea["rank_reason"])) + f'<span class="sub"><b>If it holds:</b> {e(records.readings["ideas"][idea["id"]]["gain"])}</span>',
                f'{cost_of(records, idea)}<span class="sub">{e(first_sentence(idea["next_check"]))}</span>',
                how_far(records, idea),
                '<span class="btn small">▲</span> <span class="btn small">▼</span>',
            )
            for place, idea in enumerate(work, start=1)
        ),
        css="ranked",
    )
    resting = table(
        ("The idea", "Its statements", "In which text", "Still to do"),
        (
            (
                named(idea),
                how_far(records, idea),
                '<a href="text.html">The answer, second trial</a><span class="sub">your yes, 30 Dec; waits for the hub</span>',
                e(first_sentence(idea["next_check"])),
            )
            for idea in in_text
        ),
    )
    kept = table(
        ("The idea", "What became of it", "Why it is kept"),
        (
            (
                named(idea),
                stage(DEAD_END)
                if records.stage_of(idea) == DEAD_END
                else 'filed under <a href="techniques.html">Known techniques</a><span class="sub">the record does not name the entry</span>' + f'<span class="sub">{how_far(records, idea)}</span>',
                with_refs(plain(idea["rank_reason"])),
            )
            for idea in closed
        ),
    )
    return (
        head("Ideas", f"{len(records.ideas)} ideas from run 1. Number 1 is where Claude would spend the next effort; the order is yours to change.")
        + f'<div class="tools">{view_switch("ranked")}<span class="field sel">Domain: all</span><span class="field sel">Stage reached: any</span>'
        '<span class="field grow">Search the ideas…</span></div>'
        + flat(
            f"To work on · {len(work)}",
            "in the order Claude would take them, each with its reason",
            to_do,
            more="The order sets what is gained if an idea holds against what its next check costs; both are on every row, so you can disagree. "
            "Move a row with the arrows and the order is yours: Claude works from the top. " + ON_SEND + " "
            f'Only one idea has a page of its own in these sketches: {idea_ref(SKETCHED_IDEA)}.'
            '<div class="movedrow"><span class="tag sketchy">Example</span> A row you moved looks like this, at its new place, until Claude has picked the move up: '
            f'<b class="place">4</b> {idea_ref(work[4]["id"])} {waits("moved by you")} <span class="btn small quiet">Put it back</span></div>',
        )
        + '<div class="gap"></div>'
        + flat(f"In a text · {len(in_text)}", "not ranked: the work on it is done for now", resting)
        + '<div class="gap"></div>'
        + flat(f"Filed or closed · {len(closed)}", "not ranked; kept with the reason, and a dead end is a result too", kept)
    )


def idea_descent(records: Records) -> str:
    with_statement = [idea for idea in records.ideas if records.claims_of(idea["id"])]
    in_text = records.in_the_text()
    reached = [idea for idea in with_statement if any(claim["id"] in in_text for claim in records.claims_of(idea["id"]))]
    return (
        head("Ideas", "The map of run 1, left to right: the domain an idea borrowed from, the idea, the statements it became, and the text that rests on them.")
        + f'<div class="tools">{view_switch("descent")}<span class="field sel">Run 1</span><span class="grow"></span>'
        '<span class="small dim">An underlined idea opens</span></div>'
        '<section class="card">'
        f'<p class="small" style="margin-bottom:12px"><b>{len(records.ideas)} ideas, {len(with_statement)} with a statement, {len(reached)} in the text.</b> '
        "A line that stops is work that stopped there. An idea between two domains borrowed from both. A grey box is a dead end. "
        "The dot on a statement says how far it is trusted, and a dark outline means the text rests on it.</p>"
        + legend((f"f-{TRUST_CSS[word]}", word) for word in TRUST_WORDS if any(records.trust_of(claim["id"]) == word for claim in records.claims))
        + '<div style="height:12px"></div>'
        + path_map(records, {SKETCHED_IDEA: "idea.html"})
        + "</section>"
    )


def tile(records: Records, idea: Row, reason: bool = False) -> str:
    """An idea as a card on the board. A closed one says why it was closed."""
    claims = records.claims_of(idea["id"])
    looks = len(records.reviews_of({claim["id"] for claim in claims}))
    tag = "a" if idea["id"] == SKETCHED_IDEA else "div"
    href = ' href="idea.html"' if tag == "a" else ""
    marks = " ".join(claim_chip(records, claim["id"]) for claim in claims)
    untouched = " · not worked on" if records.stage_of(idea) == STAGES[0] else ""
    foot = with_refs(plain(idea["rank_reason"])) if reason else f"{e(place_of(records, idea))} · {looks} looks{untouched}"
    return (
        f'<{tag} class="tile"{href}><div class="spread"><span class="ref">{e(idea["id"])}</span><span>{domains_of(idea)}</span></div>'
        f'<b>{e(NAMES[idea["id"]])}</b><div class="flex">{marks}</div>'
        f'<div class="foot">{foot}</div></{tag}>'
    )


def idea_board(records: Records) -> str:
    lanes: dict[str, list[str]] = {name: [] for name in STAGES[1:]}
    _, _, closed = records.ranked()
    for idea in records.ideas:
        if idea not in closed:
            word = records.stage_of(idea)
            lanes[STAGES[1] if word == STAGES[0] else word].append(tile(records, idea))
    columns = " ".join("minmax(0,1fr)" if tiles else "minmax(0,.5fr)" for tiles in lanes.values())
    board = "".join(
        f'<div class="lane {"" if tiles else "empty"}"><h3><span>{e(name.capitalize())}</span><span>{len(tiles)}</span></h3>'
        f'<p>{e(LANE_NOTES[name])}</p>{"".join(tiles)}</div>'
        for name, tiles in lanes.items()
    )
    marks = legend((f"f-{css}", word) for word, css in TRUST_CSS.items() if any(records.trust_of(claim["id"]) == word for claim in records.claims))
    shut = "".join(f"<div>{tile(records, idea, reason=True)}</div>" for idea in closed)
    return (
        head("Ideas", "The attempts: how far the work on each idea got. A card sits in the furthest column any of its statements has reached; the dots say how far each statement is trusted. "
             "The work places a card, so a card cannot be dragged; an underlined one opens.")
        + f'<div class="tools">{view_switch("board")}<span class="field sel">Domain: all</span><span class="grow"></span>{marks}</div>'
        f'<div class="board" style="grid-template-columns:{columns}">{board}</div>'
        '<div class="row c21 gap">'
        + card(f"Filed or closed · {len(closed)}", f'<div class="row c2" style="margin:0">{shut}</div>', "each with the reason it is kept")
        + card(
            "Reading the columns",
            '<p class="small">A column is a stage, not a verdict: an idea that was looked at can still rest on statements that are only partly checked. '
            "The dots on each card show that. Nothing is on the hub yet: the one text that is ready waits for the hub to come back.</p>",
        )
        + "</div>"
    )


def idea(records: Records) -> str:
    one = records.idea(SKETCHED_IDEA)
    work, in_text_ideas, _ = records.ranked()
    claims = records.claims_of(one["id"])
    ids = {claim["id"] for claim in claims}
    in_text = records.in_the_text()
    reviews = sorted(records.reviews_of(ids), key=lambda review: review["run"], reverse=True)
    raised = [(review, point) for review in reviews for point in review.get("objections") or []]
    check_ids = sorted({name for claim_id in ids for name in records.status[claim_id]["checks"]})
    made_at = next((step["n"] for step in records.run_steps if one["id"] in step["ideas"]), 0)
    steps = (
        ("done", "Idea", f"run 1, step {made_at}"),
        ("done", "Written as a statement", f"{len(claims)} statements"),
        ("done", "A check passes", f"{len(check_ids)} checks pass"),
        ("done", "Looked at", f"{len(reviews)} looks, {len(raised)} points raised"),
        ("done", "In a text", "your yes, 30 Dec"),
        ("hold", "On the hub", "waits: the hub is off"),
    )
    statements = table(
        ("", "Statement", "How far trusted", "Looks", "Its checks"),
        (
            (
                claim_ref(claim["id"], claim["id"] in in_text, bare=True),
                e(NAMES[claim["id"]]),
                trust(records.trust_of(claim["id"])),
                str(len(records.reviews_of({claim["id"]}))),
                "".join(f"<div>{check_name(name)}</div>" for name in records.status[claim["id"]]["checks"]) or '<span class="faint">none</span>',
            )
            for claim in claims
        ),
        frozenset({3}),
    )
    technique = next((row for row in records.techniques if row["entry"] == "similarity-variable"), None)
    frame = one["frames"][0]
    filed = (
        f'<h3>Filed under Known techniques</h3><p><a href="technique.html">{e(technique["entry"].replace("-", " ").capitalize())}</a>'
        f'<span class="sub">{e(technique["origin"])}</span></p>'
        if technique
        else ""
    )
    quiet = len(reviews) - len({id(review) for review, _ in raised})
    ranked = one in work
    steer = [note_act("Idea " + SKETCHED_IDEA, "A question or a steer about this idea. It goes to Claude with your answers and is answered on this page.")]
    if ranked:
        steer.append(act("Move it in the ranking", "Up or down. The order becomes yours and Claude works from the top.", then=ON_SEND))
    steer.append(
        act(
            "Stop it",
            "It moves to “Filed or closed” with your reason. Its statements stay, and a text that rests on it is flagged for you: the text is not withdrawn by this. Nothing is deleted.",
            then=ASKS_WHY + " " + AT_ONCE,
        )
    )
    notes = [line for line in one["trust"] if not line.startswith("typed ")]
    return (
        f'<div class="head"><h1>{e(NAMES[one["id"]])}</h1><p class="lead">{reading(records.readings["ideas"][one["id"]]["plain"])}</p>'
        f'<p class="small dim" style="margin-top:4px">Its title in the record: {e(one["title"])}</p>'
        f'<div class="meta"><span class="ref">{e(one["id"])}</span>{domain(domain_key(frame), source(domain_key(frame)).name + ": " + picture(frame))}'
        f'<span class="chip">by {e(operator_names(one))}</span>{stage(records.stage_of(one))}'
        + (f'<span class="chip">{e(place_of(records, one))}</span>' if ranked else "")
        + "</div></div>"
        + card("The attempt on this idea, stage by stage", stepper(steps), f'<a href="exploration.html#step-{made_at}">step {made_at} of run 1, in the log</a>')
        + '<div class="row c21 gap"><div class="stack">'
        + flat("Its statements", "a ring marks a statement the text uses", statements)
        + flat(
            "Feedback on this idea",
            f"{len(reviews)} looks at its statements",
            raised_table(raised) if raised else '<p class="small dim" style="padding:0 18px 14px">No look raised a point.</p>',
            f'{quiet} looks found nothing. <a href="feedback.html">All feedback on this opening</a>',
        )
        + flat_fold(
            "The idea, as recorded",
            "its statement, what it gave and its limits, from the record of ideas",
            f'<div style="padding:14px 18px"><p class="quote">{e(plain(one["statement"]))}</p><h3>What it gave</h3><p class="quote">{e(plain(one["result"]))}</p>'
            '<h3>Its limits, as the record notes them</h3><ul class="bul small">' + "".join(f"<li>{e(plain(line))}</li>" for line in notes) + "</ul>"
            '<p class="small dim" style="margin-top:8px">These are notes. How far each statement is trusted is the word beside it under “Its statements”, which is worked out from the checks.</p></div>',
        )
        + "</div><div class=\"stack\">"
        + can("Steer this idea", acts(*steer))
        + card(
            "Your requests on this idea",
            '<ul class="list small"><li><b>A note of yours, in your words</b>'
            '<span class="sub">31 Dec, 09:31 · answered: Claude\'s answer shows here in a few lines, with the statement or the check it rests on.</span></li></ul>',
            example(),
        )
        + card(
            "Why it stands where it does" if ranked else "Why it is in the text" if one in in_text_ideas else "Why it is kept",
            f'<p>{with_refs(plain(one["rank_reason"]))}</p><h3>If it holds</h3><p>{reading(records.readings["ideas"][one["id"]]["gain"])}</p>'
            f'<h3>Next check</h3><p>{e(plain(one["next_check"]))}</p><p class="small dim">Cost: {cost_of(records, one)}</p>',
        )
        + card("Known already?", f'<p class="small">{e(plain(one["known"]))}</p>{filed}')
        + "</div></div>"
    )
