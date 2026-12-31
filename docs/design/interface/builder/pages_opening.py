"""The pages of one opening, other than its ideas and its texts: summary, exploration, statements, evidence, feedback."""

from __future__ import annotations

from itertools import combinations

from data import (
    DEAD_END,
    DOMAINS,
    EARLIER,
    REFRAMING_LEVEL,
    SOURCES,
    STAGES,
    Records,
    Row,
    by_number,
    domain_key,
    domain_keys,
    level_of,
    operator_names,
    picture,
    plain,
    technique_codes,
)
from pages_ideas import the_idea
from pages_texts import points_table, stood
from parts import (
    OPENING_TITLE,
    SKETCHED_CLAIM,
    act,
    acts,
    ask_card,
    can,
    card,
    chip,
    claim_ref,
    counted,
    domain,
    done,
    e,
    first_sentence,
    flat,
    flat_fold,
    head,
    hub_box,
    hub_line,
    idea_ref,
    kpi,
    looker,
    note,
    raised_table,
    same,
    stage,
    stepper,
    table,
    trust,
    trust_bar,
    untried,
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
        ("done", "Domains run", f"3 domains, {len(records.run_steps)} steps"),
        ("done", "Ideas ranked", f"{len(records.ideas)} ideas"),
        ("done", "Checked", f"{records.checks_passing()} of {len(records.checks)} checks pass"),
        ("done", "Looked at", f"{len(records.reviews)} looks at statements"),
        ("done", "Text", "your yes, 30 Dec"),
        ("hold", "On the hub", "waits: the hub is off"),
    )
    stages = [records.stage_of(idea) for idea in records.ideas]
    stated = sum(1 for idea in records.ideas if records.claims_of(idea["id"]))
    by_stage = f"{stated} have a statement · {sum(1 for word in stages if word in STAGES[5:])} in the text · {stages.count(DEAD_END)} a dead end"
    fresh = "all up to date" if records.up_to_date() else "some are out of date"
    kpis = (
        f'<div class="card kpi"><b>{len(records.ideas)}</b><span>ideas from 3 domains</span><small>{e(by_stage)}</small></div>'
        f'<div class="card kpi"><b>{len(records.claims)}</b><span>statements</span><div style="margin-top:8px">{trust_bar(records, "")}</div></div>'
        f'<div class="card kpi"><b>{records.checks_passing()} of {len(records.checks)}</b><span>checks pass</span>'
        f"<small>{fresh} · 1 in Lean, {len(records.checks) - 1} by script · {len(records.references)} sources opened</small></div>"
        f'<div class="card kpi"><b>{records.open_objections()}</b><span>objections open</span>'
        f"<small>{len(records.reviews)} looks at statements: {critics} by a critic, {colleagues} by a colleague. {raised} raised a point; every one is answered.</small></div>"
    )
    top = table(
        ("", "The idea", "How far it got"),
        ((f"<b>{place}</b>", the_idea(records, idea), stage(records.stage_of(idea))) for place, idea in enumerate(work[:3], start=1)),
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
            '<dl class="kv" style="grid-template-columns:150px 1fr">'
            f"<dt>Now</dt><dd><b>Post the answer</b> to the hub's question {claim_ref('b8327bb1efd7')} when the hub is back."
            '<span class="sub">Nothing is needed from you: you said yes on 30 Dec.</span></dd>'
            '<dt>Then, in the search</dt><dd><a href="exploration.html#ask-explore-next"><b>What is tried next</b></a> is yours to choose, on Exploration.'
            '<span class="sub">Nobody is asking now: the work is on the suite itself, by your decision of 29 Dec.</span></dd>'
            f'<dt>Then, on the ideas</dt><dd>Claude would start with {idea_ref(first["id"])} {e(first["title"])}'
            f'<span class="sub">Its next check: {e(first_sentence(first["next_check"]))}</span></dd></dl>',
        )
        + card(
            "Texts",
            f'<p>{waits("text approved · waits for the hub")} <a href="text.html">The answer, second trial</a></p>'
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
        + flat("To work on next, in order", f'the first 3 of {len(work)}', top, f'<a href="ideas.html">all {len(records.ideas)} ideas</a>')
        + "</div>"
    )


# ---------- domains ----------


def idea_mark(records: Records, idea: Row) -> str:
    """An idea inside a grid: its name and how far it got."""
    word = records.stage_of(idea)
    return f'<span class="imark" title="{e(idea["title"])}">{idea_ref(idea["id"])}{e(word)}</span>'


UNTRIED = '<span class="faint">·</span>'


def by_level(records: Records) -> dict[str, list[tuple[str, str]]]:
    """The manual's exploration techniques, as (code, name), under the level each stands on."""
    levels: dict[str, list[tuple[str, str]]] = {}
    for code, name in records.operators:
        levels.setdefault(level_of(code), []).append((code, name))
    return levels


def made_by(records: Records, code: str) -> list[Row]:
    return by_number([idea for idea in records.ideas if code in technique_codes(idea)])


def reframing_word(level: str) -> str:
    return ' <span class="faint small">reframing</span>' if level == REFRAMING_LEVEL else ""


def technique_grid(records: Records) -> str:
    """Every exploration technique of the manual against every domain: the ideas made where the two met."""
    rows = []
    for level, techniques in by_level(records).items():
        unused = []
        for code, name in techniques:
            used = made_by(records, code)
            if not used:
                unused.append(name)
                continue
            cells = ""
            for key in SOURCES:
                here = "".join(idea_mark(records, idea) for idea in used if key in domain_keys(idea))
                cells += f'<td class="cell">{here or UNTRIED}</td>'
            mine = note("Exploration technique: " + name, "Note", small=True)
            rows.append(f'<tr><td class="op"><code>L{level}</code>{e(name)}{reframing_word(level)}{mine}</td>{cells}</tr>')
        if unused:
            rows.append(f'<tr class="untried"><td colspan="{len(SOURCES) + 1}"><code>L{level}</code>not used yet: {e(", ".join(unused))}</td></tr>')

    def total(key: str) -> str:
        mine = [idea for idea in records.ideas if key in domain_keys(idea)]
        far = sum(1 for idea in mine if records.stage_of(idea) in STAGES[5:])
        dead = sum(1 for idea in mine if records.stage_of(idea) == DEAD_END)
        return f'<td class="cell"><b>{len(mine)} ideas</b><span class="sub">{far} reached a text' + (f", {dead} a dead end" if dead else "") + "</span></td>"

    def heading(key: str) -> str:
        apart = '<span class="sub">not a domain</span>' if key == EARLIER.key else ""
        return f'<th class="l">{domain(key)}{apart}</th>'

    headings = "<th>Exploration technique, by level of your manual</th>" + "".join(heading(key) for key in SOURCES)
    foot = "<tfoot><tr><td><b>Each column so far</b></td>" + "".join(total(key) for key in SOURCES) + "</tr></tfoot>"
    return f'<table class="grid"><thead><tr>{headings}</tr></thead><tbody>{"".join(rows)}</tbody>{foot}</table>'


def together(records: Records, left: str, right: str) -> list[Row]:
    """The ideas whose pictures came from just these domains: one domain alone when both are the same, else the two together."""
    return by_number([idea for idea in records.ideas if {key for key in domain_keys(idea) if key in DOMAINS} == {left, right}])


def search_counts(records: Records) -> Row:
    """How much of the search on this opening has been gone through. Every figure is counted from the ideas' own record."""
    used = {code for idea in records.ideas for code in technique_codes(idea)}
    reframing = [code for code, _ in records.operators if level_of(code) == REFRAMING_LEVEL]
    pairs = list(combinations(DOMAINS, 2))
    return {
        "techniques": len(records.operators),
        "used": len(used),
        "reframing": len(reframing),
        "reframing_used": sum(1 for code in reframing if code in used),
        "gone": sum(1 for key in DOMAINS if any(key in domain_keys(idea) for idea in records.ideas)),
        "pictures": sum(1 for idea in records.ideas for frame in idea["frames"] if domain_key(frame) in DOMAINS),
        "pairs": len(pairs),
        "unmet": [pair for pair in pairs if not together(records, *pair)],
        "pairings": len({(code, key) for idea in records.ideas for code in technique_codes(idea) for key in domain_keys(idea) if key in DOMAINS}),
    }


def pair_words(pair: tuple[str, str]) -> str:
    left, right = pair
    return f"{DOMAINS[left].name.lower()} × {DOMAINS[right].name.lower()}"


def domain_matrix(records: Records) -> str:
    """Domain by domain: on the diagonal a domain used alone, off it two domains set against each other."""
    rows = ""
    for row, left in enumerate(DOMAINS):
        cells = ""
        for column, right in enumerate(DOMAINS):
            if column < row:
                cells += '<td class="cell mirror"></td>'
                continue
            marks = "".join(idea_mark(records, idea) for idea in together(records, left, right))
            words = DOMAINS[left].name + " alone" if column == row else pair_words((left, right)).replace(" × ", " against ")
            mine = note("Exploration: " + words, "Note", small=True)
            if column == row:
                cells += f'<td class="cell alone"><span class="sub">alone</span>{marks or untried("not used alone yet")}{mine}</td>'
            else:
                cells += f'<td class="cell">{marks or untried("not met yet")}{mine}</td>'
        rows += f'<tr><th class="l">{domain(left)}</th>{cells}</tr>'
    headings = "<th></th>" + "".join(f'<th class="l">{domain(key)}</th>' for key in DOMAINS)
    return f'<table class="grid matrix"><thead><tr>{headings}</tr></thead><tbody>{rows}</tbody></table>'


def pictures_table(records: Records) -> str:
    """Each picture borrowed from a domain: the technique that took it and the idea it gave."""
    rows = [
        (domain(key), e(picture(frame)), e(operator_names(idea)), idea_mark(records, idea))
        for key in DOMAINS
        for idea in by_number(records.ideas)
        for frame in idea["frames"]
        if domain_key(frame) == key
    ]
    return table(("Domain", "The picture borrowed", "Taken by", "The idea it gave"), rows)


def next_step(records: Records) -> Row:
    """The page's one standing question, as a card the owner answers where the work is."""
    counts = search_counts(records)
    never = counts["techniques"] - counts["used"]
    options = []
    if counts["unmet"]:
        options.append(
            {
                "label": "Set " + pair_words(counts["unmet"][0]).replace(" × ", " against "),
                "effect": f"A frame collision of the one pair of your domains that has not met here. It becomes step {len(records.run_steps) + 1} of run 1 and is written into the log below. No other model is asked.",
                "pick": True,
            }
        )
    options += [
        {
            "label": "Go through what is untried, in order",
            "effect": f"Claude works down the table below: each domain with the reframing techniques it has not met, then the {never} techniques not used at all. One step at a time, each written into the log.",
        },
        {"label": "A new domain first", "effect": "Name it in the note. It joins your library and is gone through on this opening before anything else."},
        {"label": "Nothing for now", "effect": "The opening rests and the work stays on the suite, as you decided on 29 Dec.", "pick": not counts["unmet"]},
    ]
    return {
        "id": "explore-next",
        "topic": "This opening",
        "question": "What is tried next on this opening?",
        "about": f"The search here has gone through {counts['gone']} of your {len(DOMAINS)} domains and used {counts['used']} of the manual's {counts['techniques']} exploration techniques. Nothing runs until you choose.",
        "options": options,
        "why": "It is the one pair that has not met, and it costs one step." if counts["unmet"] else "Every pair has met; what is next is yours to say.",
        "more": [["D13", ""], ["D28", ""]],
    }


def exploration(records: Records) -> str:
    counts = search_counts(records)
    unmet = " · ".join(pair_words(pair) for pair in counts["unmet"])
    steps = table(
        ("Step", "Technique and domain, what went in, what came out", "Made"),
        ((str(step["n"]), e(plain(step["text"])), " ".join(idea_ref(idea) for idea in step["ideas"])) for step in records.run_steps),
    )
    tiles = (
        kpi(f"{counts['gone']} of {len(DOMAINS)}", "domains of your library gone through", f"{counts['pictures']} pictures borrowed from them"),
        kpi(f"{counts['pairs'] - len(counts['unmet'])} of {counts['pairs']}", "pairs of domains set against each other", f"not met: {unmet}" if unmet else "every pair has met"),
        kpi(f"{counts['used']} of {counts['techniques']}", "exploration techniques used", f"{counts['reframing_used']} of the {counts['reframing']} on the reframing level"),
        kpi(
            f"{counts['pairings']} of {counts['techniques'] * len(DOMAINS)}",
            "pairings of a technique with a domain tried",
            "and a pairing can be tried again with another picture",
        ),
    )
    return (
        head(
            "Exploration",
            "How far the search on this opening has gone: the domains gone through, the pairs of domains that met, "
            "the exploration techniques used, and what is untried.",
            counted(),
        )
        + '<div class="tools"><span class="field sel" style="min-width:210px">Run 1 · 29 Dec</span>'
        f'<span class="dim small">{len(records.run_steps)} steps · {len(records.ideas)} ideas · no other model took part</span>'
        '<span class="grow"></span><a class="small" href="run.html">How a run looks while it is going</a></div>'
        f'<div class="row c4 stretch">{"".join(tiles)}</div>'
        '<div class="row c32">'
        + flat(
            "Domain by domain",
            "alone, and set against each other",
            domain_matrix(records),
            more='A domain lends a picture to an exploration technique. Your library: <a href="domains.html">Domains</a> · '
            '<a href="exploration-techniques.html">Exploration techniques</a>',
        )
        + ask_card(next_step(records), {}, folded=False, mark="yours to choose, any time")
        + "</div>"
        + flat(
            "Exploration technique by domain",
            f"{counts['used']} of {counts['techniques']} techniques used; a dot is a pairing not tried",
            technique_grid(records),
        )
        + '<div class="gap"></div>'
        + flat_fold("The pictures borrowed", f"{counts['pictures']} pictures: which technique took each, and the idea it gave", pictures_table(records))
        + '<div class="gap"></div>'
        + flat_fold("Run 1, step by step", f"{len(records.run_steps)} steps, from the opening's log, word for word", steps)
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
    proof = "".join(
        f"<li><b>{step['n']}</b><span>{e(step['text'])}</span>" + note(f"{claim['id']}, step {step['n']} of its proof", "Note", small=True) + "</li>" for step in claim["proof"]
    )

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
                f'<span class="mono nw">{e(check["id"])}</span>',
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
        head(
            "Feedback",
            "Everything anyone said about this opening's work: looks at statements, looks at the text, what colleagues suggested, the hub, and you.",
            counted() + note("The opening “" + OPENING_TITLE + "”", "Note on this opening"),
        )
        + '<div class="row c5 stretch">'
        f'<div class="card kpi"><b>{len(reviews)}</b><span>looks at statements</span><small>{critics} by a critic, who sees only the statement; {colleagues} by a colleague, who saw the log too</small></div>'
        f'<div class="card kpi"><b>{len(raised)}</b><span>points those looks raised</span><small>{records.open_objections()} still open</small></div>'
        f'<div class="card kpi"><b>{len(records.points)}</b><span>points on the text</span><small>from the looks at the text that waits</small></div>'
        f'<div class="card kpi"><b>{len(responses)}</b><span>suggestions by colleagues</span><small>{taken} taken, {len(responses) - taken} not; their agreement never raises trust</small></div>'
        '<div class="card kpi"><b>0</b><span>replies from the hub</span><small>nothing is posted yet</small></div></div>'
        '<div class="tools"><span class="seg"><span class="on">All</span><span>On statements</span><span>On the text</span><span>Colleagues</span><span>The hub</span><span>Yours</span></span>'
        '<span class="field sel">Statement: any</span><span class="grow"></span>'
        '<span class="small dim">Each row is one line; “in full” opens the rest. The point is Claude\'s record of what the model said</span></div>'
        + flat("Points raised on statements", f"{len(raised)} points; every one was tested before anything changed", points_raised)
        + '<div class="gap"></div>'
        + flat("Points raised on the text", f"{len(records.points)} points; {stood(records.points)}", points_table(records.points[:4]),
               f'{len(records.points) - 4} more, each in full, on <a href="text.html#points">the text\'s page</a>')
        + '<div class="row c2 gap">'
        + flat_fold("Looks that found nothing", f"{sum(len(found) for found in quiet.values())} looks. Open to see which statements they were.", nothing)
        + '<div class="stack">'
        + card("From the hub", '<p class="dim">Nothing yet: the text is not posted. <a href="hub-reply.html">How a reply would look</a></p>')
        + "</div></div>"
        + flat_fold("Colleague round 1: what they suggested", f"{len(records.colleagues['responses'])} suggestions by Fable 5.2 and Opus 5.5, who were shown the log and the ideas. Open to read them.", suggestions,
               f'<span class="off">{len(responses) - 6} more suggestions</span>')
    )
