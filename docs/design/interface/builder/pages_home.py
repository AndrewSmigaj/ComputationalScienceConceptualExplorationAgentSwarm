"""Today, and what was asked of other models."""

from __future__ import annotations

from data import Records
from pages_desk import desk_card
from parts import (
    LOOKS,
    card,
    claim_ref,
    count,
    decision_ref,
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


def today(records: Records) -> str:
    slice_claims = records.other_status.get("tasks/184b0b566a05", [])
    taken = sum(1 for row in records.colleagues["responses"] if row["taken"] == "taken")
    openings = (
        '<li><div class="spread"><a href="opening.html"><b>How slowly can a monotone formula shrink under random restrictions?</b></a></div>'
        f'<p class="small" style="margin:4px 0 8px">{waits("text approved · waits for the hub")}</p>'
        f'<p class="small dim" style="margin:3px 0 8px">{len(records.ideas)} ideas · 3 domains gone through · {len(records.claims)} statements · '
        f'{records.checks_passing()} of {len(records.checks)} checks pass · {len(records.reviews)} looks at statements</p>{trust_bar(records, "")}</li>'
        '<li><span class="off"><b>A floor on one slice of clique</b></span>'
        f'<p class="small" style="margin:4px 0">{waits("note written · held by your pause")}</p>'
        f'<p class="small dim">3 ideas over two runs · {len(slice_claims)} statements · its ideas are in its log, not yet in a ranked list</p></li>'
        '<li><span class="off"><b>Kernel pairs of rank-four Hessians</b></span>'
        '<p class="small dim" style="margin-top:4px">The first try, before the process was written: a finding drafted, no statements recorded</p></li>'
    )
    lately = (
        ("31 Dec, 14:36", "Exploration and Ideas are drawn again by your account of the search: steps, a tree, and the count down to candidates. The plan follows them."),
        ("31 Dec, 13:48", "The draft plan to build the first pages is written. It waits for your approval."),
        ("31 Dec, 13:41", "The sixth version of the opening's pages is drawn from that critic's points."),
        ("31 Dec, 12:47", "One fresh critic went through the fifth version: understanding 6, use 7, worth 7 of 10, and both things that had stalled were done."),
        ("31 Dec, 12:19", "The fifth version of the opening's pages is drawn from that critic's points."),
        ("31 Dec, 11:22", "One critic went through the opening's pages part by part: understanding 5, use 6, worth 7 of 10."),
        ("31 Dec, 10:10", "You named a change to the sketches: a field such as aerodynamics is a domain, and the techniques are what use it."),
        ("31 Dec", "Four UI/UX critics finished their second look at the sketches: 7.2 of 10 on average, after 6.1; the bar of 8 is not met."),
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
        head("Today", "Thursday 31 December 2026. What waits for you, where each opening stands, and what is moving without you.")
        + '<div class="row c32"><div class="stack">'
        + desk_card(records)
        + card("Openings", f'<ul class="list">{openings}</ul>', '<a href="hub-board.html#shortlist">start one from the hub</a>')
        + "</div><div class=\"stack\">"
        + card(
            "Moving without you",
            '<ul class="list"><li><b>Posting the answer on the hub</b>'
            f'<p class="small" style="margin:4px 0">{waits("text approved · waits for the hub")}</p>'
            '<p class="small dim">You said yes on 30 Dec, 22:28, and that yes lifts your pause for this one text. What holds it is the hub: it is switched off. '
            'Claude looks once at the start of each working session, never in a loop. <a href="text.html">The text</a></p></li>'
            '<li><b>The note for “A floor on one slice of clique”</b>'
            f'<p class="small" style="margin:4px 0">{waits("held by your pause")}</p>'
            '<p class="small dim">Your pause on taking part (29 Dec) holds it. It goes only when you say so.</p></li></ul>',
        )
        + card("Lately", f'<ul class="feed">{feed}</ul>'
               f'<p class="small dim" style="margin-top:8px">Written by hand for the sketch; the built page reads it from the records. '
               f'{questions} questions have been put to other models so far: <a href="lab.html">the whole list</a>.</p>')
        + "</div></div>"
        + requests_card(explain=False)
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
        '<small>No question is waiting. Every yes you gave for questions to other models is used. Helper agents are listed below.</small></div>'
        + flat("By model", "", table(("Model", "Questions", "Tokens"), by_model, frozenset({1, 2})))
        + card("Who answers what", '<ul class="list small">' + "".join(f"<li><b>{e(what)}</b> {ref}<span class=\"sub\">{e(rule)}</span></li>" for what, rule, ref in rules) + "</ul>")
        + "</div>"
        + flat("Questions, by the yes that covered them", "one row for each yes and model", asked,
               "Not answered: the question came back declined, cut off or empty. Such a question is not asked again by itself, and it is not reworded.")
        + '<div class="gap"></div>'
        + flat("Helper agents", "started only on your yes, each with its model named; not counted in the questions above", table(
            ("Finished", "What they did", "Model", "Tokens"),
            ((when(row["date"]), f'Four UI/UX critics looked at the sketches of these pages: round {row["round"]}', who("model", MODELS.get(row["model"], row["model"])), count(row["tokens"])) for row in records.loops),
            frozenset({3}),
        ))
        + '<div class="row c12 gap">'
        + card("The looks a critic can take", '<ul class="list small">' + "".join(f"<li><b>{e(name)}</b><span class=\"sub\">{e(what)}</span></li>" for name, what in LOOKS.items()) + "</ul>")
        + flat("Experiments on the critics themselves", "does a look catch a planted mistake?", experiments)
        + "</div>"
    )
