"""The pages of one opening, other than its ideas and its texts: summary, exploration, statements, evidence, feedback."""

from __future__ import annotations

from data import (
    NAMES,
    POINT_KINDS,
    TRUST_WORDS,
    Records,
    Row,
    model_of,
    no_ids,
    plain,
)
from pages_exploration import NEXT_STEP
from pages_texts import THE_YES, points_table, stood
from parts import (
    ON_SEND,
    OPENING_STAGES,
    OPENING_TITLE,
    SKETCHED_CLAIM,
    YES_ASK,
    act,
    acts,
    banner,
    brief,
    can,
    card,
    check_name,
    chip,
    claim_ref,
    counted,
    done,
    e,
    example,
    first_sentence,
    flat,
    flat_fold,
    fold,
    head,
    hub_box,
    hub_line,
    idea_ref,
    kpi,
    looker,
    minutes,
    note,
    raised_table,
    reading,
    reading_head,
    requests_card,
    same,
    stepper,
    table,
    trust,
    trust_bar,
    waits,
    when,
    who,
    with_refs,
)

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
    """Whether another model has looked at a statement, said in full: a look at one part says so."""
    if words == "untested":
        return "not looked at"
    how, _, left = words.partition(", ")
    said = "a part of it was looked at" if "in part" in how else "looked at"
    return said + ("; " + left.replace("nothing open", "no point open") if left else "")


def known_words(row: Row) -> str:
    """Whether a statement is known already, said in full: "not looked" is about the literature, and a part is a part of the statement."""
    words = str(row["known"])
    whole = words.removesuffix(" (a part only)")
    said = {"not looked": "not looked up yet", "known, with the source opened": "known, and the source is opened"}.get(whole, whole)
    return said if whole == words else f"a part of it is {said}"


# What a piece of evidence covers, widest first, in the words of a running line.
COVERS = {"the whole statement": "the whole statement", "a part": "a part", "instances only": "instances"}
BY_MACHINE = {"lean": "Lean for {}", "script": "a script for {}"}


def holds_line(claim: Row, row: Row) -> str:
    """What holds a statement, the machine's share first: which kind of evidence covers the whole of it, a part, or instances."""
    if row["in_a_word"] == "idea only" and row["known"].startswith("known"):
        return "An opened source says it; there is nothing of ours to check."
    covered: dict[str, list[str]] = {}
    for item in claim["evidence"]:
        covered.setdefault(item["kind"], []).append(item["covers"])

    def of(kind: str) -> str:
        return " and ".join(COVERS[word] for word in COVERS if word in covered.get(kind, []))

    machine = "; ".join(words.format(of(kind)) for kind, words in BY_MACHINE.items() if kind in covered)
    line = f"<b>By machine:</b> {e(machine or 'nothing')}."
    if "by hand" in covered:
        line += f" <b>By hand:</b> {e(of('by hand'))}."
    if "literature" in covered:
        line += f" <b>An opened source:</b> {e(of('literature'))}."
    return line


def point_label(point: str, totals: dict[tuple[str, str], int]) -> str:
    """A colleague's point, named by who made it, what kind it is, and which of that kind."""
    model, kind, number = point.split("/")
    return who("model", model_of(model)) + f'<span class="sub nw">{e(POINT_KINDS.get(kind, kind))} {e(number)} of {totals[(model, kind)]}</span>'


def looks_split(records: Records) -> tuple[int, int, int]:
    """Looks at statements: by a critic, by a colleague, and how many points they raised."""
    critics = sum(1 for review in records.reviews if review["by"] == "critic")
    raised = sum(len(review.get("objections") or []) for review in records.reviews)
    return critics, len(records.reviews) - critics, raised


def answered(records: Records) -> str:
    """Whether the points that looks raised are settled, in a few words."""
    left = records.open_objections()
    return "every one is answered" if not left else f"{left} still open"


# ---------- summary ----------


def lately(records: Records) -> str:
    """What happened on this opening, newest first, one dated line each. Every line is counted from the records."""
    responses = records.colleagues["responses"]
    taken = sum(1 for row in responses if row["taken"] == "taken")
    ran = when(records.ideas_meta["date"])
    lines = [(THE_YES, 'You said yes to <a href="text.html">the text</a>. It waits for the hub.')]
    for day, looks, raised in records.looks_by_day():
        found = "none raised a point" if not raised else f"{raised} raised a point, and {answered(records)}"
        lines.append((when(day), f'{looks} <a href="feedback.html">looks at statements</a> by another model: {found}.'))
    lines.append((ran, f"Two colleagues made {len(responses)} suggestions: {taken} taken, {len(responses) - taken} not."))
    lines.append((ran, f'<a href="exploration.html">Run 1</a>: {len(records.run_steps)} steps made {len(records.ideas)} ideas.'))
    return '<ul class="feed">' + "".join(f"<li><time>{e(at)}</time><div>{what}</div></li>" for at, what in lines) + "</ul>"


def summary(records: Records) -> str:
    critics, colleagues, raised = looks_split(records)
    work, in_text, closed = records.ranked()
    first = work[0]
    passing = records.checks_passing()
    lean = sum(1 for check in records.checks if check["kind"].startswith("lean"))
    notes = (
        "picked with you",
        "the whole thread",
        f"3 domains, {len(records.run_steps)} steps",
        f"{len(records.ideas)} ideas",
        f"{passing} of {len(records.checks)} checks pass",
        f"{len(records.reviews)} looks by other models",
        f"your yes, {THE_YES.split(',')[0]}",
        "waits: the hub is off",
    )
    steps = tuple(("hold" if name == OPENING_STAGES[-1] else "done", name, words) for name, words in zip(OPENING_STAGES, notes, strict=True))
    rests = [records.trust_of(name) for name in records.in_the_text()]
    split = ", ".join(f"{rests.count(word)} {word}" for word in TRUST_WORDS if rests.count(word))
    found = card(
        "What it found so far",
        f'<p class="big">{reading(records.readings["opening"]["plain"])}</p>'
        f'<p style="margin-top:8px">{reading(records.readings["opening"]["found"], "")}</p>'
        f'<p class="small dim" style="margin-top:10px"><b>How far to trust it.</b> The text rests on {len(rests)} <a href="statements.html">statements</a>: {split}. '
        "Partly checked means a machine covers a part and the rest is argued by hand; the one rule proved in Lean is proved for a single gate. "
        f"Other models looked at statements {len(records.reviews)} times and raised {len(records.points)} points on the text; every point was tested. "
        f"The run made {len(records.ideas) - len(in_text)} more ideas, and none of them is in a text yet.</p>",
        '<a href="text.html#sentences">the text, line by line</a>',
    )
    fresh = "all up to date" if records.up_to_date() else "some are out of date"
    tiles = (
        kpi(str(len(records.ideas)), "ideas from run 1", f"{len(work)} to work on · {len(in_text)} in the text · {len(closed)} set aside", "ideas.html"),
        kpi(str(len(records.claims)), "statements", href="statements.html", under=f'<div class="tilebar">{trust_bar(records, "")}</div>'),
        kpi(f"{passing} of {len(records.checks)}", "checks pass, on Evidence", f"{fresh} · {lean} in Lean, {len(records.checks) - lean} by script", "checks.html"),
        kpi(
            str(records.open_objections()),
            "points still open",
            f"{len(records.reviews)} looks: {critics} by a critic, {colleagues} by a colleague · {raised} points raised, {answered(records)}",
            "feedback.html",
        ),
    )
    next_up = card(
        "Next",
        '<dl class="kv next">'
        f'<dt>Waiting<span class="whose">{waits("for the hub")}</span></dt><dd><b>Post the answer when the hub is back.</b> <a href="text.html">The answer, second trial</a>'
        f'<span class="sub" data-force-hide="{YES_ASK}">Nothing is needed from you: you said yes to the exact text on {THE_YES}. Two earlier texts are kept and not posted.</span>'
        f'<span class="sub" data-force-show="{YES_ASK}" hidden><b>Your yes does not stand: nothing will be posted.</b> It is yours to say again, on <a href="text.html">the text’s page</a>.</span>'
        '<span class="sub"><b>When the hub is back,</b> Claude reads its question once more. Unchanged: Claude posts this exact text and tells you. '
        "Changed: nothing is posted, and Claude reports. Claude looks at the hub once at the start of a working session, never in a loop.</span></dd>"
        f'<dt>Yours, any time<span class="whose">{who("you", "you choose")}</span></dt><dd><a href="exploration.html#ask-{NEXT_STEP}"><b>What is tried next in the search</b></a>'
        '<span class="sub">Nobody is asking now: the work is on the suite itself, by your decision of 29 Dec.</span></dd>'
        f'<dt>After that<span class="whose">{who("claude", "Claude works")}</span></dt><dd><b>The ideas, from the top of the list below.</b> Nothing is running on them now.'
        f'<span class="sub">When work comes back to this opening, Claude starts with {idea_ref(first["id"])}, unless you change the order.</span></dd></dl>',
    )
    top = table(
        ("", "The idea", "Why it stands here, in a line"),
        ((f'<b class="place">{place}</b>', idea_ref(idea["id"]), with_refs(first_sentence(idea["rank_reason"]))) for place, idea in enumerate(work[:3], start=1)),
        css="top3",
    )
    ours = records.hub["ours"]
    asked = records.readings["hub"]
    question = card(
        "The question our text answers, as the hub put it",
        f'<p style="margin-bottom:8px">{reading(asked["b8327bb1efd7"])}</p>'
        + hub_box(ours["b8327bb1efd7"])
        + fold(
            '<span class="small">It hangs under a wider question of the hub, which gave this opening its name</span>',
            f'<p style="margin:8px 0">{reading(asked["475edf736ec8"])}</p>' + hub_box(ours["475edf736ec8"], "From the hub: the wider question"),
            css="plainfold",
        ),
    )
    return (
        head("Where this opening stands")
        + found
        + '<div class="gap"></div>'
        + card("Eight stages, from picking the question to the hub", stepper(steps), '<a href="process.html#stages">the steps behind each stage</a>')
        + '<div class="row c21 gap">'
        + next_up
        + card("Lately on this opening", lately(records), '<a href="feedback.html">all feedback</a>')
        + "</div>"
        + f'<div class="row c4 stretch">{"".join(tiles)}</div>'
        + flat("To work on next, in order", f"the first 3 of {len(work)}", top, f'<a href="ideas.html">all {len(records.ideas)} ideas, each with its reason in full, its next check and its cost</a>')
        + '<div class="row c2 gap">'
        + question
        + requests_card(title="Your requests on this opening")
        + "</div>"
    )


# ---------- statements ----------


def statements(records: Records) -> str:
    in_text = records.in_the_text()
    rows = []
    for claim in records.claims:
        row = records.status[claim["id"]]
        rows.append(
            (
                claim_ref(claim["id"], claim["id"] in in_text, bare=True),
                f'<b>{e(NAMES[claim["id"]])}</b><span class="sub">{reading(records.readings["claims"][claim["id"]], "")}</span>',
                trust(records.trust_of(claim["id"])) + f'<span class="sub">{holds_line(claim, row)}</span>',
                f'<span class="small">{e(looked(row["attack"]))}</span>',
                f'<span class="small">{e(known_words(row))}</span>',
                "".join(f"<div>{idea_ref(i)}</div>" for i in (claim.get("ideas") or [])) or '<span class="faint">a source</span>',
            )
        )
    fresh = sum(1 for row in records.status.values() if row["freshness"] == "fresh")
    return (
        head("Statements", "What the ideas were worked into: each statement with what holds it, how far it is trusted, and whether another model has looked.")
        + banner(
            "Found while drawing",
            "The second trial’s five looks at S13 to S16 (30 Dec) are written in the trial’s log, and not in the record of looks these pages read. "
            "So those four say “not looked at” below, though each was looked at and no point was raised. The record is to be completed before this page is built.",
        )
        + '<div class="row c21">'
        + card("How far the statements are trusted", trust_bar(records)
               + '<p class="small dim" style="margin-top:8px">Strongest first. The word is worked out from the checks and the evidence each time; nobody types it. '
               '<a href="states.html#trust">What each word means</a></p>')
        + card("The text that waits rests on these", "".join(f"<div>{claim_ref(i, True)}</div>" for i in sorted(in_text, key=lambda i: int(i[1:])))
               + '<p class="small dim" style="margin-top:8px">They carry a ring wherever they appear.</p>')
        + "</div>"
        '<div class="tools"><span class="field sel">How far trusted: any</span><span class="field sel">From idea: any</span><span class="field grow">Search the statements…</span></div>'
        + flat(
            f"{len(records.claims)} statements",
            '<a href="states.html#wrong">how a statement looks when something is wrong</a>',
            same(f"the checks of {fresh} statements are up to date and the other {len(records.claims) - fresh} have no check to run; no point is open.", "Checks")
            + table(("", reading_head("Statement"), "How far trusted, and what holds it", "Looked at by another model?", "Known already?", "From the idea"), rows, css="claims"),
        )
    )


def statement(records: Records) -> str:
    claim = next(one for one in records.claims if one["id"] == SKETCHED_CLAIM)
    row = records.status[claim["id"]]
    in_text = claim["id"] in records.in_the_text()
    lean = next(check for check in records.checks if check["kind"] == "lean compile")
    proof = "".join(
        f"<li><b>{step['n']}</b><span>{e(step['text'])}</span>" + note(f"{claim['id']}, step {step['n']} of its proof", "Note", small=True) + "</li>" for step in claim["proof"]
    )

    def held(item: Row) -> str:
        proved = ""
        if item["kind"] == "lean":
            proved = (
                f'<span class="sub">{len(lean["theorems"])} theorems of the Lean file compile here, one for each rule of the statement, '
                "together with a check of the axioms they rest on. They cover one gate; the step from one gate to the family is by hand.</span>"
            )
        return (
            f'<li><b>{e(EVIDENCE_KINDS.get(item["kind"], item["kind"]))}</b> {chip("covers " + item["covers"])}'
            + (f'<span class="sub">{e(plain(item["what"]))}</span>' if item.get("what") else "")
            + proved
            + (f'<span class="sub">The check: {check_name(item["check"])}</span>' if item.get("check") else "")
            + (f'<span class="sub">{e(plain(item["source"]))}</span>' if item.get("source") else "")
            + "</li>"
        )

    ours = "".join(held(item) for item in claim["evidence"] if item["kind"] != "hub")
    outside = "".join(f'<li>{hub_line(plain(item.get("source", "")) or "a note on the hub")}</li>' for item in claim["evidence"] if item["kind"] == "hub")
    checks = "".join(
        f'<li class="spread"><span>{check_name(name)}</span><span class="nw">{done(outcome)} '
        f'<span class="small dim">{e(when(records.results[name]["at"]))}</span></span></li>'
        for name, outcome in row["checks"].items()
    )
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
    ringed = '<span class="small dim">the ring: the text that waits rests on it</span>' if in_text else ""
    return (
        f'<div class="head"><h1>{e(NAMES[claim["id"]])}</h1><p class="lead">{reading(records.readings["claims"][claim["id"]])}</p>'
        f'<p class="small dim" style="margin-top:4px">Its title in the record: {e(no_ids(claim["title"]))}</p>'
        f'<div class="meta">{claim_ref(claim["id"], in_text, bare=True)}{ringed}{trust(records.trust_of(claim["id"]))}'
        f'{done("checks up to date")}{chip(looked(row["attack"]))}{chip("known already: " + known_words(row))}'
        f'<span>from the idea {idea_ref(claim["ideas"][0])}</span></div></div>'
        '<div class="row c21"><div class="stack">'
        + card("The statement, as recorded", f'<p class="quote">{e(claim["statement"])}</p>')
        + card("The proof, in numbered steps", f'<ol class="proof">{proof}</ol>', "a critic points at a step by its number")
        + "</div><div class=\"stack\">"
        + card("What holds it", f'<p class="small">{holds_line(claim, row)}</p><h3>Part by part</h3><ul class="list small">{ours}</ul>')
        + said_too
        + card("Its checks", f'<ul class="list small">{checks}</ul>', '<a href="checks.html">Evidence: all checks</a>')
        + card("Who looked", f'<ul class="feed">{looks}</ul>', f"{len(reviews)} looks, {len(row['objections'])} points open")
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
                check_name(check["id"]) + '<span class="sub"><span class="ref off" title="its page is not sketched">its file and its last output</span></span>',
                "Lean" if check["kind"].startswith("lean") else "script",
                brief(check["what"]),
                " ".join(claim_ref(i, bare=True) for i in uses.get(check["id"], [])) or '<span class="faint">a table others read</span>',
                f'<span class="small nw">{e(when(result["at"]))}</span>',
                minutes(result["verdict"].get("seconds", 0)),
            )
        )
    cited = records.cited_by()
    sources = table(
        ("Work", "Read on", "Passages kept", "Which statements rest on it"),
        (
            (
                e(ref["work"]),
                f'<span class="nw">{e(when(ref["read_on"]))}</span>',
                str(len(ref["passages"])),
                "".join(f"<div>{claim_ref(i)}</div>" for i in cited.get(ref["id"], [])) or '<span class="faint">none: read, and not used</span>',
            )
            for ref in records.references
        ),
        frozenset({2}),
    )
    passing = records.checks_passing() == len(records.checks) and records.up_to_date()
    stale = act("Run what is out of date", "Nothing is out of date, so there is nothing to run. When a file a check read changes, this button wakes.", "dis")
    if not records.up_to_date():
        stale = act("Run what is out of date", "Claude runs it at its next turn and the result shows here.", then=ON_SEND)
    return (
        head("Evidence", "The checks a machine runs and the sources that were opened. A statement is trusted as far as these carry it.")
        + '<div class="row c4 stretch">'
        + kpi(f"{records.checks_passing()} of {len(records.checks)}", "checks pass")
        + kpi("all" if records.up_to_date() else "some", "up to date" if records.up_to_date() else "out of date", "a check goes out of date when a file it read changes")
        + kpi(minutes(seconds), "to run them all again")
        + kpi(str(len(records.references)), "sources opened", "nothing in the text is cited from memory")
        + "</div>"
        + can("Run the checks again", acts(stale, act("Run all again", f"About {minutes(seconds)} on this computer. Claude starts it at its next turn; no model is asked.", then=ON_SEND)))
        + '<div class="gap"></div>'
        + flat(
            "Checks",
            '<a href="states.html#wrong">how a failing or out-of-date check looks</a>',
            (same("the result is “pass”, and the check is up to date.") if passing else "")
            + table(("Check", "Kind", "What it settles", "Statements it supports", "Last run", "Took"), rows, frozenset({5}), css="checks"),
            more="Point at a statement’s number to see its name.",
            anchor="checks",
        )
        + '<div class="gap"></div>'
        + flat(
            "Sources opened",
            "each downloaded, read, and a passage kept on this computer",
            sources,
            more="The passages themselves are not in the sketches: no text of a paper is kept where the sketches are. The built page would show each from this computer.",
            anchor="sources",
        )
    )


# ---------- feedback ----------


def feedback(records: Records) -> str:
    responses = records.colleagues["responses"]
    declined = [row for row in responses if row["taken"] != "taken"]
    accepted = [row for row in responses if row["taken"] == "taken"]
    totals: dict[tuple[str, str], int] = {}
    for row in responses:
        model, kind, _ = row["point"].split("/")
        totals[(model, kind)] = totals.get((model, kind), 0) + 1
    critics, colleagues, _ = looks_split(records)
    reviews = sorted(records.reviews, key=lambda review: review["run"], reverse=True)
    raised = [(review, point) for review in reviews for point in review.get("objections") or []]
    quiet: dict[str, list[Row]] = {}
    for review in reviews:
        if not review.get("objections"):
            quiet.setdefault(review["claim"], []).append(review)
    by_colleague = sum(1 for found in quiet.values() for review in found if review["by"] != "critic")
    whose = () if not by_colleague else ("By whom",)
    nothing = table(
        ("Statement", "Looks that found nothing", *whose, "Latest"),
        (
            (
                claim_ref(claim_id),
                str(len(found)),
                *((f'{sum(1 for review in found if review["by"] == "critic")} by a critic, {sum(1 for review in found if review["by"] != "critic")} by a colleague',) if whose else ()),
                f'<span class="small nw">{looker(found[0]["run"])[0]}</span>',
            )
            for claim_id, found in sorted(quiet.items(), key=lambda pair: int(pair[0][1:]))
        ),
        frozenset({1}),
    )
    suggestions = table(
        ("Who, and which of their points", "Taken?", "New?", "Claude's answer"),
        (
            (
                point_label(row["point"], totals),
                done("taken") if row["taken"] == "taken" else "<b>not taken</b>",
                f'<span class="small">{e(row.get("novelty", ""))}</span>',
                brief(row["why"]),
            )
            for row in declined + accepted
        ),
    )
    yours = card(
        "From you",
        '<ul class="list small"><li><div class="spread"><b>A note of yours on this opening, in your words</b>' + done("answered") + "</div>"
        '<span class="sub"><span class="nw">31 Dec, 09:31</span> · Claude’s answer shows here in a few lines, with the statement or the check it rests on.</span></li></ul>'
        '<p class="small dim" style="margin:10px 0 8px">A note you leave here is listed in this card, goes to Claude with your answers, and is answered here. '
        "Notes you left on a single idea, statement or line are listed on that thing’s own page.</p>"
        + note("The opening “" + OPENING_TITLE + "”: my own feedback", "Add a note about this opening"),
        example("Example row"),
        anchor="yours",
    )
    return (
        head(
            "Feedback",
            "Everything anyone said about this opening's work: looks at statements, looks at the text, what colleagues suggested, the hub, and you.",
            counted(),
        )
        + '<div class="row c5 stretch">'
        + kpi(str(len(reviews)), "looks at statements", f"{critics} by a critic, who sees only the statement; {colleagues} by a colleague, who saw the log too")
        + kpi(str(len(raised)), "points those looks raised", answered(records))
        + kpi(str(len(records.points)), "points on the text", "from the looks at the text that waits")
        + kpi(str(len(responses)), "suggestions by colleagues", f"{len(accepted)} taken, {len(declined)} not; their agreement never raises trust")
        + kpi("0", "replies from the hub", "nothing is posted yet")
        + "</div>"
        '<div class="tools"><span class="seg"><span class="on">All</span><span>On statements</span><span>On the text</span><span>Colleagues</span><span>The hub</span><span>Yours</span></span>'
        '<span class="field sel">Statement: any</span><span class="grow"></span>'
        '<span class="small dim">Each row starts with one line; “more” opens what follows it</span></div>'
        + flat("Points raised on statements", f"{len(raised)} points; every one was tested before anything changed", raised_table(raised),
               "A point is Claude's record of what the model said.")
        + '<div class="gap"></div>'
        + flat("Points raised on the text", f"{len(records.points)} points; {stood(records.points)}", points_table(records, records.points[:4]),
               f'<a href="text.html#points">{len(records.points) - 4} more, each in full, on the text\'s page</a>')
        + '<div class="row c2 gap">'
        + flat_fold(
            "Looks that found nothing",
            f"{sum(len(found) for found in quiet.values())} looks" + ("" if by_colleague else ", every one by a critic") + ". Open to see which statements they were.",
            nothing,
        )
        + '<div class="stack">'
        + yours
        + card("From the hub", '<p class="dim">Nothing yet: the text is not posted. <a href="hub-reply.html">How a reply would look</a></p>')
        + "</div></div>"
        + flat_fold(
            "Colleague round 1: what they suggested",
            f"{len(responses)} suggestions by Fable 5.2 and Opus 5.5, who were shown the log and the ideas. The {len(declined)} that Claude did not take come first.",
            suggestions,
        )
    )
