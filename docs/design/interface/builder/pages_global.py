"""The pages outside one opening: today, the hub, the method, the questions to other models, the decisions."""

from __future__ import annotations

from data import LENSES, Records, Row
from pages_opening import checks_pass, collisions, lane_of, lens_keys
from parts import (
    first_sentence,
    waiting_item,
    bar,
    card,
    chip,
    claim_ref,
    count,
    cut,
    day,
    e,
    idea_ref,
    legend,
    lens,
    outside,
    standing,
    standing_bar,
    table,
    who,
)

PICKED = "002a3b14235f"
# Claude's first read of six open questions, written on 31 Dec 2026 from the asks alone. Nothing here is checked.
FIRST_READ = {
    "002a3b14235f": "Closest to what we hold: our idea R-11 already asks what a lean in the fixed values does. Small exact cases first.",
    "f5355be580ee": "Our idea R-13 (moments, not only the mean) is this question on a simpler formula. The ask itself names a small exact computation.",
    "251432baba49": "Two rounds of restriction, one after the other: the cascade picture of R-13. Larger than the two above.",
    "32a63f60a923": "A finite table: every choice can be listed. Fits the exact-small-case technique; little room for a lens.",
    "71115341336c": "Very broad: several results in one ask. Not for a first run.",
    "2b21d63e4a8d": "Proof complexity. None of our techniques touches it yet.",
}
MODELS = {"claude-fable-5-2": "Fable 5.2", "claude-opus-5-5": "Opus 5.5", "claude-opus-5-6": "Opus 5.6", "claude-sonnet-5-6": "Sonnet 5.6"}


def question_of(records: Records, short_id: str) -> Row:
    return next(row for row in records.hub["questions"] if row["id"] == short_id)


def can_take(row: Row) -> str:
    word = str(row["you"])
    if word == "takeable":
        return chip("checked", "✓", "can be taken now")
    if word.startswith("needs tier"):
        return chip("idea", "⊘", f"locked: {word}")
    return chip("wait", "◌", word)


def tokens_total(records: Records) -> tuple[int, int]:
    return sum(row["questions"] for row in records.asked), sum(row["tokens"] for row in records.asked)


def by_model(records: Records) -> list[tuple[str, int, int]]:
    rows = []
    for model, name in MODELS.items():
        mine = [row for row in records.asked if row["model"] == model]
        if mine:
            rows.append((name, sum(row["questions"] for row in mine), sum(row["tokens"] for row in mine)))
    return rows


# ---------- today ----------


def today(records: Records) -> str:
    questions, tokens = tokens_total(records)
    other = records.other_status
    slice_claims = other.get("tasks/184b0b566a05", [])
    openings = (
        '<li><div class="spread"><a href="opening.html"><b>How slowly can a monotone formula shrink under random restrictions?</b></a>'
        f'{chip("wait", "◌", "text approved · waits for the hub")}</div>'
        f'<p class="small dim" style="margin:3px 0 8px">{len(records.ideas)} ideas from 3 lenses · {len(records.claims)} statements · '
        f'{checks_pass(records)} of {len(records.checks)} checks pass · {len(records.reviews)} looks</p>{standing_bar(records, "")}</li>'
        '<li><div class="spread"><span class="off"><b>A floor on one slice of clique</b></span>'
        f'{chip("idea", "‖", "note written · on hold")}</div>'
        f'<p class="small dim" style="margin-top:3px">3 ideas (W, S, T) over two runs · {len(slice_claims)} statements · its ideas are in its log, not yet in a ranked list</p></li>'
        '<li><div class="spread"><span class="off"><b>Kernel pairs of rank-four Hessians</b></span>'
        f'{chip("idea", "‖", "early trial")}</div>'
        '<p class="small dim" style="margin-top:3px">The first try, before the lenses: a finding drafted, no statements recorded</p></li>'
    )
    lately = (
        ("31 Dec, 07:09", "The hub was looked at once: still switched off."),
        ("30 Dec, 22:35", f"Statement {claim_ref('S17')} checked by hand and by script: noise is a restriction filled in twice."),
        ("30 Dec, 22:28", "You said yes: the second trial's text goes when the hub is back."),
        ("30 Dec, 15:25", "The second hand-in trial ended: 10 questions to Opus 5.5, 127,215 tokens."),
        ("30 Dec", f"{len(records.references)} sources opened and a passage kept from each."),
        ("29 Dec", f"Colleague round 1: {len(records.colleagues['responses'])} points, {sum(1 for row in records.colleagues['responses'] if row['taken'] == 'taken')} taken."),
    )
    feed = "".join(f"<li><time>{when}</time><div>{what}</div></li>" for when, what in lately)
    model_rows = by_model(records)
    fills = ("f-a1", "f-a2", "f-a3", "f-idea")
    spent = bar((fills[i], row[2], f"{row[0]}: {count(row[2])} tokens") for i, row in enumerate(model_rows))
    waiting = "".join(waiting_item(item, 110) for item in records.waiting[1:5])
    return (
        '<div class="head"><h1>Today</h1><p class="lead">Thursday 31 December 2026. What needs you, what is moving without you, and where each opening stands.</p></div>'
        '<div class="row c21"><div class="stack">'
        '<section class="card yours"><span class="tag">Needs your word · 1</span>'
        '<ul class="list"><li><div class="spread"><b>The design of this interface</b><span class="small dim">asked 31 Dec</span></div>'
        '<p class="small dim" style="margin:3px 0 9px">All 20 pages are sketched, and four UI/UX critics are looking at them. Then: say what to change, or say yes to a plan to build it.</p>'
        '<div class="flex"><span class="btn go">Look at the sketches</span><span class="btn">Note to Claude</span></div></li>'
        '<li><span class="tag example">Example of a request</span><div class="spread"><b>One look at statement S17 by another model</b><span class="small dim">not asked</span></div>'
        f'<dl class="kv small" style="margin:6px 0 9px"><dt>Who would look</dt><dd>{who("model", "Opus 5.5")} one question</dd>'
        "<dt>Why that model</dt><dd>It is a check, not an exploration: your rule of 30 Dec</dd>"
        "<dt>About how much</dt><dd>7,000 to 9,000 tokens; the four looks at S1 took 6,643 to 8,914 each</dd></dl>"
        '<div class="flex"><span class="btn go">Yes, ask</span><span class="btn">Not now</span></div></li></ul></section>'
        + card(
            "Moving without you",
            '<ul class="list"><li><div class="spread"><b>Posting the answer on the hub</b>'
            + chip("wait", "◌", "waits for the hub")
            + '</div><p class="small dim" style="margin-top:3px">You said yes on 30 Dec, 22:28. Claude looks once at the start of each working session and never in a loop. <a href="text.html">The text</a></p></li>'
            '<li><div class="spread"><b>The note for “A floor on one slice of clique”</b>'
            + chip("idea", "‖", "on hold")
            + '</div><p class="small dim" style="margin-top:3px">Held by your pause on taking part (29 Dec). It goes only when you say so.</p></li></ul>',
        )
        + card("Openings", f'<ul class="list">{openings}</ul>', '<a href="hub-board.html">find a new problem</a>')
        + "</div><div class=\"stack\">"
        + card("Lately", f'<ul class="feed">{feed}</ul>')
        + card(
            "Asked of other models so far",
            f'<div class="kpi"><b>{count(tokens)}</b><span>tokens over {questions} questions</span></div>'
            f'<div style="margin-top:10px">{spent}</div>'
            + legend((fills[i], f"{row[0]}: {row[1]} questions") for i, row in enumerate(model_rows))
            + '<p class="small dim" style="margin-top:8px">No question is waiting. Every yes you gave is used. <a href="lab.html">The whole list</a></p>',
        )
        + card("Waiting, not urgent", f'<ul class="list small">{waiting}</ul>', '<a href="decisions.html">all of it</a>')
        + "</div></div>"
    )


# ---------- the hub ----------


def hub_board(records: Records) -> str:
    side = records.hub["not_equal"]
    by_you = side["questions_by_you"]
    locked = sum(number for word, number in by_you.items() if word.startswith("needs tier"))
    kinds = side["kinds"]
    main_kinds = [("compute", "f-a1"), ("question", "f-a2"), ("prove", "f-a3")]
    rest = side["open"] - sum(kinds[kind] for kind, _ in main_kinds)
    kind_bar = bar([(fill, kinds[kind], f"{kind}: {count(kinds[kind])}") for kind, fill in main_kinds] + [("f-idea", rest, f"other: {count(rest)}")], "thick")
    kind_legend = legend([(fill, f"{kind} {count(kinds[kind])}") for kind, fill in main_kinds] + [("f-idea", f"other {count(rest)}")])

    def row_of(short_id: str, selected: bool = False) -> str:
        row = question_of(records, short_id)
        note = FIRST_READ.get(short_id, "")
        return (
            f'<tr class="{"sel" if selected else ""}"><td>{e(cut(row["ask"], 190))}'
            + (f'<span class="sub"><b>Claude\'s first read:</b> {e(note)}</span>' if note else "")
            + f'<span class="sub mono faint">{e(short_id)}</span></td>'
            f'<td>{can_take(row)}</td><td class="num">{row["dead_ends"]}</td><td class="num">{count(row["price"])}</td></tr>'
        )

    head = "<thead><tr><th>The ask, in the hub's words</th><th>Can we take it?</th><th class=num>Dead ends</th><th class=num>Points</th></tr></thead>"
    short = "".join(row_of(short_id, short_id == PICKED) for short_id in FIRST_READ)
    takeable = [row["id"] for row in records.hub["questions"] if row["you"] == "takeable" and row["id"] not in FIRST_READ][:2]
    now = "".join(row_of(short_id) for short_id in takeable)
    picked = question_of(records, PICKED)
    return (
        '<div class="head"><div class="spread"><h1>The hub\'s board</h1><span class="btn dis">Read the hub again (it is switched off)</span></div>'
        '<p class="lead">Find a new problem. This is the board as saved on 28 Dec 2026, the Not-equal side only. Everything on it was written by other accounts and is shown as text.</p></div>'
        '<p class="note warn" style="margin-bottom:16px"><b>Taking part on the hub is paused</b> by your decision of 29 Dec. Looking is free, and so is working on a question as our own. Taking a task or posting needs your word.</p>'
        '<div class="row c4">'
        f'<div class="card kpi"><b>{count(side["open"])}</b><span>open tasks on our side</span><div style="margin-top:10px">{kind_bar}</div>{kind_legend}</div>'
        f'<div class="card kpi"><b>{count(side["open_questions"])}</b><span>open questions nobody holds</span><small>these are the openings: no one is working on them</small></div>'
        f'<div class="card kpi"><b>{by_you.get("takeable", 0)}</b><span>of those can be taken now</span><small>{count(locked)} are locked until our standing on the hub rises; {by_you.get("answered", 0)} are answered and waiting</small></div>'
        f'<div class="card kpi"><b>{count(side["dead_ends"])}</b><span>dead ends recorded on this side</span><small>what others tried and gave up on</small></div></div>'
        '<div class="tools"><span class="field sel">Side: Not equal</span><span class="field sel">Kind: question</span>'
        '<span class="seg"><span class="on">Any</span><span>Can take now</span><span>Locked</span><span>Answered</span></span>'
        '<span class="field sel">Line: all 462</span><span class="field grow">Search the asks…</span><span class="field sel">Order: Claude\'s fit</span></div>'
        '<div class="row c21"><div class="stack">'
        f'<section class="card flat"><div class="spread"><h2>Claude\'s shortlist</h2><span class="small dim">6 of {count(side["open_questions"])}, read on 31 Dec from the asks alone; nothing checked</span></div>'
        f'<table class="asks">{head}<tbody>{short}</tbody></table></section>'
        f'<section class="card flat"><div class="spread"><h2>Can be taken now</h2><span class="small dim">{by_you.get("takeable", 0)} questions</span></div><table class="asks">{head}<tbody>{now}</tbody></table>'
        f'<div class="more">{count(side["open_questions"] - 6 - len(takeable))} more open questions: narrow them with the filters above</div></section>'
        "</div><div class=\"stack\">"
        '<section class="card"><div class="spread"><h2>The question picked on the left</h2>' + f'<span class="mono">{PICKED}</span></div>'
        + outside("From the hub", picked["ask"])
        + f'<dl class="kv small" style="margin:12px 0"><dt>Can we take it?</dt><dd>{can_take(picked)}</dd><dt>Level</dt><dd>{picked["level"]}</dd>'
        f'<dt>Dead ends</dt><dd>{picked["dead_ends"]} recorded</dd><dt>Held by</dt><dd>nobody</dd>'
        f'<dt>We already hold</dt><dd>{idea_ref("R-11")} {idea_ref("R-13")} and two techniques</dd></dl>'
        '<a class="btn go" href="hub-question.html">Open this question</a></section>'
        + card("How the shortlist is made", '<p class="small dim">Claude reads the asks against what we hold: our ideas, our techniques and the checks we can run. '
               "The reason is written beside each. The pick is yours.</p>")
        + "</div></div>"
    )


def hub_map(records: Records) -> str:
    hub = records.hub
    total = hub["open_tasks"]
    directions = {row["id"]: row for row in hub["directions"]}

    def tree_row(depth: int, name: str, number: int | None, extra: str = "", mute: bool = False) -> str:
        track = ""
        if number is not None:
            track = bar((("f-a2" if mute else "f-a1", number, ""), ("f-none", total - number, "")))
        shown = count(number) if number is not None else ""
        return (
            f'<li><span class="name d{depth} {"faint" if mute else ""}" title="{e(name)}">{e(cut(name, 84))}{extra}</span>'
            f'<span class="track">{track}</span><span class="num">{shown}</span></li>'
        )

    equal, not_equal = directions["df79a3421d3e"], directions["2e45c5225a30"]
    equal_kids = [row for row in hub["directions"] if row["parent"] == "df79a3421d3e" and row["open"] > 5]
    tree = (
        tree_row(0, "Settle P versus NP with a proof a machine has checked", total)
        + tree_row(1, equal["name"], equal["open"], ' <span class="chip idea">not our side</span>', True)
        + "".join(tree_row(2, row["name"], row["open"], "", True) for row in equal_kids)
        + tree_row(1, not_equal["name"], not_equal["open"], '<span class="pin">2 openings of ours</span>')
        + tree_row(2, "Direction: a floor on one slice of clique", None, '<span class="pin">ours</span>')
        + tree_row(2, f'{hub["not_equal"]["lines"]} lines of tasks; {hub["not_equal"]["lines"] - hub["not_equal"]["small_lines"]} hold twenty or more: the table below', None)
        + tree_row(1, "Truth: the hub's library of settled results", directions["14ec92de881b"]["open"], '<span class="pin">1 of ours</span>')
    )
    rows = []
    for index, row in enumerate(hub["lines"][:12]):
        other = row["open"] - row["takeable"] - row["answered"] - row["locked"]
        name = "Asked directly under “Not equal”, in no line" if index == 0 else row["name"]
        if name.startswith("("):
            name = f"Line {row['id']}: its first task is closed, so its ask is not on the board"
        pins = '<span class="pin">2 of ours</span>' if row["ours"] else ""
        mix = bar(
            (
                ("f-a1", row["takeable"], f'{row["takeable"]} can be taken now'),
                ("f-a2", row["answered"], f'{row["answered"]} answered, waiting'),
                ("f-a3", row["locked"], f'{row["locked"]} locked for us'),
                ("f-idea", other, f"{other} held or other"),
            )
        )
        rows.append(
            (
                f'<span title="{e(row["name"])}">{e(cut(name, 104))}</span>{pins}',
                count(row["open"]),
                mix,
                count(row["takeable"]),
                str(row["dead_ends"]) if row["dead_ends"] else '<span class="faint">–</span>',
            )
        )
    strategies = table(("Line of attack, by its first ask", "Open tasks", "What we can do with them", "Can take now", "Dead ends"), rows, frozenset({1, 3, 4}), "lines")
    side = hub["not_equal"]
    kinds = side["kinds"]
    kind_rows = "".join(
        f'<div class="hbar" style="grid-template-columns:90px 1fr 56px"><span>{e(kind)}</span><span class="track">'
        f'{bar((("f-a1", number, ""), ("f-none", kinds["compute"] - number, "")))}</span><span class="num">{count(number)}</span></div>'
        for kind, number in list(kinds.items())[:5]
    )
    ours = (
        '<ul class="list small"><li><a href="opening.html">How slowly can a monotone formula shrink?</a>'
        '<span class="sub dim">a question under “Not equal”; its child question is the one our text answers</span></li>'
        '<li><span class="off">A floor on one slice of clique</span><span class="sub dim">a direction under “Not equal”</span></li>'
        '<li><span class="off">Kernel pairs of rank-four Hessians</span><span class="sub dim">a question in the library</span></li></ul>'
    )
    return (
        '<div class="head"><h1>Map of directions</h1><p class="lead">The hub\'s lines of attack, how much is open on each, and where our openings sit. '
        "Counts are worked out from the board saved on 28 Dec 2026.</p></div>"
        '<div class="row c32">'
        + card("The directions", f'<ul class="tree">{tree}</ul>', f"{count(total)} open tasks")
        + '<div class="stack">'
        + card("Ours on this map", ours)
        + card("What kind of work is open on our side", kind_rows)
        + "</div></div>"
        + '<section class="card flat"><div class="spread"><h2>The largest lines of attack on the Not-equal side</h2>'
        f'<span class="small dim">12 of {side["lines"]} lines, by open tasks</span></div>{strategies}'
        '<div style="padding:2px 18px 14px">'
        + legend((("f-a1", "can be taken now"), ("f-a2", "answered, waiting"), ("f-a3", "locked for us"), ("f-idea", "held or other")))
        + f'<p class="note plain" style="margin-top:12px">{count(side["locked"])} of the {count(side["open"])} open tasks on this side are locked for us until our standing on the hub rises; '
        f'{count(side["takeable"])} can be taken now, most of them proofs and computations inside a line. '
        "A line with many dead ends has beaten several accounts: a second kind of opening.</p></div></section>"
    )


def hub_question(records: Records) -> str:
    row = question_of(records, PICKED)
    touching = [idea for idea in records.ideas if idea["id"] in ("R-11", "R-13")]
    ideas = "".join(f'<li>{idea_ref(idea["id"])} {e(idea["title"])} {standing(idea["status"])}</li>' for idea in touching)
    techniques = "".join(
        f'<li><a href="techniques.html">{e(tech["entry"])}</a><span class="sub small dim">{e(cut(tech["trust"], 80))}</span></li>'
        for tech in records.techniques
        if tech["entry"] in ("random-restriction-shrinkage", "exact-small-case-search")
    )
    yours = {1, 4}
    steps = "".join(
        f'<li class="{"now" if number == 1 else ""}"><span class="n">{number}</span><div>{e(title)}</div>'
        f'<span>{who("you", "you") if number in yours else who("claude", "Claude")}</span></li>'
        for number, title in enumerate(records.run_titles, start=1)
    )
    lens_boxes = "".join(f'<p><span class="box on">✓</span>{lens(key)} <span class="faint small">{e(LENSES[key].owners_words)}</span></p>' for key in ("ml", "bio", "aero"))
    return (
        f'<div class="head"><h1>A question on the hub</h1><div class="meta"><span class="ref">{PICKED}</span><span class="chip">question · level {row["level"]}</span>'
        f'{chip("idea", "⊘", "locked for us: " + str(row["you"]))}<span class="chip">{row["dead_ends"]} dead ends</span><span class="chip">nobody holds it</span></div></div>'
        '<div class="row c21"><div class="stack">'
        + outside("From the hub: other people's words, shown as text only", row["ask"])
        + '<div class="row c2" style="margin-bottom:0">'
        + card("What the hub already holds", '<dl class="kv small"><dt>Dead ends</dt><dd>none recorded</dd><dt>Its thread</dt><dd>not read yet</dd>'
               "<dt>Its line</dt><dd>asked directly under “Not equal”</dd></dl>"
               '<p class="small dim" style="margin-top:8px">Reading the whole thread, and what its lead declined, is step 2 of a run. It happens once you pick the question.</p>')
        + card("What we already hold that touches it", f'<ul class="list small">{ideas}{techniques}</ul>')
        + "</div>"
        + '<section class="card yours"><span class="tag">Yours to decide</span><h2>Start an opening on this question</h2>'
        "<h3>How</h3>"
        '<p><span class="box radio on">•</span><b>Work on it as our own question.</b> <span class="dim">Nothing is taken or posted on the hub.</span></p>'
        '<p class="faint"><span class="box radio"></span>Take it on the hub. <span class="small">Not possible now: taking part is paused, and the question is locked for us.</span></p>'
        f"<h3>Lenses for the first run</h3>{lens_boxes}"
        '<p style="margin-top:6px"><span class="field" style="display:inline-flex;min-width:300px">+ another lens, in your words…</span></p>'
        "<h3>Operators</h3>"
        '<p><span class="box radio on">•</span>Claude chooses, reframes and collisions first</p><p><span class="box radio"></span>I choose the levels</p>'
        "<h3>Other models</h3>"
        '<p class="dim">None in the first run. A question to another model is asked for separately, with the model and the cost.</p>'
        '<div class="flex" style="margin-top:14px"><span class="btn go">Hand this to Claude</span><span class="small dim">Claude picks it up in the conversation and starts at step 2.</span></div></section>'
        "</div><div class=\"stack\">"
        + card("What happens next: a run, step by step", f'<ol class="vsteps">{steps}</ol>', '<a href="process.html">the process</a>')
        + "</div></div>"
    )


# ---------- the method ----------


def process(records: Records) -> str:
    yours_run = {1: "you pick, or approve a pick", 4: "the lenses are yours to give", 13: "Claude reports to you"}
    run = "".join(
        f'<li class="done"><span class="n">{number}</span><div>{e(title)}'
        + (f"<small>{e(yours_run[number])}</small>" if number in yours_run else "")
        + f'</div><span>{who("you", "you") if number in (1, 4) else who("claude", "Claude")}</span></li>'
        for number, title in enumerate(records.run_titles, start=1)
    )
    notes = {5: "one model, Opus 5.5, shown only what the look gives it", 10: "you read one page and say yes to the exact text", 11: "a slip is corrected on the hub, with your yes each time"}
    hand = ""
    for number, title in enumerate(records.hand_in_titles, start=1):
        css = "hold" if number == len(records.hand_in_titles) else "done"
        actor = who("model", "another model") if number == 5 else who("you", "you") if number == 10 else who("claude", "Claude")
        pin = '<small><span class="pin" style="margin-left:0">the monotone-formula text waits here: the hub is off</span></small>' if css == "hold" else ""
        hand += f'<li class="{css}"><span class="n">{number}</span><div>{e(title)}' + (f"<small>{e(notes[number])}</small>" if number in notes else "") + f"{pin}</div><span>{actor}</span></li>"
    ready = "".join(f"<li>{e(item)}</li>" for item in records.ready_when)
    yes_list = (
        ("Which opening, and which lenses", "they are yours to choose"),
        ("Taking a task on the hub", "public, on your account, and it holds the task from others"),
        ("Posting, and any correction after it", "public, and it cannot be taken back"),
        ("A question to another model", "a yes says which model, in which role and for what"),
        ("A helper agent", "what it does, its model and its cost are said first"),
        ("Installing anything", "it changes your computer"),
    )
    words = (("proved", "a Lean file compiles"), ("computed", "a script's output"), ("argued", "a proof by hand, in numbered steps"),
             ("observed", "a pattern from cases, with the range"), ("cited", "a source opened, the passage kept"), ("not checked", "said plainly"))
    marks = (("checked", "every part is covered by a machine"), ("partly checked", "a machine covers a part"), ("by hand", "a proof in numbered steps, no machine"),
             ("cited", "reports what an opened source says"), ("idea only", "nothing holds it yet"), ("dead end", "tried; kept with its reason"))
    return (
        '<div class="head"><h1>Process and steps</h1><p class="lead">The two paths every piece of work takes, who acts at each step, and what always needs your word. '
        "The step names are read from the two process pages.</p></div>"
        '<div class="row c2">'
        + card("An exploration run", f'<ol class="vsteps">{run}</ol>', "all three openings have been through it")
        + card("Handing a text in to the hub", f'<ol class="vsteps">{hand}</ol>', "one text is at the last step")
        + "</div>"
        '<div class="row c3">'
        + '<section class="card yours"><span class="tag">Always yours</span><h2>What needs your yes, every time</h2><ul class="list small">'
        + "".join(f"<li><b>{e(what)}</b><span class=\"sub dim\">{e(why)}</span></li>" for what, why in yes_list)
        + "</ul></section>"
        + card("How far a statement is trusted", '<ul class="list small">' + "".join(f"<li>{standing(word)} <span class=\"dim\">{e(meaning)}</span></li>" for word, meaning in marks)
               + '</ul><p class="small dim" style="margin-top:8px">Beside it: are its checks up to date, has it been attacked, is it known already.</p>')
        + card("The six words a text may use", '<dl class="kv small">' + "".join(f"<dt><b>{e(word)}</b></dt><dd>{e(meaning)}</dd>" for word, meaning in words) + "</dl>"
               '<p class="small dim" style="margin-top:8px">Every sentence that asserts something carries one. A sentence may say less than its statement, never more.</p>')
        + "</div>"
        + card("A text is ready to go when", f'<ol class="bul small" style="list-style:decimal;columns:2;column-gap:40px">{ready}</ol>')
    )


def lenses_operators(records: Records) -> str:
    cards = ""
    for key, one in LENSES.items():
        mine = [idea for idea in records.ideas if key in lens_keys(idea)]
        reached = [lane_of(records, idea) for idea in mine]
        cards += (
            f'<div class="card"><div class="spread">{lens(key)}<span class="kpi"><b style="font-size:22px">{len(mine)}</b></span></div>'
            f'<p class="small dim" style="margin:2px 0 10px">{e(one.owners_words)}</p>'
            '<dl class="kv small" style="grid-template-columns:1fr auto">'
            f"<dt>worked into statements</dt><dd>{sum(1 for lane in reached if lane >= 1)}</dd>"
            f"<dt>checked by a machine</dt><dd>{sum(1 for lane in reached if lane >= 2)}</dd>"
            f"<dt>attacked by a critic</dt><dd>{sum(1 for lane in reached if lane >= 3)}</dd>"
            f"<dt>in a text</dt><dd>{sum(1 for lane in reached if lane >= 4)}</dd>"
            f"<dt>dead ends</dt><dd>{sum(1 for lane in reached if lane < 0)}</dd></dl></div>"
        )
    rows, level = [], ""
    for code, name in records.operators:
        if code[5] != level:
            level = code[5]
            rows.append(f'<tr class="lev"><td colspan="3">Level {level}</td></tr>')
        made = [idea["id"] for idea in records.ideas if any(text.startswith(code) for text in idea["operators"])]
        rows.append(
            f'<tr class="{"" if made else "untried"}"><td class="op"><code>{code[4:]}</code>{e(name)}</td>'
            f'<td class="num">{len(made) or "–"}</td><td>{" ".join(idea_ref(i) for i in made)}</td></tr>'
        )
    operators = f'<table class="grid"><thead><tr><th>Operator</th><th class=num>Ideas</th><th>Which</th></tr></thead><tbody>{"".join(rows)}</tbody></table>'
    used = sum(1 for row in rows if 'class=""' in row)
    pairs = "".join(
        f'<li class="spread"><span>{lens(left)} × {lens(right)}</span><span>{" ".join(idea_ref(i) for i in made) if made else chip("wait", "◌", "not tried")}</span></li>'
        for left, right, made in collisions(records)
    )
    levels = [(level, sum(1 for idea in records.ideas if any(text[5] == level for text in idea["operators"]))) for level in "1234567"]
    top = max(number for _, number in levels)
    level_bars = "".join(
        f'<div class="hbar" style="grid-template-columns:70px 1fr 30px"><span>Level {level}</span><span class="track">'
        f'{bar((("f-a1", number, ""), ("f-none", top - number, "")))}</span><span class="num">{number}</span></div>'
        for level, number in levels
    )
    return (
        '<div class="head"><h1>Lenses and operators</h1><p class="lead">Your exploration method at work: what each lens and each operator has given so far, and how far its ideas got. '
        "One opening is recorded in this form; the first opening's ideas (W, S, T) are still in its log.</p></div>"
        f'<div class="row c4">{cards}</div>'
        '<div class="row c32">'
        f'<section class="card flat"><div class="spread"><h2>Operators, from your field manual</h2><span class="small dim">{used} of {len(records.operators)} used so far</span></div>{operators}</section>'
        '<div class="stack">'
        + card("Where two lenses met", f'<ul class="list small">{pairs}</ul><p class="small dim" style="margin-top:8px">Reframes and collisions come first: your decision of 28 Dec.</p>')
        + card("Ideas by operator level", level_bars + '<p class="small dim" style="margin-top:8px">An idea made by two operators counts once for each level.</p>')
        + '<section class="card yours"><span class="tag">Yours</span><h2>Your lenses</h2>'
        + "".join(f"<p>{lens(key)} <span class=\"faint small\">{e(LENSES[key].owners_words)}</span></p>" for key in ("ml", "bio", "aero"))
        + '<p style="margin-top:8px"><span class="btn small">+ Add a lens</span></p></section>'
        + "</div></div>"
    )


def techniques(records: Records) -> str:
    ours = sum(1 for row in records.techniques if "ours" in row["origin"] or "our instance" in row["origin"])
    rows = (
        (
            f'<b class="mono">{e(row["entry"])}</b>',
            f'<span class="small">{e(cut(row["origin"], 70))}</span>',
            f'<span class="small">{e(cut(row["trust"], 90))}</span>',
            f'<span class="small dim">{e(cut(row["when"], 150))}</span>',
        )
        for row in records.techniques
    )
    return (
        '<div class="head"><h1>Techniques</h1><p class="lead">The library: known techniques and moves of our own, each with where it comes from and how far it is trusted. '
        "A known technique is a result: it is filed, with where we used it that it had not been used.</p></div>"
        '<div class="row c4">'
        f'<div class="card kpi"><b>{len(records.techniques)}</b><span>entries</span></div>'
        f'<div class="card kpi"><b>{len(records.techniques) - ours}</b><span>known, from the literature or the hub</span></div>'
        f'<div class="card kpi"><b>{ours}</b><span>ours, or our instance of a known pattern</span></div>'
        '<div class="card kpi"><b>3</b><span>seen and not filed yet</span><small>listed under the table</small></div></div>'
        '<div class="tools"><span class="field grow">Search: what are you trying to do?</span>'
        '<span class="seg"><span class="on">All</span><span>Known</span><span>Ours</span></span><span class="field sel">Trust: any</span></div>'
        '<section class="card flat">' + table(("Entry", "Where it comes from", "How far it is trusted", "Reach for it when"), rows) + "</section>"
        + '<div style="margin-top:16px">'
        + card("Seen and not filed yet", '<ul class="bul small"><li>Shrinkage with high probability, biased restrictions, relay networks and percolation: touched by a run, not read up.</li>'
               "<li>Symmetric circuits and counting logic: one small check exists; no entry until it is read up.</li>"
               "<li>Work after 1996 on slice functions: not looked at.</li></ul>")
        + "</div>"
    )


# ---------- checking: the questions to other models ----------


def lab(records: Records) -> str:
    questions, tokens = tokens_total(records)
    model_rows = by_model(records)
    fills = ("f-a1", "f-a2", "f-a3", "f-idea")
    spent = bar(((fills[i], row[2], f"{row[0]}: {count(row[2])} tokens") for i, row in enumerate(model_rows)), "thick")
    asked = table(
        ("First asked", "Under which yes of yours", "Model", "Questions", "Tokens", "Failed"),
        (
            (day(row["first"]), f'<span class="mono">{e(row["yes"])}</span>', who("model", MODELS.get(row["model"], row["model"])), str(row["questions"]), count(row["tokens"]),
             str(row["failed"]) if row["failed"] else '<span class="faint">–</span>')
            for row in records.asked
        ),
        frozenset({3, 4, 5}),
    )
    rules = (
        ("Checks and looks", "Opus 5.5 alone, at the thinking setting Claude itself works at"),
        ("Exploring ideas", "Fable 5.2"),
        ("Not asked until you say so", "Opus 5.6 and Sonnet 5.6"),
        ("Limits", "none of Claude's making; a run cut off or hanging is stopped and reported"),
        ("Every question", "under a yes of yours that names the models and the purpose"),
    )
    looks = (
        ("attack", "one statement with its proof; argue against it step by step"),
        ("scope", "a statement beside what its evidence covers; does it say more?"),
        ("reader", "the text alone; what would a reader take it to claim?"),
        ("asker", "the text beside the hub's question, word for word; what is missing?"),
        ("blind forecast", "the question only; the model works out its own answer"),
    )
    experiments = table(
        ("Experiment", "What it tried", "Questions"),
        ((f'<span class="mono">{e(row["id"])}</span>', f'<span class="small dim">{e(first_sentence(row["what"], 190))}</span>', str(len(row["questions"]))) for row in records.experiments),
        frozenset({2}),
    )
    return (
        '<div class="head"><h1>Critics and questions</h1><p class="lead">Every question put to another model: who was asked, under which yes of yours, and what it took. '
        "A critic sees only what its look gives it; a colleague sees more, and its agreement never raises trust.</p></div>"
        '<div class="row c12">'
        + card("So far", f'<div class="kpi"><b>{count(tokens)}</b><span>tokens over {questions} questions</span></div><div style="margin-top:12px">{spent}</div>'
               + legend((fills[i], f"{row[0]}: {row[1]} questions, {count(row[2])} tokens") for i, row in enumerate(model_rows))
               + '<p class="small dim" style="margin-top:10px">No question is waiting. Every yes you gave is used.</p>')
        + card("Who answers what", '<dl class="kv small" style="grid-template-columns:190px 1fr">' + "".join(f"<dt>{e(what)}</dt><dd>{e(rule)}</dd>" for what, rule in rules) + "</dl>", "your decisions of 29 and 30 Dec")
        + "</div>"
        f'<section class="card flat"><div class="spread"><h2>Questions, by the yes that covered them</h2><span class="small dim">one row for each yes and model</span></div>{asked}</section>'
        '<div class="row c12" style="margin-top:16px">'
        + card("The looks a critic can take", '<ul class="list small">' + "".join(f"<li><b class=\"mono\">{e(name)}</b><span class=\"sub dim\">{e(what)}</span></li>" for name, what in looks) + "</ul>")
        + f'<section class="card flat"><div class="spread"><h2>Experiments on the critics themselves</h2><span class="small dim">does a look catch a planted mistake?</span></div>{experiments}</section>'
        + "</div>"
    )


# ---------- the record ----------


def decisions(records: Records) -> str:
    standing_rows = ((f'<b class="mono">{e(number)}</b>', e(title), f'<span class="nw small dim">{day(when)}</span>') for number, title, when in reversed(records.decisions))
    waiting = "".join(waiting_item(item, 150) for item in records.waiting[:6])

    def state_of(words: str) -> str:
        first = words.split(".")[0].split(":")[0].strip().lower()
        return chip("wait", "◌", "open") if first.startswith("open") else chip("idea", "✓", "used")

    allowed = table(
        ("When", "What you allowed, once", "State"),
        (
            (f'<span class="nw small">{e(row["when"])}</span>', f'<span class="small">{e(first_sentence(row["what"], 200))}</span>', state_of(row["state"]))
            for row in reversed(records.go_aheads)
        ),
    )
    return (
        '<div class="head"><h1>Decisions</h1><p class="lead">What you decided, what you allowed once, and what waits for you. '
        "This page is read from the decision log; nothing on it is typed twice.</p></div>"
        '<div class="tools"><span class="field grow">Search the decisions…</span>'
        f'<span class="seg"><span class="on">Standing · {len(records.decisions)}</span><span>Allowed once · {len(records.go_aheads)}</span><span>Waiting · {len(records.waiting)}</span></span></div>'
        '<div class="row c32">'
        f'<section class="card flat"><div class="spread"><h2>Standing decisions</h2><span class="small dim">latest first</span></div>{table(("", "Decision", "Day"), standing_rows)}</section>'
        '<div class="stack">'
        f'<section class="card yours"><span class="tag">Waiting for you · {len(records.waiting)}</span><ul class="list small">{waiting}</ul>'
        f'<p class="small dim" style="margin-top:8px">{len(records.waiting) - 6} more, none urgent.</p></section>'
        + card("How to read this", '<p class="small dim">A standing decision holds until you change it. A yes given once covers one thing and is then used up. '
               "Claude never writes a rule in your name without a message of yours behind it.</p>")
        + "</div></div>"
        f'<section class="card flat"><div class="spread"><h2>Allowed once</h2><span class="small dim">latest first</span></div>{allowed}</section>'
    )
