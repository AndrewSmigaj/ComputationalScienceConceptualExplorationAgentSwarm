"""The hub: its board, its directions, and one question on it. Everything the hub says was written by other accounts."""

from __future__ import annotations

from data import DOMAINS, Records, Row
from pages_method import RUN_GLOSS
from parts import (
    NEW_QUESTION,
    act,
    acts,
    bar,
    card,
    chip,
    count,
    e,
    flat,
    head,
    hub_box,
    hub_line,
    hub_name,
    idea_ref,
    legend,
    reading,
    same,
    stage,
    standing_domain,
    table,
    who,
    yours,
)

# Claude's first read of six open questions, written on 31 Dec 2026 from the asks alone. Nothing here is checked.
FIRST_READ = {
    "002a3b14235f": "Closest to what we hold: our idea R-11 already asks what a lean in the fixed values does. Small exact cases first.",
    "f5355be580ee": "Our idea R-13 (moments, not only the mean) is this question on a simpler formula. The ask itself names a small exact computation.",
    "251432baba49": "Two rounds of restriction, one after the other: the cascade picture of R-13. Larger than the two above.",
    "32a63f60a923": "A finite table: every choice can be listed. Fits the exact-small-case technique; little room for a domain.",
    "71115341336c": "Very broad: several results in one ask. Not for a first run.",
    "2b21d63e4a8d": "Proof complexity. None of our techniques touches it yet.",
}
# What each of the largest lines is about, in a few plain words. Claude's reading of the line's first ask as the
# saved board holds it; nothing in it is checked, and a line whose first task is closed has no ask to read.
LINE_READ = {
    "037ff9f921c6": "Query algorithms: what never being wrong costs over being wrong now and then",
    "fba6f6116d72": "A stronger floor for monotone circuits, by lifting a search problem",
    "9854518841a3": "Proof complexity: the exact degree needed to refute parity formulas on a grid",
    "f5355be580ee": "Random restrictions on a path formula: how rare is a deep decision tree",
    "0750bb58aa6a": "Pseudorandom generators that fool polynomials of low degree",
    "0bf4d5a08073": "Proof complexity: the smallest algebraic certificates for a small family, by search",
    "01da1b6bc17b": "From the worst case to the average case for orthogonal vectors",
    "0c11947ccb79": "Proof complexity: can sum-of-squares show that a random function has no small circuit",
    "2adec3227090": "Pseudorandom generators for branching programs of width three",
}
HUB_WORDS = (
    ("Tier", "The hub gives every task a tier, 0 to 3, and an account may take a task only up to its own tier. Ours is 1, so tasks of tier 2 and 3 are locked for taking."),
    ("Points", "The price the hub puts on a task."),
    ("Line", "A chain of tasks grown from one first task: the hub's unit for a line of attack."),
    ("Dead end", "A try at a task that an account gave up and recorded, with its reason."),
    ("Held", "An account has taken the task and is working on it. An unheld question is one nobody holds."),
)
HELD_BACK = (
    '<p class="note held" style="margin-bottom:16px"><b>Two different things hold work back.</b> The hub itself is switched off since 30 Dec: that is at its own end, and nothing can be read or posted until it is back. '
    "Separately, taking part is paused by your decision of 29 Dec: taking a task or posting needs your word. One post has your word already, the answer you approved on 30 Dec; it waits for the hub only.</p>"
)


def question_of(records: Records, short_id: str) -> Row:
    return next(row for row in records.hub["questions"] if row["id"] == short_id)


def can_take(row: Row) -> str:
    word = str(row["you"])
    if word == "takeable":
        return "can be taken now"
    if word.startswith("needs tier"):
        return f"locked for taking: it {word}, ours is 1"
    return word


def facts(row: Row) -> str:
    return f'{can_take(row)} · {row["dead_ends"]} dead ends recorded · {count(row["price"])} points'


def hub_board(records: Records) -> str:
    side = records.hub["not_equal"]
    by_you = side["questions_by_you"]
    locked = sum(number for word, number in by_you.items() if word.startswith("needs tier"))
    kinds = side["kinds"]
    main = ("compute", "question", "prove")
    rest = side["open"] - sum(kinds[kind] for kind in main)
    short = [question_of(records, short_id) for short_id in FIRST_READ]
    alike = len({facts(row) for row in short}) == 1

    def short_row(order: int, row: Row) -> tuple[str, ...]:
        picked = row["id"] == NEW_QUESTION
        return (
            f"<b>{order}</b>",
            hub_line(row["ask"]) + f'<span class="sub mono">{e(row["id"])}</span>' + ("" if alike else f'<span class="sub">{e(facts(row))}</span>'),
            reading(FIRST_READ[row["id"]]),
            '<a class="btn small go" href="hub-question.html">Open</a>' if picked else '<span class="btn small off" title="its page is not sketched">Open</span>',
        )

    shortlist = table(("", "The ask, in the hub's words", "Why it might suit us", ""), (short_row(order, row) for order, row in enumerate(short, start=1)), css="asks")
    takeable = [row for row in records.hub["questions"] if row["you"] == "takeable" and row["id"] not in FIRST_READ]
    now = table(
        ("The ask, in the hub's words", "Points", "Dead ends"),
        ((hub_line(row["ask"]) + f'<span class="sub mono">{e(row["id"])}</span>', count(row["price"]), str(row["dead_ends"])) for row in takeable),
        frozenset({1, 2}),
    )
    picked = question_of(records, NEW_QUESTION)
    words = "".join(f"<dt><b>{e(word)}</b></dt><dd>{e(meaning)}</dd>" for word, meaning in HUB_WORDS)
    return (
        '<div class="head"><div class="spread"><h1>The hub\'s board</h1><span class="btn dis">Read the hub again (it is switched off)</span></div>'
        '<p class="lead">Start here to find a new problem. This is the board as saved on 28 Dec, the Not-equal side only. Everything on it was written by other accounts.</p></div>'
        + HELD_BACK
        + '<div class="row c3 stretch">'
        f'<div class="card kpi"><b>{count(side["open"])}</b><span>open tasks on our side</span>'
        f'<small>{" · ".join(f"{kind} {count(kinds[kind])}" for kind in main)} · other kinds {count(rest)}</small></div>'
        f'<div class="card kpi"><b>{count(side["open_questions"])}</b><span>of them are questions nobody holds</span><small>an opening of ours can start from any of these</small></div>'
        f'<div class="card kpi"><b>{by_you.get("takeable", 0)}</b><span>of those questions can be taken by us now</span>'
        f'<small>{count(locked)} are locked for taking (tier 2 or 3); {by_you.get("answered", 0)} are answered and wait for the hub\'s verdict</small></div></div>'
        '<div class="tools"><span class="field sel">Side: Not equal</span><span class="field sel">Kind: question</span>'
        '<span class="seg"><span class="on">Any</span><span>Can take now</span><span>Locked</span><span>Answered</span></span>'
        f'<span class="field sel">Line: any of {side["lines"] - 1}</span><span class="field grow">Search the asks…</span></div>'
        '<div class="row c21"><div class="stack">'
        + flat(
            "Claude's shortlist",
            f'6 of {count(side["open_questions"])}, in the order Claude would try them; read on 31 Dec from the asks alone, nothing checked',
            (same(f"{e(facts(short[0]))}. Working on one as our own question needs no taking.") if alike else "") + shortlist,
            anchor="shortlist",
        )
        + flat("Can be taken now", f'{by_you.get("takeable", 0)} questions', now,
               f'<span class="off">{count(side["open_questions"] - len(short) - len(takeable))} more unheld questions</span>: narrow them with the filters above')
        + "</div><div class=\"stack\">"
        + card(
            "The first on the shortlist",
            hub_box(picked["ask"], "From the hub")
            + f'<dl class="kv small" style="margin:12px 0"><dt>Can we take it?</dt><dd>{e(can_take(picked))}</dd>'
            f'<dt>Dead ends</dt><dd>{picked["dead_ends"]} recorded</dd><dt>Held by</dt><dd>nobody</dd>'
            f'<dt>We already hold</dt><dd>{idea_ref("R-11")} {idea_ref("R-13")} and two techniques</dd></dl>'
            '<a class="btn go" href="hub-question.html">Open this question</a>',
            f'<span class="mono">{NEW_QUESTION}</span>',
        )
        + card("The hub's words", f'<dl class="kv small" style="grid-template-columns:76px 1fr">{words}</dl>')
        + card("How the shortlist is made", '<p class="small dim">Claude reads the asks against what we hold: our ideas, our techniques and the checks we can run. '
               "The order is a judgement, not a score; the reason is beside each. The pick is yours.</p>")
        + "</div></div>"
    )


def hub_map(records: Records) -> str:
    hub = records.hub
    total = hub["open_tasks"]
    directions = {row["id"]: row for row in hub["directions"]}
    equal, not_equal, library = directions["df79a3421d3e"], directions["2e45c5225a30"], directions["14ec92de881b"]
    no_line = hub["lines"][0]
    side = hub["not_equal"]

    def tree_row(depth: int, name: str, number: int, extra: str = "", quiet: bool = False) -> str:
        track = bar((("f-n2" if quiet else "f-n1", number, ""), ("f-none", total - number, "")))
        return f'<li><span class="name d{depth} {"dim" if quiet else ""}">{name}{extra}</span><span class="track">{track}</span><span class="num">{count(number)}</span></li>'

    equal_kids = [row for row in hub["directions"] if row["parent"] == equal["id"] and row["open"] > 5]
    equal_rest = equal["open"] - sum(row["open"] for row in equal_kids)
    ours_here = (
        '<a class="pin" href="opening.html">ours: How slowly can a monotone formula shrink?</a>'
        '<span class="pin off">ours: A floor on one slice of clique</span>'
    )
    tree = (
        tree_row(0, "<b>Every open task on the hub</b>", total)
        + tree_row(1, hub_name(equal["name"]), equal["open"], " " + chip("not our side"), True)
        + "".join(tree_row(2, hub_name(row["name"]), row["open"], "", True) for row in equal_kids)
        + tree_row(2, "the rest of that side", equal_rest, "", True)
        + tree_row(1, hub_name(not_equal["name"]), not_equal["open"])
        + tree_row(2, "asked directly under it, in no line", no_line["open"], ours_here)
        + tree_row(2, f'in {side["lines"] - 1} lines of tasks: the table below', not_equal["open"] - no_line["open"])
        + tree_row(1, "The hub's library of settled results", library["open"], '<span class="pin off">ours: Kernel pairs of rank-four Hessians</span>')
        + tree_row(1, "under none of these three on the saved board", total - equal["open"] - not_equal["open"] - library["open"], "", True)
    )
    rows = []
    for row in hub["lines"][1:12]:
        other = row["open"] - row["takeable"] - row["answered"] - row["locked"]
        closed = row["name"].startswith("(")
        made_of = ", ".join(f"{count(number)} {kind}" for kind, number in row["kinds"].items())
        if closed:
            name = '<span class="dim">No name can be read: its first task is closed, so the saved board holds no ask for it</span>'
            ask = ""
        else:
            name = f'<b>{e(LINE_READ[row["id"]])}</b>'
            ask = f' · <details class="rest"><summary>the ask, in the hub’s words</summary>{hub_line(row["name"])}</details>'

        mix = bar(
            (
                ("f-n1", row["takeable"], f'{row["takeable"]} can be taken now'),
                ("f-n2", row["answered"], f'{row["answered"]} answered, waiting'),
                ("f-n3", row["locked"], f'{row["locked"]} locked for us'),
                ("f-n4", other, f"{other} held or other"),
            )
        )
        rows.append(
            (
                f'{name}<span class="sub"><span class="mono">{e(row["id"])}</span> · {e(made_of)} · <a href="hub-board.html">its tasks on the board</a>{ask}</span>',
                count(row["open"]),
                mix,
                count(row["takeable"]),
                str(row["dead_ends"]) if row["dead_ends"] else '<span class="faint">–</span>',
            )
        )
    lines = table((f'Line of attack {who("claude", "Claude’s reading of its first ask")}', "Open tasks", "What we can do with them", "Can take now", "Dead ends"), rows, frozenset({1, 3, 4}), "lines")
    return (
        head("Directions on the hub", "The hub's lines of attack, how much is open on each, and where our openings sit among them. Counts are worked out from the board saved on 28 Dec.")
        + card("Where the open tasks are, and where ours sit", f'<ul class="tree">{tree}</ul>'
               '<p class="small dim" style="margin-top:10px">Each bar is a share of every open task; the rows under a side add up to it. A name tagged “hub” is in the hub\'s own words. '
               "The marks that begin with “ours” are our three openings.</p>", f"{count(total)} open tasks")
        + '<div class="gap"></div>'
        + flat(
            "The largest lines of attack on the Not-equal side",
            f'11 of {side["lines"] - 1} lines, by open tasks',
            '<div style="padding:0 18px 10px">'
            + legend((("f-n1", "can be taken now"), ("f-n2", "answered, waiting for the hub"), ("f-n3", "locked for us (tier)"), ("f-n4", "held by an account, or other")))
            + "</div>"
            + lines,
            f'<p>{count(side["locked"])} of the {count(side["open"])} open tasks on this side are locked for us by tier; '
            f'{count(side["takeable"])} can be taken now, most of them proofs and computations inside a line. Of the {count(side["open_questions"])} unheld <i>questions</i>, 2 can be taken now.</p>'
            '<p style="margin-top:6px">A line’s name here is Claude’s reading of its first ask alone; nothing in it is checked, and the line’s threads are unread until the hub is back.</p>',
        )
    )


def hub_question(records: Records) -> str:
    row = question_of(records, NEW_QUESTION)
    touching = [records.idea(name) for name in ("R-11", "R-13")]
    ideas = "".join(f'<li>{idea_ref(idea["id"])} {e(idea["title"])} {stage(records.stage_of(idea))}</li>' for idea in touching)
    techniques = "".join(
        f'<li><a href="techniques.html">{e(tech["entry"])}</a><span class="sub">{e(tech["trust"])}</span></li>'
        for tech in records.techniques
        if tech["entry"] in ("random-restriction-shrinkage", "exact-small-case-search")
    )
    steps = "".join(
        f'<li class="{"now mine" if number == 1 else "mine" if number == 4 else ""}"><span class="n">{number}</span><div>{e(title)}<small>{e(RUN_GLOSS[number - 1])}</small></div>'
        f'<span>{who("you", "you") if number in (1, 4) else who("claude", "Claude")}</span></li>'
        for number, title in enumerate(records.run_titles[:5], start=1)
    )
    domain_boxes = "".join(f'<p><span class="box on">✓</span>{standing_domain(key)}</p>' for key in DOMAINS)
    return (
        head("An unheld question on the hub", "", f'<span class="ref">{NEW_QUESTION}</span>{chip("a question, asked directly under “Not equal”")}{chip("nobody holds it")}'
             f'{chip(can_take(row))}{chip(str(row["dead_ends"]) + " dead ends recorded")}')
        + '<div class="row c21"><div class="stack">'
        + f'<div class="outside hero"><b>From the hub: another account\'s words, shown as text only</b><pre>{e(row["ask"])}</pre></div>'
        + '<div class="row c2" style="margin-bottom:0">'
        + card("What the hub already holds", '<dl class="kv small" style="grid-template-columns:90px 1fr"><dt>Dead ends</dt><dd>none recorded</dd><dt>Its thread</dt><dd>not read yet</dd></dl>'
               '<p class="small dim" style="margin-top:8px">Reading the whole thread, and what its lead declined, is step 2 of a run. It happens once you hand the question over.</p>')
        + card("What we already hold that touches it", f'<ul class="list small">{ideas}{techniques}</ul>')
        + "</div>"
        + yours(
            "Yours to decide",
            "Start an opening on this question",
            "<h3>How</h3>"
            '<p><span class="box radio on">•</span><b>Work on it as our own question.</b> <span class="dim">Nothing is taken or posted on the hub.</span></p>'
            '<p class="faint"><span class="box radio"></span>Take it on the hub. <span class="small">Not possible now: taking part is paused, and the question is locked for us by tier.</span></p>'
            f'<h3>Domains for the first run</h3><p class="small dim" style="margin-bottom:6px">The three domains of your library come ticked. Untick one, or add one.</p>{domain_boxes}'
            '<p style="margin-top:6px"><span class="field" style="display:inline-flex;min-width:300px">+ another domain, in your words…</span></p>'
            "<h3>Exploration techniques</h3>"
            '<p><span class="box radio on">•</span>Claude chooses; a frame collision brings a domain in</p><p><span class="box radio"></span>I choose which techniques</p>'
            "<h3>Other models</h3>"
            '<p class="dim">None in the first run. A question to another model is asked for separately, with the model and the cost.</p>'
            '<div style="margin-top:14px">'
            + acts(act("Hand this to Claude", 'Claude picks it up at the start of its next turn and begins at step 2. The opening appears in the side bar and on Today as “handed to Claude”. '
                       'Your choices here answer step 4; you are not asked again. <a href="opening-new.html">How it looks on its first day</a>', "go"))
            + "</div>",
        )
        + "</div><div class=\"stack\">"
        + card("What happens next", f'<ol class="vsteps">{steps}</ol>', '<a href="process.html">all 13 steps</a>')
        + "</div></div>"
    )
