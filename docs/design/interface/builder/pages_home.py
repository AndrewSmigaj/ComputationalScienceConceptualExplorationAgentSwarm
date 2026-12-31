"""Today, and the record: the decisions, one decision, and what was asked of other models."""

from __future__ import annotations

from data import Records, Row, plain
from parts import (
    LOOKS,
    SKETCHED_DECISION,
    act,
    acts,
    can,
    card,
    claim_ref,
    count,
    decision_ref,
    done,
    e,
    first_sentence,
    flat,
    head,
    requests_card,
    table,
    trust_bar,
    waits,
    when,
    who,
    yours,
)

MODELS = {"claude-fable-5-2": "Fable 5.2", "claude-opus-5-5": "Opus 5.5", "claude-opus-5-6": "Opus 5.6", "claude-sonnet-5-6": "Sonnet 5.6"}
# What each yes for questions allowed, in plain words. The records name a yes by a short internal name.
YES_WORDS = {
    "plan-1-step-3": "One short question to each of three models, to test that a model can be started clean",
    "plan-1-step-10-first-three": "The first three questions of the first experiment on critics, to measure the cost",
    "plan-1-step-11": "The first colleague round; its first question failed and the round stopped",
    "step-10-rest-fable": "The rest of the experiment on critics: the questions to Fable 5.2",
    "step-10-rest-opus-5-5": "The rest of the experiment on critics: the questions to Opus 5.5",
    "step-11-as-claude-works": "The colleague round again, each colleague working as Claude does",
    "hand-in-trial-1": "The first hand-in trial: looks at the statements and at the text",
    "hand-in-trial-2": "The second hand-in trial: looks by Opus 5.5 alone",
}


# ---------- today ----------


def queue_card(records: Records, whole: bool) -> str:
    """The one list of what waits for the owner. The same items and the same count wherever it is shown."""
    queue = records.queue()
    now = [item for item in queue if item["now"]]
    later = [item for item in queue if not item["now"]]

    def line(item: Row) -> str:
        detail = item["detail"] if whole else first_sentence(item["detail"]) if item["detail"] else ""
        return f'<li><b>{e(item["lead"])}</b>' + (f'<span class="sub">{e(detail)}</span>' if detail else "") + "</li>"

    buttons = acts(
        act("Look at the sketches", "Opens the pages of the second version, each beside its first.", "go"),
        act("Note to Claude", "Say what to change, or what to do next. It shows under your requests."),
    )
    asked = "".join(f'<li><b>{e(item["lead"])}</b><span class="sub">{e(item["detail"])}</span><div style="margin-top:10px">{buttons}</div></li>' for item in now)
    return yours(
        f"Waiting for you · {len(queue)}",
        "",
        f'<h3>Now · {len(now)}</h3><ul class="list">{asked}</ul>'
        f'<h3>When you like · {len(later)}</h3><ul class="list small">{"".join(line(item) for item in later)}</ul>'
        '<p class="small dim" style="margin-top:8px">Read from the decision log. The count is the same here, in the bar at the top and on Decisions.</p>',
        anchor="waiting",
    )


def today(records: Records) -> str:
    slice_claims = records.other_status.get("tasks/184b0b566a05", [])
    taken = sum(1 for row in records.colleagues["responses"] if row["taken"] == "taken")
    openings = (
        '<li><div class="spread"><a href="opening.html"><b>How slowly can a monotone formula shrink under random restrictions?</b></a></div>'
        f'<p class="small" style="margin:4px 0 8px">{waits("text approved · waits for the hub")}</p>'
        f'<p class="small dim" style="margin:3px 0 8px">{len(records.ideas)} ideas from 3 lenses · {len(records.claims)} statements · '
        f'{records.checks_passing()} of {len(records.checks)} checks pass · {len(records.reviews)} looks at statements</p>{trust_bar(records, "")}</li>'
        '<li><span class="off"><b>A floor on one slice of clique</b></span>'
        f'<p class="small" style="margin:4px 0">{waits("note written · held by your pause")}</p>'
        f'<p class="small dim">3 ideas (W, S, T) over two runs · {len(slice_claims)} statements · its ideas are in its log, not yet in a ranked list</p></li>'
        '<li><span class="off"><b>Kernel pairs of rank-four Hessians</b></span>'
        '<p class="small dim" style="margin-top:4px">The first try, before the process was written: a finding drafted, no statements recorded</p></li>'
    )
    lately = (
        ("31 Dec, 08:07", "Four UI/UX critics finished their first look at the sketches: 6.1 of 10 on average; the bar of 8 is not met."),
        ("31 Dec, 07:09", "The hub was looked at once: still switched off."),
        ("30 Dec, 22:35", f"Statement {claim_ref('S17')} checked by hand and by script: noise is a restriction filled in twice."),
        ("30 Dec, 22:28", "You said yes: the second trial's text goes when the hub is back."),
        ("30 Dec, 15:25", "The second hand-in trial ended: 10 questions to Opus 5.5, 127,215 tokens."),
        ("30 Dec", f"{len(records.references)} sources opened and a passage kept from each."),
        ("29 Dec", f"Colleague round 1: {len(records.colleagues['responses'])} suggestions, {taken} taken."),
    )
    feed = "".join(f"<li><time>{at}</time><div>{what}</div></li>" for at, what in lately)
    questions = sum(row["questions"] for row in records.asked)
    return (
        head("Today", "Thursday 31 December 2026. What waits for you, what you asked for, what is moving without you, and where each opening stands.")
        + '<div class="row c32"><div class="stack">'
        + queue_card(records, whole=False)
        + requests_card()
        + "</div><div class=\"stack\">"
        + card(
            "Moving without you",
            '<ul class="list"><li><b>Posting the answer on the hub</b>'
            f'<p class="small" style="margin:4px 0">{waits("waits for the hub")}</p>'
            '<p class="small dim">You said yes on 30 Dec, 22:28, and that yes lifts your pause for this one text. What holds it is the hub: it is switched off. '
            'Claude looks once at the start of each working session, never in a loop. <a href="text.html">The text</a></p></li>'
            '<li><b>The note for “A floor on one slice of clique”</b>'
            f'<p class="small" style="margin:4px 0">{waits("held by your pause")}</p>'
            '<p class="small dim">Your pause on taking part (29 Dec) holds it. It goes only when you say so.</p></li></ul>',
        )
        + card("Openings", f'<ul class="list">{openings}</ul>', '<a href="hub-board.html">start one from the hub</a>')
        + card("Lately", f'<ul class="feed">{feed}</ul>'
               f'<p class="small dim" style="margin-top:8px">Written by hand for the sketch; the built page reads it from the records. '
               f'{questions} questions have been put to other models so far: <a href="lab.html">the whole list</a>.</p>')
        + "</div></div>"
    )


# ---------- the decisions ----------


def decisions(records: Records) -> str:
    def standing_row(number: str, title: str, day: str) -> tuple[str, str, str]:
        note = records.decision_notes.get(number, {})
        said = note.get("the decision") or next(iter(note.values()), "")
        return (
            decision_ref(number),
            f"<b>{e(title)}</b>" + (f'<span class="sub">{e(first_sentence(said))}</span>' if said else ""),
            f'<span class="nw small dim">{when(day)}</span>',
        )

    def allowed_row(row: Row) -> tuple[str, str, str, str]:
        used = not row["state"].lower().startswith("open")
        return (
            f'<span class="nw small">{e(when(row["when"]))}</span>',
            e(first_sentence(row["what"])),
            f'<span class="dim">{e(first_sentence(row["not"]))}</span>',
            (done("used") if used else waits("open")) + f'<span class="sub">{e(first_sentence(row["state"].split(": ", 1)[-1]))}</span>',
        )

    standing = table(("", "The decision, and its first sentence", "Day"), (standing_row(*row) for row in reversed(records.decisions)))
    allowed = table(("When", "What you allowed, once", "What it did not cover", "Where it stands"), (allowed_row(row) for row in reversed(records.go_aheads)))
    return (
        head("Decisions", "What waits for you, what you decided, and what you allowed once. This page is read from the decision log; nothing on it is typed twice.")
        + '<div class="tools"><span class="field grow">Search the decisions…</span>'
        f'<span class="small dim">On this page:</span> <a href="#waiting">Waiting for you · {len(records.waiting)}</a> · '
        f'<a href="#standing">Standing decisions · {len(records.decisions)}</a> · <a href="#allowed">Allowed once · {len(records.go_aheads)}</a></div>'
        '<div class="row c32"><div class="stack">'
        + queue_card(records, whole=True)
        + "</div><div class=\"stack\">"
        + card("How to read this", '<p class="small">A standing decision holds until you change it. A yes given once covers one thing and is then used up. '
               "Claude never writes a rule in your name without a message of yours behind it. Your own words are not kept here: a decision is recorded in plain words.</p>")
        + flat("Standing decisions", "latest first; a number opens the decision", standing, anchor="standing")
        + "</div></div>"
        + flat("Allowed once", "latest first", allowed, anchor="allowed")
    )


def decision(records: Records) -> str:
    number = SKETCHED_DECISION
    title, day = next((title, day) for other, title, day in records.decisions if other == number)
    note = records.decision_notes[number]
    named_by = [(other, title_) for other, title_, _ in records.decisions if other != number and number in " ".join(map(str, records.decision_notes.get(other, {}).values()))]
    allowed = [row for row in records.go_aheads if number in row["what"] + row["state"]]
    waiting = [plain(text) for text in records.waiting if number in text]
    fields = "".join(f"<h3>{e(label.capitalize())}</h3><p>{e(plain(words))}</p>" for label, words in note.items())
    links = "".join(f"<li>{decision_ref(other)} {e(text)}</li>" for other, text in named_by)
    links += "".join(f'<li><b>Allowed once, {e(when(row["when"]))}</b><span class="sub">{e(first_sentence(row["what"]))}</span></li>' for row in allowed)
    links += "".join(f'<li><b>Waiting for you</b><span class="sub">{e(first_sentence(text))}</span></li>' for text in waiting)
    return (
        '<div class="head"><p class="back"><a href="decisions.html">Decisions</a> › one decision</p>'
        f'<h1>{e(title)}</h1><div class="meta"><span class="ref">{e(number)}</span><span class="chip">standing since {when(day)}</span></div></div>'
        '<div class="row c21"><div class="stack">'
        + card("", fields)
        + "</div><div class=\"stack\">"
        + card("Named by", f'<ul class="list small">{links}</ul>' if links else '<p class="small dim">Nothing else names it.</p>', "other entries of the log that point at it")
        + card("Where it shows on these pages", '<ul class="list small"><li><a href="lab.html">Asked of other models</a><span class="sub">who answers what</span></li>'
               '<li><a href="process.html">Process</a><span class="sub">handing in, step 5: the looks</span></li></ul>')
        + can("Change this decision", acts(act("Note to Claude", "Say what should change. A decision changes only by a message of yours; the change gets its own entry, and this one stays in the log.")))
        + "</div></div>"
    )


# ---------- what was asked of other models ----------


def lab(records: Records) -> str:
    questions = sum(row["questions"] for row in records.asked)
    tokens = sum(row["tokens"] for row in records.asked)
    days = sorted({row["first"] for row in records.asked})
    by_model = []
    for model, name in MODELS.items():
        mine = [row for row in records.asked if row["model"] == model]
        if mine:
            by_model.append((who("model", name), str(sum(row["questions"] for row in mine)), count(sum(row["tokens"] for row in mine))))
    asked = table(
        ("First asked", "What your yes allowed", "Model", "Questions", "Tokens", "Not answered"),
        (
            (when(row["first"]), f'{e(YES_WORDS.get(row["yes"], row["yes"]))} <a class="small" href="decisions.html#allowed">the yes</a>', who("model", MODELS.get(row["model"], row["model"])),
             str(row["questions"]), count(row["tokens"]), str(row["failed"]) if row["failed"] else '<span class="faint">–</span>')
            for row in records.asked
        ),
        frozenset({3, 4, 5}),
    )
    rules = (
        ("Checks and looks", "Opus 5.5 alone, at the thinking setting Claude itself works at", decision_ref("D24")),
        ("Exploring ideas", "Fable 5.2", decision_ref("D23")),
        ("Not asked until you say so", "Opus 5.6 and Sonnet 5.6", decision_ref("D17")),
        ("Limits", "none of Claude's making; a run that is cut off or hangs is stopped and reported", decision_ref("D22")),
        ("Every question", "under a yes of yours that names the models and the purpose", decision_ref("D21")),
    )
    experiments = table(
        ("Experiment", "What it tried", "Questions"),
        ((f'<span class="mono">{e(row["id"])}</span>', e(first_sentence(row["what"])), str(len(row["questions"]))) for row in records.experiments),
        frozenset({2}),
    )
    return (
        head("Asked of other models", "Every question put to another model: who was asked, what your yes allowed, and what it took. "
             "A critic sees only what its look gives it; a colleague sees more, and its agreement never raises trust.")
        + '<div class="row c3 stretch">'
        f'<div class="card kpi"><b>{count(tokens)}</b><span>tokens over {questions} questions, {when(days[0])} to {when(days[-1])}</span>'
        '<small>No question is waiting. Every yes you gave is used.</small></div>'
        + flat("By model", "", table(("Model", "Questions", "Tokens"), by_model, frozenset({1, 2})))
        + card("Who answers what", '<ul class="list small">' + "".join(f"<li><b>{e(what)}</b> {ref}<span class=\"sub\">{e(rule)}</span></li>" for what, rule, ref in rules) + "</ul>")
        + "</div>"
        + flat("Questions, by the yes that covered them", "one row for each yes and model", asked,
               "Not answered: the question came back declined, cut off or empty. Such a question is not asked again by itself, and it is not reworded.")
        + '<div class="row c12 gap">'
        + card("The looks a critic can take", '<ul class="list small">' + "".join(f"<li><b>{e(name)}</b><span class=\"sub\">{e(what)}</span></li>" for name, what in LOOKS.items()) + "</ul>")
        + flat("Experiments on the critics themselves", "does a look catch a planted mistake?", experiments)
        + "</div>"
    )
