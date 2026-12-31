"""The pages of one opening, other than its ideas and its texts: summary, lenses, statements, evidence, feedback."""

from __future__ import annotations

from itertools import combinations

from data import DEAD_END, LENSES, OWNERS_LENSES, STAGES, Records, Row, lens_keys, plain
from pages_ideas import the_idea
from pages_texts import points_table, stood
from parts import (
    act,
    acts,
    can,
    card,
    chip,
    claim_ref,
    done,
    e,
    flat,
    flat_fold,
    head,
    hub_box,
    hub_line,
    idea_ref,
    lens,
    looker,
    note_act,
    OPENING_TITLE,
    raised_table,
    same,
    SKETCHED_CLAIM,
    stage,
    stepper,
    table,
    trust,
    trust_bar,
    waits,
    when,
    who,
)

POINT_KINDS = {"try": "something to try", "weak": "a weak spot", "known": "a known result"}
EVIDENCE_KINDS = {"lean": "Lean", "script": "a script", "by hand": "by hand", "literature": "an opened source"}


def part_of(review: Row) -> str:
    """What a look covered; a look that names no part covered the whole statement."""
    return str(review.get("part") or "the whole statement")


def found_of(review: Row) -> str:
    points = review.get("objections") or []
    if not points:
        return "found nothing"
    left = sum(1 for point in points if point.get("state") != "answered")
    return f"raised {len(points)} point{'s' if len(points) != 1 else ''}, " + (f"{left} still open" if left else "answered")


def looked(words: str) -> str:
    """Whether another model has looked at a statement, in the words the pages use."""
    return words.replace("attacked", "looked at").replace("untested", "not looked at")


def support_of(row: Row) -> str:
    """What holds a statement, in a line; one that reports a source rests on the source alone."""
    return "an opened source says it; nothing of ours to check" if row["in_a_word"] == "idea only" and row["known"].startswith("known") else str(row["support"])


def point_label(point: str) -> str:
    """A colleague's point, named by who made it and what kind it is."""
    model, kind, number = point.split("/")
    name = {"opus-5-5": "Opus 5.5", "fable": "Fable 5.2"}.get(model, model)
    return who("model", name) + f'<span class="sub nw">{e(POINT_KINDS.get(kind, kind))}, {e(number)}</span>'


def looks_split(records: Records) -> tuple[int, int, int]:
    """Looks at statements: by a critic, by a colleague, and how many points they raised."""
    critics = sum(1 for review in records.reviews if review["by"] == "critic")
    raised = sum(len(review.get("objections") or []) for review in records.reviews)
    return critics, len(records.reviews) - critics, raised


# ---------- summary ----------


def summary(records: Records) -> str:
    critics, colleagues, raised = looks_split(records)
    work, _, _ = records.ranked()
    first = work[0]
    steps = (
        ("done", "Chosen", "picked with you"),
        ("done", "Read", "the whole thread"),
        ("done", "Lenses run", f"3 lenses, {len(records.run_steps)} steps"),
        ("done", "Ideas ranked", f"{len(records.ideas)} ideas"),
        ("done", "Checked", f"{records.checks_passing()} of {len(records.checks)} checks pass"),
        ("done", "Looked at", f"{len(records.reviews)} looks at statements"),
        ("done", "Text", "your yes, 30 Dec"),
        ("hold", "On the hub", "waits: the hub is off"),
    )
    stages = [records.stage_of(idea) for idea in records.ideas]
    by_stage = ", ".join(f"{stages.count(word)} {word}" for word in (*reversed(STAGES), DEAD_END) if stages.count(word))
    fresh = "all up to date" if records.up_to_date() else "some are out of date"
    kpis = (
        f'<div class="card kpi"><b>{len(records.ideas)}</b><span>ideas from 3 lenses</span><small>{e(by_stage)}</small></div>'
        f'<div class="card kpi"><b>{len(records.claims)}</b><span>statements</span><div style="margin-top:8px">{trust_bar(records, "")}</div></div>'
        f'<div class="card kpi"><b>{records.checks_passing()} of {len(records.checks)}</b><span>checks pass</span>'
        f"<small>{fresh} · 1 in Lean, {len(records.checks) - 1} by script · {len(records.references)} sources opened</small></div>"
        f'<div class="card kpi"><b>{records.open_objections()}</b><span>objections open</span>'
        f"<small>{len(records.reviews)} looks at statements: {critics} by a critic, {colleagues} by a colleague. {raised} raised a point; every one is answered.</small></div>"
    )
    top = table(
        ("Rank", "The idea", "How far it got"),
        ((str(idea["rank"]), the_idea(records, idea), stage(records.stage_of(idea))) for idea in work[:3]),
    )
    latest = sorted(records.reviews, key=lambda review: review["run"], reverse=True)[:4]
    looks = "".join(
        f'<li><time>{looker(review["run"])[0]}</time><div>{claim_ref(review["claim"])} looked at by {looker(review["run"])[1]} '
        f'as a {review["by"]}<span class="sub">{e(part_of(review))} · <b>{found_of(review)}</b></span></div></li>'
        for review in latest
    )
    ours = records.hub["ours"]
    return (
        head("Where this opening stands")
        + card("Eight stages, from picking the question to the hub", stepper(steps), '<a href="process.html#stages">the steps behind each stage</a>')
        + '<div class="row c21 gap">'
        + card(
            "Next",
            f"<p><b>1. Post the answer</b> to the hub's question {claim_ref('b8327bb1efd7')} when the hub is back. You said yes on 30 Dec. "
            "Nothing is needed from you: Claude looks once at the start of each working session.</p>"
            "<p><b>2. After that, what to work on is yours to say.</b> Nobody is asking now: the work is on the suite itself, by your decision of 29 Dec. "
            f'It is on <a href="for-you.html#parked">For you</a> as “Which tasks to try next”, to come up when your pause ends. When you take it up, Claude would start with {idea_ref(first["id"])} '
            f'{e(first["title"])} <span class="dim">Next check: {e(first["next_check"])}</span></p>',
        )
        + card(
            "Texts",
            f'<p>{waits("waits for the hub")} <a href="text.html">The answer, second trial</a></p>'
            '<p class="small dim">You said yes to the exact text on 30 Dec, 22:28. Two earlier texts are kept and not posted.</p>',
        )
        + "</div>"
        + f'<div class="row c4 stretch">{kpis}</div>'
        + '<div class="row c2"><div class="stack">'
        + card("The question, as the hub put it", hub_box(ours["475edf736ec8"])
               + '<p class="small dim" style="margin:10px 0 8px">Its child question, the one our text answers:</p>'
               + hub_box(ours["b8327bb1efd7"], "From the hub"))
        + card("Latest feedback", f'<ul class="feed">{looks}</ul>', '<a href="feedback.html">all feedback</a>')
        + "</div>"
        + flat("To work on next, by rank", f'<a href="ideas.html">all {len(records.ideas)} ideas</a>', top,
               "A rank that is missing here belongs to an idea that is already in a text or filed.")
        + "</div>"
    )


# ---------- lenses ----------


def idea_mark(records: Records, idea: Row) -> str:
    """An idea inside a grid: its name and how far it got; bold when it reached a text."""
    word = records.stage_of(idea)
    far = "far" if word in STAGES[5:] else ""
    return f'<span class="imark {far}" title="{e(idea["title"])}">{idea_ref(idea["id"])}{e(word)}</span>'


def lens_grid(records: Records) -> str:
    keys = list(LENSES)
    by_level: dict[str, list[tuple[str, str]]] = {}
    for code, name in records.operators:
        by_level.setdefault(code[5], []).append((code, name))
    rows = []
    for level, operators in by_level.items():
        untried = []
        for code, name in operators:
            used = [idea for idea in records.ideas if any(text.startswith(code) for text in idea["operators"])]
            if not used:
                untried.append(name)
                continue
            cells = ""
            for key in keys:
                here = "".join(idea_mark(records, idea) for idea in used if key in lens_keys(idea))
                cells += f'<td class="cell">{here or "<span class=faint>·</span>"}</td>'
            rows.append(f'<tr><td class="op"><code>L{level}</code>{e(name)}</td>{cells}</tr>')
        if untried:
            rows.append(f'<tr class="untried"><td colspan="{len(keys) + 1}"><code>L{level}</code>not tried yet: {e(", ".join(untried))}</td></tr>')

    def total(key: str) -> str:
        mine = [idea for idea in records.ideas if key in lens_keys(idea)]
        far = sum(1 for idea in mine if records.stage_of(idea) in STAGES[5:])
        dead = sum(1 for idea in mine if records.stage_of(idea) == DEAD_END)
        return f'<td class="cell"><b>{len(mine)} ideas</b><span class="sub">{far} reached a text' + (f", {dead} a dead end" if dead else "") + "</span></td>"

    headings = "<th>Operator, by level of your manual</th>" + "".join(f'<th class="l">{lens(key)}</th>' for key in keys)
    foot = "<tfoot><tr><td><b>Each lens so far</b></td>" + "".join(total(key) for key in keys) + "</tr></tfoot>"
    return f'<table class="grid"><thead><tr>{headings}</tr></thead><tbody>{"".join(rows)}</tbody>{foot}</table>'


def collisions(records: Records) -> list[tuple[str, str, list[Row]]]:
    """Each pair of the owner's lenses, and the ideas made where the two met."""
    return [
        (left, right, [idea for idea in records.ideas if {left, right} <= set(lens_keys(idea))])
        for left, right in combinations(OWNERS_LENSES, 2)
    ]


def pairs_table(records: Records) -> str:
    return table(
        ("Two lenses", "What came of their meeting"),
        (
            (
                f"{lens(left)} × {lens(right)}",
                "".join(idea_mark(records, idea) for idea in made) or waits("have not met on this opening"),
            )
            for left, right, made in collisions(records)
        ),
    )


def lenses(records: Records) -> str:
    untried = [(left, right) for left, right, made in collisions(records) if not made]
    used_codes = {text.split(" ")[0] for idea in records.ideas for text in idea["operators"]}
    never = len(records.operators) - len(used_codes)
    suggestion = "Nothing stands out."
    if untried:
        left, right = untried[0]
        suggestion = f"<b>Set {e(LENSES[left].name.lower())} against {e(LENSES[right].name.lower())}.</b> It is the one pair of your lenses that has not met on this opening."
    steps = table(
        ("Step", "Operator and lens, what went in, what came out", "Made"),
        ((str(step["n"]), e(plain(step["text"])), " ".join(idea_ref(idea) for idea in step["ideas"])) for step in records.run_steps),
    )
    return (
        head("Lenses", "Which of your lenses and operators were tried on this opening, what each gave, and what could be tried next.")
        + '<div class="tools"><span class="field sel" style="min-width:210px">Run 1 · 29 Dec</span>'
        f'<span class="dim small">{len(records.run_steps)} steps · {len(records.ideas)} ideas · no other model took part</span>'
        '<span class="grow"></span><a class="small" href="run.html">How a run looks while it is going</a></div>'
        '<div class="row c2">'
        + flat("Where two of your lenses met", "reframes and collisions come first: your decision of 28 Dec", pairs_table(records))
        + can(
            "The next step through the lenses",
            f'<p style="margin-bottom:12px"><span class="tag grey" style="margin:0 6px 0 0">Claude suggests</span>{suggestion} '
            '<span class="dim">Nobody is asking for it now: the work is on the suite.</span></p>'
            + acts(
                act("Run this next", "Adds step 15 to run 1. Claude does it at its next turn and writes it into the log below. No other model is asked.", "go"),
                act("Choose another step…", f"Opens the {never} operators not tried and the lens pairs, to pick one."),
                act("Start run 2…", "A new run with its own log: for a new lens, or after the hub has answered."),
                act("+ Add a lens", "For this opening only. Your standing lenses are kept under Lenses and operators."),
            ),
        )
        + "</div>"
        + flat(
            "Which operator, through which lens, gave which idea",
            f"{len(used_codes)} of {len(records.operators)} operators tried; an idea in bold reached a text",
            lens_grid(records),
        )
        + '<div class="gap"></div>'
        + flat("Run 1, step by step", "from the opening's log, word for word", steps)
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
                f'{e(claim["title"])}<span class="sub">{e(support_of(row))}</span>',
                trust(records.trust_of(claim["id"])),
                f'<span class="small">{e(looked(row["attack"]))}</span>',
                f'<span class="small">{e(row["known"])}</span>',
                " ".join(idea_ref(i) for i in (claim.get("ideas") or [])) or '<span class="faint">a source</span>',
            )
        )
    fresh = sum(1 for row in records.status.values() if row["freshness"] == "fresh")
    return (
        head("Statements", "What the ideas were worked into: each statement with what holds it, how far it is trusted, and whether another model has looked.")
        + '<div class="row c21">'
        + card("How far the statements are trusted", trust_bar(records)
               + '<p class="small dim" style="margin-top:8px">The word is worked out from the checks and the evidence each time; nobody types it. '
               '<a href="process.html#trust">What each word means</a></p>')
        + card("In the text that waits", " ".join(claim_ref(i, True) for i in sorted(in_text, key=lambda i: int(i[1:])))
               + '<p class="small dim" style="margin-top:8px">These carry a ring wherever they appear.</p>')
        + "</div>"
        '<div class="tools"><span class="field sel">How far trusted: any</span><span class="field sel">From idea: any</span><span class="field grow">Search the statements…</span></div>'
        + flat(
            f"{len(records.claims)} statements",
            '<a href="states.html">how a statement looks when something is wrong</a>',
            same(f"the checks of {fresh} statements are up to date and the other {len(records.claims) - fresh} have no check to run; no objection is open.", "Checks")
            + table(("", "Statement, and what holds it", "How far trusted", "Looked at?", "Known already?", "From"), rows),
        )
    )


def statement(records: Records) -> str:
    claim = next(one for one in records.claims if one["id"] == SKETCHED_CLAIM)
    row = records.status[claim["id"]]
    proof = "".join(f"<li><b>{step['n']}</b><span>{e(step['text'])}</span></li>" for step in claim["proof"])

    def held(item: Row) -> str:
        return (
            f'<li><b>{e(EVIDENCE_KINDS.get(item["kind"], item["kind"]))}</b> {chip("covers " + item["covers"])}'
            + (f'<span class="sub">{e(item["what"])}</span>' if item.get("what") else "")
            + (f'<span class="sub">check <span class="mono">{e(item["check"])}</span></span>' if item.get("check") else "")
            + (f'<span class="sub">{e(item["source"])}</span>' if item.get("source") else "")
            + "</li>"
        )

    ours = "".join(held(item) for item in claim["evidence"] if item["kind"] != "hub")
    outside = "".join(f'<li>{hub_line(item.get("source", "a note on the hub"))}</li>' for item in claim["evidence"] if item["kind"] == "hub")
    checks = "".join(
        f'<li class="spread"><span class="mono">{e(name)}</span><span>{done(outcome)} '
        f'<span class="small dim">{e(when(records.results[name]["at"]))}</span></span></li>'
        for name, outcome in row["checks"].items()
    )
    lean = next(check for check in records.checks if check["kind"] == "lean compile")
    reviews = records.reviews_of({claim["id"]})
    looks = "".join(
        f'<li><time>{looker(review["run"])[0]}</time><div>{who("model", looker(review["run"])[1] + ", as a " + review["by"])}'
        f'<span class="sub">{e(part_of(review))} · {found_of(review)}</span></div></li>'
        for review in reviews
    )
    said_too = (
        card(
            "Says the same, and does not count",
            f'<ul class="list small">{outside}</ul><p class="small dim" style="margin-top:8px">Written by another account on the hub. We have not checked it, '
            "so it adds nothing to how far this statement is trusted.</p>",
        )
        if outside
        else ""
    )
    return (
        '<div class="head"><p class="back"><a href="statements.html">Statements</a> › one statement</p>'
        f'<h1>{e(claim["title"])}</h1><div class="meta"><span class="ref">{e(claim["id"])}</span>{trust(records.trust_of(claim["id"]))}'
        f'{done("checks up to date")}{chip(looked(row["attack"]))}{chip("known already: " + row["known"])}'
        f'<span>from {idea_ref(claim["ideas"][0])}</span><span class="ref in-text">used in the text</span></div></div>'
        '<div class="row c21"><div class="stack">'
        + card("The statement", f'<p class="quote">{e(claim["statement"])}</p>')
        + card("The proof, in numbered steps", f'<ol class="proof">{proof}</ol>', "a critic points at a step by its number")
        + "</div><div class=\"stack\">"
        + card("What holds it, part by part", f'<ul class="list small">{ours}</ul><h3>In one line</h3><p class="small">{e(row["support"])}</p>')
        + said_too
        + card("Its checks", f'<ul class="list small">{checks}</ul>', '<a href="checks.html">all checks</a>')
        + card("In Lean", f'<p class="small"><span class="mono">{e(lean["file"])}</span> compiles here, with its audit of axioms.</p>'
               '<pre class="exact" style="font-size:11.5px;margin-top:8px">' + e("\n".join("theorem " + name.split(".")[-1] for name in lean["theorems"])) + "</pre>"
               '<p class="small dim" style="margin-top:6px">It covers one gate. The step from one gate to the family is by hand.</p>')
        + card("Who looked", f'<ul class="feed">{looks}</ul>', f"{len(reviews)} looks, {len(row['objections'])} objections open")
        + "</div></div>"
    )


# ---------- evidence: checks and sources ----------


def evidence(records: Records) -> str:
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
                e(check["what"]),
                " ".join(claim_ref(i) for i in uses.get(check["id"], [])) or '<span class="faint">a table others read</span>',
                f'<span class="small nw">{e(when(result["at"]))}</span>',
                f'{result["verdict"].get("seconds", 0):.1f} s',
            )
        )
    sources = table(
        ("Work", "Read on", "Passages kept"),
        ((e(ref["work"]), f'<span class="nw">{e(when(ref["read_on"]))}</span>', str(len(ref["passages"]))) for ref in records.references),
        frozenset({2}),
    )
    passing = records.checks_passing() == len(records.checks) and records.up_to_date()
    return (
        head("Evidence", "The checks a machine runs and the sources that were opened. A statement is trusted as far as these carry it.")
        + '<div class="row c4 stretch">'
        f'<div class="card kpi"><b>{records.checks_passing()} of {len(records.checks)}</b><span>checks pass</span></div>'
        f'<div class="card kpi"><b>{"all" if records.up_to_date() else "some"}</b><span>{"up to date" if records.up_to_date() else "out of date"}</span>'
        "<small>a check goes out of date when a file it read changes</small></div>"
        f'<div class="card kpi"><b>{seconds / 60:.0f} min</b><span>to run them all again</span></div>'
        f'<div class="card kpi"><b>{len(records.references)}</b><span>sources opened</span><small>nothing in the text is cited from memory</small></div></div>'
        + can(
            "Run the checks again",
            acts(
                act("Run what is out of date", "Nothing is out of date now. When something is, Claude runs it at its next turn and the result shows here."),
                act("Run all again", f"About {seconds / 60:.0f} minutes on this computer. Claude starts it at its next turn; no model is asked."),
            ),
        )
        + '<div class="gap"></div>'
        + flat(
            "Checks",
            '<a href="states.html">how a failing or out-of-date check looks</a>',
            (same("the result is “pass”, and the check is up to date.") if passing else "")
            + table(("Check", "Kind", "What it settles", "Holds up", "Last run", "Took"), rows, frozenset({5})),
        )
        + '<div class="gap"></div>'
        + flat("Sources opened", "each downloaded, read, and a passage kept", sources)
    )


# ---------- feedback ----------


def feedback(records: Records) -> str:
    responses = records.colleagues["responses"]
    taken = sum(1 for row in responses if row["taken"] == "taken")
    critics, colleagues, _ = looks_split(records)
    reviews = sorted(records.reviews, key=lambda review: review["run"], reverse=True)
    raised = [(review, point) for review in reviews for point in review.get("objections") or []]
    quiet: dict[str, list[Row]] = {}
    for review in reviews:
        if not review.get("objections"):
            quiet.setdefault(review["claim"], []).append(review)
    points_raised = raised_table(raised)
    nothing = table(
        ("Statement", "Looks that found nothing", "By whom", "Latest"),
        (
            (
                claim_ref(claim_id),
                str(len(found)),
                f'{sum(1 for review in found if review["by"] == "critic")} by a critic, {sum(1 for review in found if review["by"] != "critic")} by a colleague',
                f'<span class="small nw">{looker(found[0]["run"])[0]}</span>',
            )
            for claim_id, found in sorted(quiet.items(), key=lambda pair: int(pair[0][1:]))
        ),
        frozenset({1}),
    )
    suggestions = table(
        ("Who, and what kind", "Taken?", "New?", "Claude's answer"),
        (
            (
                point_label(row["point"]),
                done("taken") if row["taken"] == "taken" else '<span class="dim">not taken</span>',
                f'<span class="small">{e(row.get("novelty", ""))}</span>',
                e(plain(row["why"])),
            )
            for row in responses[:6]
        ),
    )
    return (
        head("Feedback", "Everything anyone said about this opening's work: looks at statements, looks at the text, what colleagues suggested, the hub, and you.")
        + '<div class="row c5 stretch">'
        f'<div class="card kpi"><b>{len(reviews)}</b><span>looks at statements</span><small>{critics} by a critic, who sees only the statement; {colleagues} by a colleague, who saw the log too</small></div>'
        f'<div class="card kpi"><b>{len(raised)}</b><span>points those looks raised</span><small>{records.open_objections()} still open</small></div>'
        f'<div class="card kpi"><b>{len(records.points)}</b><span>points on the text</span><small>from the looks at the text that waits</small></div>'
        f'<div class="card kpi"><b>{len(responses)}</b><span>suggestions by colleagues</span><small>{taken} taken, {len(responses) - taken} not; their agreement never raises trust</small></div>'
        '<div class="card kpi"><b>0</b><span>replies from the hub</span><small>nothing is posted yet</small></div></div>'
        '<div class="tools"><span class="seg"><span class="on">All</span><span>On statements</span><span>On the text</span><span>Colleagues</span><span>The hub</span><span>Yours</span></span>'
        '<span class="field sel">Statement: any</span><span class="grow"></span>'
        '<span class="small dim">The point is Claude\'s record of what the model said; the model\'s own answer is kept with the run and opens from the row</span></div>'
        + flat("Points raised on statements", f"{len(raised)} points; every one was tested before anything changed", points_raised)
        + '<div class="gap"></div>'
        + flat("Points raised on the text", f"{len(records.points)} points; {stood(records.points)}", points_table(records.points[:4]),
               f'{len(records.points) - 4} more, each in full, on <a href="text.html#points">the text\'s page</a>')
        + '<div class="row c2 gap">'
        + flat_fold("Looks that found nothing", f"{sum(len(found) for found in quiet.values())} looks. Open to see which statements they were.", nothing)
        + '<div class="stack">'
        + card("From the hub", '<p class="dim">Nothing yet: the text is not posted. <a href="hub-reply.html">How a reply would look</a></p>')
        + can("Leave a note", acts(note_act("The opening “" + OPENING_TITLE + "”", "About anything on this opening. It goes to Claude with your answers and is answered here.")))
        + "</div></div>"
        + flat_fold("Colleague round 1: what they suggested", f"{len(records.colleagues['responses'])} suggestions by Fable 5.2 and Opus 5.5, who were shown the log and the ideas. Open to read them.", suggestions,
               f'<span class="off">{len(responses) - 6} more suggestions</span>')
    )
