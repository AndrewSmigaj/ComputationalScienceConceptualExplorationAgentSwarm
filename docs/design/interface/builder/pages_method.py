"""The method: the two paths a piece of work takes, the exploration techniques, the domains, and the library of known techniques."""

from __future__ import annotations

import prose
from data import (
    DOMAINS,
    ROOT,
    STAGES,
    TRUST_WORDS,
    Records,
    by_number,
    domain_key,
    domain_keys,
    picture_name,
    plain,
)
from pages_exploration import idea_mark, technique_table
from parts import (
    LOOKS,
    OPENING_STAGES,
    OPENING_TITLE,
    SKETCHED_IDEA,
    TRUST_KEY,
    can,
    card,
    chip,
    counted,
    domain,
    e,
    first_sentence,
    flat,
    head,
    idea_ref,
    kpi,
    note,
    table,
    trust,
    who,
)
from search import collision_words, counts, steps_of, steps_with

# What each step does, in plain words. Claude's wording of the two process pages; the step names are theirs.
RUN_GLOSS = (
    "you pick the question, or approve a pick",
    "the ask, what it feeds, its children, and the whole thread",
    "one line for what is open, what is proved next to it, and why the proof stops there",
    "the domains are yours to give (your manual calls them frames); Claude does not choose them",
    "steps from your manual: a frame collision brings a domain in, alone or chained with other techniques; an idea found can start the next step; every step is logged",
    "for each idea: is it known already, is it new against the board, can a small case test it",
    "a search in general terms; each paper is opened and read",
    "a script for each question, its results saved beside it",
    "the checked statements written in Lean and compiled",
    "each statement gets the word for how far it is trusted",
    "the steps, the statements, what was not checked, what to check next",
    "what the run used or made goes into the technique library",
    "what was found, what is checked, what is by hand, and what waits for you",
)
HAND_GLOSS = (
    "what it asks for, which values it names, what form it wants",
    "every sentence that asserts something rests on a statement and carries one of the six words",
    "every check passes and is up to date; every number has its source",
    "a source is opened and the passage kept, or the sentence is left out",
    "one model, Opus 5.5, shown only what the look gives it; asked under a yes of yours",
    "by a check or a worked argument; a point that stands narrows the sentence or cuts it",
    "the text as changed is read once more",
    "what the question did not ask for is cut; sentences are not squeezed",
    "the privacy check on the exact text, and the hub read again",
    "you read one page and say yes to the exact text",
    "the thread is watched; a slip is corrected in the open, with your yes each time",
)
RUN_SHOWS = {5: "exploration.html", 6: "ideas.html", 8: "checks.html", 9: "statement.html", 10: "statements.html", 12: "techniques.html"}
HAND_SHOWS = {2: "text.html", 5: "feedback.html", 10: "text-before.html", 11: "hub-reply.html"}
# The steps of the two process pages behind each stage of an opening, in the stages' own order.
STAGE_STEPS = tuple(
    zip(
        OPENING_STAGES,
        (
            "run, step 1",
            "run, steps 2 and 3",
            "run, steps 4 and 5",
            "run, steps 6 and 7",
            "run, steps 8 to 10",
            "handing in, steps 5 to 7",
            "handing in, steps 1 to 4 and 8 to 10",
            "handing in, step 11",
        ),
        strict=True,
    )
)


def step_list(titles: list[str], gloss: tuple[str, ...], shows: dict[int, str], mine: set[int], asked: set[int], states: dict[int, str]) -> str:
    """One path, step by step: what the step is, in plain words, who acts, and where its result shows."""
    out = ""
    for number, title in enumerate(titles, start=1):
        actor = who("you", "you") if number in mine else who("claude", "Claude")
        if number in asked:
            actor = who("model", "another model") + " " + who("you", "your yes")
        link = f' <a class="small" href="{shows[number]}">where it shows</a>' if number in shows else ""
        css = states.get(number, "done") + (" mine" if number in mine else "")
        out += f'<li class="{css}"><span class="n">{number}</span><div>{e(title)}{link}<small>{e(gloss[number - 1])}</small></div><span>{actor}</span></li>'
    return f'<ol class="vsteps">{out}</ol>'


def process(records: Records) -> str:
    ready = "".join(f"<li>{e(item)}</li>" for item in records.ready_when)
    yes_list = (
        ("Which opening, and which domains", "they are yours to choose"),
        ("What is worked on next", "Claude recommends; you say"),
        ("Taking a task on the hub", "public, on your account, and it holds the task from others"),
        ("Posting, and any correction after it", "public, and it cannot be taken back"),
        ("A question to another model", "a yes says which model, in which role and for what"),
        ("A helper agent", "what it does, its model and its cost are said first"),
        ("Installing anything", "it changes your computer"),
    )
    key = table(
        ("The word on a statement", "What holds the statement", "A sentence that rests on it may say"),
        ((trust(word), e(TRUST_KEY[word][0]), e(TRUST_KEY[word][1])) for word in TRUST_WORDS),
    )
    stages = table(("Stage on an opening's summary", "The steps behind it"), ((f"<b>{e(name)}</b>", e(steps)) for name, steps in STAGE_STEPS))
    last = len(records.hand_in_titles)
    return (
        head("Process", "The two paths every piece of work takes, who acts at each step, and what always needs your word. The step names are read from the two process pages; the line under each is Claude's plain wording of it.")
        + '<div class="row c2">'
        + card("An exploration run", step_list(records.run_titles, RUN_GLOSS, RUN_SHOWS, {1, 4}, set(), {}),
               "two of the three openings went through it; the first try came before it")
        + card("Handing a text in to the hub", step_list(records.hand_in_titles, HAND_GLOSS, HAND_SHOWS, {10}, {5}, {last: "hold"}),
               'one text is at the last step: <a href="text.html">it waits for the hub</a>')
        + "</div>"
        '<p class="small dim" style="margin:-6px 0 16px">A shaded step is yours. The dashed step is where work waits: the text is at step 11, posting. Its own page shows the same wait in its list of ten conditions, at the ninth (the hub is read again just before). “Where it shows” opens the page that holds a step\'s result for the monotone-formula opening.</p>'
        + flat("One scale of trust", "proposed: how the word on a statement and the word in a text fit together", key, anchor="trust")
        + '<p class="small dim" style="margin:8px 0 16px">A name that begins with R- is an idea; one that begins with S- is a statement worked out from an idea. '
        "An idea carries none of these words: it has a stage (five boxes), and only its statements are trusted or not. "
        "“Observed” is the sixth word a text may use: a pattern seen in computed cases, with the range said. Beside the word, each statement also says whether its checks are up to date, whether another model has looked, and whether it is known already.</p>"
        '<div class="row c3">'
        + card("What needs your yes, every time", '<ul class="list small">' + "".join(f"<li><b>{e(what)}</b><span class=\"sub\">{e(why)}</span></li>" for what, why in yes_list) + "</ul>")
        + flat("The eight stages of an opening", "and the steps behind each", stages, anchor="stages")
        + card("The looks another model can take", '<ul class="list small">' + "".join(f"<li><b>{e(name)}</b><span class=\"sub\">{e(what)}</span></li>" for name, what in LOOKS.items()) + "</ul>")
        + "</div>"
        + card("A text is ready to go when", f'<ol class="bul small" style="list-style:decimal;columns:2;column-gap:40px">{ready}</ol>')
    )


def exploration_techniques(records: Records) -> str:
    numbers = counts(records)
    steps = steps_of(records)
    most = max((len(steps_with(steps, code)), name) for code, name in records.operators)
    chained = [step for step in steps if len(step.chain) > 1]
    colliding = sum(1 for step in chained if step.collides)
    tiles = (
        kpi(f"{numbers['used']} of {numbers['techniques']}", "techniques used in a chain so far", "on the one opening recorded in this form"),
        kpi(
            f"{len(chained)} of {numbers['steps']}",
            "steps that chained two techniques or more",
            f"a frame collision is in {colliding} of them; in {numbers['unwritten']} the log does not write it †",
        ),
        kpi(str(most[0]), "steps with the technique used most", most[1]),
        kpi(str(numbers["techniques"] - numbers["used"]), "techniques not used yet", "listed under each level below"),
    )
    return (
        head(
            "Exploration techniques",
            "The operators of your field manual: the moves that make ideas. A step of the search chains one or more of them. "
            "Frame Collision is the one that brings a domain in.",
            counted(),
        )
        + f'<div class="row c4 stretch">{"".join(tiles)}</div>'
        + flat(
            "The techniques, by level of your manual",
            "the steps each was in, what it was chained with, and the ideas those steps made",
            technique_table(records),
            more='They are described in <a href="doc-conceptual-exploration-field-manual.html">your field manual</a>. '
            'Where each was used on the opening: <a href="exploration.html">Exploration</a>. '
            "† A step that borrowed a picture from a domain without naming a frame collision is counted as one: Claude’s reading of your account of 31 Dec.",
        )
    )


# The openings in the side bar, and what the records hold of each one's exploration. Read from the three task folders.
OTHER_OPENINGS = (
    ("A floor on one slice of clique", "used · in its log, not yet in this form"),
    ("Kernel pairs of rank-four Hessians", "no exploration run"),
)


def domain_card(records: Records, key: str) -> str:
    one = DOMAINS[key]
    mine = by_number([idea for idea in records.ideas if key in domain_keys(idea)])
    taken = [(picture_name(frame), idea) for idea in mine for frame in idea["frames"] if domain_key(frame) == key]
    met = [DOMAINS[other].name.lower() for other in DOMAINS if other != key and any({key, other} <= set(step.domains) for step in steps_of(records))]
    far = sum(1 for idea in mine if records.stage_of(idea) in STAGES[5:])
    pictures = "".join(f'<li>{e(name)} <span class="faint">→</span> {idea_mark(records, idea)}</li>' for name, idea in taken)
    words = e(one.owners_words) if one.owners_words != one.name.lower() else "one of your first three"
    return (
        f'<div class="card"><div class="spread">{domain(key)}<span class="small dim">{len(taken)} pictures · {len(mine)} ideas</span></div>'
        f'<p class="small dim" style="margin:2px 0 10px">{words}</p>'
        f'<h3>Pictures borrowed so far</h3><ul class="bul small">{pictures}</ul>'
        '<dl class="kv small" style="margin-top:10px">'
        f'<dt>Set against</dt><dd>{e(", ".join(met)) if met else "no other domain yet"}</dd>'
        f"<dt>Reached a text</dt><dd>{far} of its {len(mine)} ideas</dd></dl>"
        f'<div style="margin-top:10px">{note("The domain " + one.name, "Note on this domain")}</div></div>'
    )


def domains(records: Records) -> str:
    numbers = counts(records)
    untried = " · ".join(collision_words(combo) for combo in numbers["untried"])
    here = [f"{sum(1 for idea in records.ideas for frame in idea['frames'] if domain_key(frame) == key)} pictures" for key in DOMAINS]
    by_opening = table(
        ("Opening", *(domain(key) for key in DOMAINS)),
        (
            (f'<a href="exploration.html">{e(OPENING_TITLE)}</a>', *here),
            *((e(title), *(f'<span class="dim">{e(state)}</span>' for _ in DOMAINS)) for title, state in OTHER_OPENINGS),
        ),
    )
    tiles = (
        kpi(str(len(DOMAINS)), "domains in your library", "machine learning, biology, aerodynamics"),
        kpi(str(numbers["pictures"]), "pictures borrowed so far", "on the one opening recorded in this form"),
        kpi(
            f"{numbers['collisions'] - len(numbers['untried'])} of {numbers['collisions']}",
            "collisions tried from the opening",
            f"not tried: {untried}" if untried else "each domain alone and each pair",
        ),
        kpi(f"{len(numbers['starts'])} of {numbers['ideas']}", "ideas a step has started from", "from each, every collision can be tried again"),
    )
    return (
        head(
            "Domains",
            "Your library of domains: the fields a picture is borrowed from. A domain is no technique of its own. "
            "It comes into the search through a frame collision: set against the starting point itself, or against another domain.",
            counted(),
        )
        + f'<div class="row c4 stretch">{"".join(tiles)}</div>'
        + f'<div class="row c3 stretch">{"".join(domain_card(records, key) for key in DOMAINS)}</div>'
        + '<div class="row c32">'
        + flat("Opening by domain", "which openings each domain has been gone through on", by_opening)
        + can(
            "The library is yours",
            '<p class="small" style="margin-bottom:10px">Claude adds no domain (your decision of 28 Dec). A domain you add is offered, already ticked, '
            "whenever an opening starts, and stands here as not gone through until a run uses it. As the library grows, the domains "
            "least used come first, so that all of them are gone through.</p>"
            + note("Domains: a domain to add to the library", "Add a domain"),
        )
        + "</div>"
    )


def technique_mark(words: str) -> str:
    """The library says how far an entry is trusted in its own words; the first words are put on the one scale."""
    low = words.lower()
    if low.startswith("cited from memory"):
        return chip("from memory: not for a text")
    if low.startswith("cited"):
        return trust("cited")
    if low.startswith("by hand"):
        return trust("by hand")
    if low.startswith("on the hub"):
        return '<span class="chip">accepted on the hub</span>'
    return trust("checked" if low == "checked by script" else "partly checked")


SKETCHED_TECHNIQUE = "similarity-variable"


def technique_ref(entry: str) -> str:
    """A library entry's name. One entry is sketched and opens; the others would open the same way."""
    if entry == SKETCHED_TECHNIQUE:
        return f'<a class="mono nw" href="technique.html"><b>{e(entry)}</b></a>'
    return f'<b class="mono nw off" title="its page is not sketched">{e(entry)}</b>'


def technique(records: Records) -> str:
    row = next(one for one in records.techniques if one["entry"] == SKETCHED_TECHNIQUE)
    text = prose.read((ROOT / "docs" / "techniques" / f"{SKETCHED_TECHNIQUE}.md").read_text(encoding="utf-8"), "At a glance")
    parts = "".join(
        card(e(section.title), f'<div class="doc">{section.body}</div><div style="margin-top:10px">{note("Known technique " + SKETCHED_TECHNIQUE + " › " + section.title, "Note on this part")}</div>')
        for section in text.sections
    )
    used = (
        f'<ul class="list small"><li>The idea it came with: {idea_ref(SKETCHED_IDEA)}</li>'
        f'<li>The opening: <a href="exploration.html">{e(OPENING_TITLE)}</a></li>'
        '<li>The text that rests on it: <a href="text.html">The answer, second trial</a></li></ul>'
    )
    return (
        '<div class="head"><p class="back"><a href="techniques.html">Known techniques</a> › one entry</p>'
        f'<h1>{e(text.title)}</h1><div class="meta"><span class="ref">{e(row["entry"])}</span>{technique_mark(row["trust"])}</div></div>'
        f'<div class="row c21"><div class="stack">{parts}</div><div class="stack">'
        + card("Where it comes from", f'<p class="small">{e(row["origin"])}</p>')
        + card("How far it is trusted", f'<p class="small">{e(row["trust"])}</p>')
        + card("Where we used it", used)
        + "</div></div>"
    )


def techniques(records: Records) -> str:
    ours = sum(1 for row in records.techniques if "ours" in row["origin"] or "our instance" in row["origin"])
    rows = (
        (
            technique_ref(row["entry"]),
            e(row["origin"]),
            f'{technique_mark(row["trust"])}<span class="sub">{e(row["trust"])}</span>',
            e(first_sentence(records.used[row["entry"]])) if row["entry"] in records.used else '<span class="faint">not written down</span>',
            f'<span class="dim">{e(plain(row["when"]))}</span>',
        )
        for row in records.techniques
    )
    return (
        head("Known techniques", "The library: known techniques and moves of our own, each with where it comes from, how far it is trusted and where we used it. "
             "A known technique is a result: it is filed, with where we used it that it had not been used.")
        + '<div class="row c4 stretch">'
        f'<div class="card kpi"><b>{len(records.techniques)}</b><span>entries</span></div>'
        f'<div class="card kpi"><b>{len(records.techniques) - ours}</b><span>known, from the literature or the hub</span></div>'
        f'<div class="card kpi"><b>{ours}</b><span>ours, or our instance of a known pattern</span></div>'
        '<div class="card kpi"><b>3</b><span>seen and not filed yet</span><small>listed under the table</small></div></div>'
        '<div class="tools"><span class="field grow">Search: what are you trying to do?</span>'
        '<span class="seg"><span class="on">All</span><span>Known</span><span>Ours</span></span><span class="field sel">How far trusted: any</span></div>'
        + flat(
            "The entries",
            "one entry is drawn and opens; a dotted underline marks the others",
            table(("Entry", "Where it comes from", "How far it is trusted", "Where we used it", "Reach for it when"), rows),
        )
        + '<div class="gap"></div>'
        + card("Seen and not filed yet", '<ul class="bul small"><li>Shrinkage with high probability, biased restrictions, relay networks and percolation: touched by a run, not read up.</li>'
               "<li>Symmetric circuits and counting logic: one small check exists; no entry until it is read up.</li>"
               "<li>Work after 1996 on slice functions: not looked at.</li></ul>")
    )
