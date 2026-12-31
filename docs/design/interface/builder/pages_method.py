"""The method: the two paths a piece of work takes, the lenses and operators, and the technique library."""

from __future__ import annotations

from data import DEAD_END, LENSES, OWNERS_LENSES, STAGES, TRUST_WORDS, Records, lens_keys, plain
from pages_opening import idea_mark, pairs_table
from parts import LOOKS, act, acts, can, card, e, first_sentence, flat, head, lens, standing_lens, table, trust, waits, who

# What each step does, in plain words. Claude's wording of the two process pages; the step names are theirs.
RUN_GLOSS = (
    "you pick the question, or approve a pick",
    "the ask, what it feeds, its children, and the whole thread",
    "one line for what is open, what is proved next to it, and why the proof stops there",
    "the lenses are yours to give (your manual calls them frames); Claude does not choose them",
    "operators from your manual, reframes and collisions first; every step is logged",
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
RUN_SHOWS = {5: "lenses.html", 6: "ideas.html", 8: "checks.html", 9: "statement.html", 10: "statements.html", 12: "techniques.html"}
HAND_SHOWS = {2: "text.html", 5: "feedback.html", 10: "text-before.html", 11: "hub-reply.html"}
STAGE_STEPS = (
    ("Chosen", "run, step 1"),
    ("Read", "run, steps 2 and 3"),
    ("Lenses run", "run, steps 4 and 5"),
    ("Ideas ranked", "run, steps 6 and 7"),
    ("Checked", "run, steps 8 to 10"),
    ("Looked at", "handing in, steps 5 to 7"),
    ("Text", "handing in, steps 1 to 4 and 8 to 10"),
    ("On the hub", "handing in, step 11"),
)
TRUST_KEY = {
    "checked": ("a machine covers every part: a Lean file compiles, or a script's output settles it", "proved (Lean) or computed (script)"),
    "partly checked": ("a machine covers a part; the rest is a proof by hand", "proved or computed for that part, argued for the rest"),
    "by hand": ("a proof in numbered steps; no machine", "argued"),
    "cited": ("an opened source says it, and the passage is kept", "cited"),
    "idea only": ("nothing holds it yet", "nothing: the sentence is left out, or says “not checked”"),
}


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
        ("Which opening, and which lenses", "they are yours to choose"),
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
        '<p class="small dim" style="margin:-6px 0 16px">A shaded step is yours. The dashed step is where work waits. “Where it shows” opens the page that holds a step\'s result for the monotone-formula opening.</p>'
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


def lenses_operators(records: Records) -> str:
    cards = ""
    for key, one in LENSES.items():
        mine = [idea for idea in records.ideas if key in lens_keys(idea)]
        stages = [records.stage_of(idea) for idea in mine]
        reached = [(word, sum(1 for stage in stages if stage != DEAD_END and STAGES.index(stage) >= STAGES.index(word))) for word in STAGES[2:6]]
        cards += (
            f'<div class="card"><div class="spread">{lens(key)}<span class="kpi"><b style="font-size:22px">{len(mine)} <span style="display:inline;font-weight:400">ideas</span></b></span></div>'
            f'<p class="small dim" style="margin:2px 0 10px">{e(one.owners_words) if one.owners_words != one.name.lower() else "one of your three lenses"}</p>'
            '<dl class="kv small" style="grid-template-columns:1fr auto">'
            + "".join(f"<dt>{e(word)}, or further</dt><dd>{number}</dd>" for word, number in reached)
            + f"<dt>dead ends</dt><dd>{stages.count(DEAD_END)}</dd></dl></div>"
        )
    by_level: dict[str, list[tuple[str, str]]] = {}
    for code, name in records.operators:
        by_level.setdefault(code[5], []).append((code, name))
    rows, used = [], 0
    for level, operators in by_level.items():
        untried = []
        for code, name in operators:
            made = [idea for idea in records.ideas if any(text.startswith(code) for text in idea["operators"])]
            if not made:
                untried.append(name)
                continue
            used += 1
            rows.append(f'<tr><td class="op"><code>L{level}</code>{e(name)}</td><td class="num">{len(made)}</td><td>{"".join(idea_mark(records, idea) for idea in made)}</td></tr>')
        if untried:
            rows.append(f'<tr class="untried"><td colspan="3"><code>L{level}</code>not tried yet: {e(", ".join(untried))}</td></tr>')
    operators_table = f'<table class="grid"><thead><tr><th>Operator, by level of your manual</th><th class=num>Ideas</th><th>Which, and how far each got</th></tr></thead><tbody>{"".join(rows)}</tbody></table>'
    standing = "".join(f"<p>{standing_lens(key)}</p>" for key in OWNERS_LENSES)
    return (
        head("Lenses and operators", "Your exploration method at work: what each lens and each operator has given so far, and how far its ideas got. "
             "One opening is recorded in this form; the first opening's ideas (W, S, T) are still in its log.")
        + f'<div class="row c4 stretch">{cards}</div>'
        '<div class="row c32">'
        + flat("Operators, from your field manual", f"{used} of {len(records.operators)} tried so far; an idea in bold reached a text", operators_table)
        + '<div class="stack">'
        + flat("Where two of your lenses met", "on the monotone-formula opening", pairs_table(records))
        + can(
            "Your standing lenses",
            standing
            + '<div style="margin-top:12px">'
            + acts(act("+ Add a lens", "It joins your standing lenses: offered, already ticked, whenever you start an opening. No run that was made changes."))
            + "</div>",
        )
        + "</div></div>"
    )


def technique_mark(words: str) -> str:
    """The library says how far an entry is trusted in its own words; the first words are put on the one scale."""
    low = words.lower()
    if low.startswith("cited from memory"):
        return waits("from memory: not for a text")
    if low.startswith("cited"):
        return trust("cited")
    if low.startswith("by hand"):
        return trust("by hand")
    if low.startswith("on the hub"):
        return '<span class="chip">accepted on the hub</span>'
    return trust("checked" if low == "checked by script" else "partly checked")


def techniques(records: Records) -> str:
    ours = sum(1 for row in records.techniques if "ours" in row["origin"] or "our instance" in row["origin"])
    rows = (
        (
            f'<b class="mono">{e(row["entry"])}</b>',
            e(row["origin"]),
            f'{technique_mark(row["trust"])}<span class="sub">{e(row["trust"])}</span>',
            e(first_sentence(records.used[row["entry"]])) if row["entry"] in records.used else '<span class="faint">not written down</span>',
            f'<span class="dim">{e(plain(row["when"]))}</span>',
        )
        for row in records.techniques
    )
    return (
        head("Techniques", "The library: known techniques and moves of our own, each with where it comes from, how far it is trusted and where we used it. "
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
            "the mark is read from the first words of the entry's own line, which is shown under it",
            table(("Entry", "Where it comes from", "How far it is trusted", "Where we used it", "Reach for it when"), rows),
        )
        + '<div class="gap"></div>'
        + card("Seen and not filed yet", '<ul class="bul small"><li>Shrinkage with high probability, biased restrictions, relay networks and percolation: touched by a run, not read up.</li>'
               "<li>Symmetric circuits and counting logic: one small check exists; no entry until it is read up.</li>"
               "<li>Work after 1996 on slice functions: not looked at.</li></ul>")
    )
