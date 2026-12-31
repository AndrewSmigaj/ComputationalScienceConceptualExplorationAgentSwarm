"""States the first version did not draw: an opening's first day, a run part-way, a text after posting, and trouble."""

from __future__ import annotations

from itertools import combinations

from data import DOMAINS, NAMES, SOURCES, Records, domain_keys, operator_names, plain, source
from pages_home import MODELS, YES_WORDS
from pages_hub import can_take, question_of
from parts import (
    ASKS_WHY,
    AT_ONCE,
    NEW_QUESTION,
    ON_SEND,
    OPENING_STAGES,
    act,
    acts,
    ask_card,
    banner,
    can,
    card,
    check_name,
    chip,
    claim_ref,
    count,
    domain,
    domains_of,
    done,
    e,
    example,
    flat,
    head,
    hub_box,
    idea_ref,
    in_hand,
    marks_key,
    note_act,
    reading,
    requests_card,
    stage,
    stepper,
    table,
    trust,
    untried,
    waits,
    when,
    who,
    with_refs,
)

REPLAY_UPTO = 6


def bad(label: str) -> str:
    """A mark for something that is wrong. The only place red is used."""
    return f'<span class="chip bad">{e(label)}</span>'


def nothing_yet(title: str, text: str) -> str:
    return card(title, f'<p class="small dim">{text}</p>')


# ---------- the first day of an opening ----------

# What happens inside the first stages, in plain words: its state, the stage it belongs to, what is done, a note, and whose it is.
FIRST_DAY = (
    ("done mine", "Chosen", "You picked the question and named your domains", "done when you handed it over", "you"),
    ("now", "Read", "The question itself is read", "in hand; from the board saved on 28 Dec", "claude"),
    ("hold", "Read", "Its thread: what others wrote under it, and which answers the account that leads it has already turned down", "waits: the hub is switched off", "hub"),
    ("", "Read", "One line for what is open, and what is proved next to it", "next; from the question alone", "claude"),
    ("", "Explored", "Exploration techniques with your domains, reframes and frame collisions first", "then; every step is written into the log", "claude"),
)
WHOSE = {"you": who("you", "you"), "claude": who("claude", "Claude"), "hub": waits("the hub")}


def opening_new(records: Records) -> str:
    row = question_of(records, NEW_QUESTION)
    states = ("done", "now") + ("",) * (len(OPENING_STAGES) - 2)
    notes = ("handed over by you", "the question is read; its thread needs the hub") + ("",) * (len(OPENING_STAGES) - 2)
    steps = "".join(
        f'<li class="{state}"><span class="n">{"✓" if state.startswith("done") else "…" if state else ""}</span>'
        f'<div><span class="faint small">{e(stage_name)}</span> {e(what)}<small>{e(more)}</small></div><span>{WHOSE[whose]}</span></li>'
        for state, stage_name, what, more, whose in FIRST_DAY
    )
    touching = "".join(
        f'<li>{idea_ref(name)} {stage(records.stage_of(records.idea(name)))}<span class="sub">{reading(why, "")}</span></li>' for name, why in records.readings["touches"].items()
    )
    chosen = (
        '<dl class="kv small" style="grid-template-columns:110px 1fr">'
        "<dt>How</dt><dd>as our own question; nothing is taken or posted on the hub</dd>"
        f'<dt>Domains</dt><dd>{" ".join(domain(key) for key in DOMAINS)}</dd>'
        "<dt>Exploration techniques</dt><dd>Claude chooses, reframes and frame collisions first</dd>"
        "<dt>Other models</dt><dd>none in the first run</dd></dl>"
    )
    return (
        banner("Example", "An opening on its first day, a few minutes after “Hand this to Claude”. None of this has happened. "
               "The question, the ideas and the techniques named are real; the opening's title is a working title by Claude.")
        + head("Where this opening stands")
        + card("Eight stages, from picking the question to the hub", stepper(tuple(zip(states, OPENING_STAGES, notes, strict=True))),
               '<a href="process.html#stages">the steps behind each stage</a>')
        + '<div class="row c21 gap"><div class="stack">'
        + card(
            "What Claude is doing now",
            "<p><b>Stage 2 of 8: Read.</b> The question itself is read, from the board saved on 28 Dec. "
            "Its thread cannot be read: the hub is switched off. The thread is what others wrote under the question, and it would say "
            "which answers the account that leads the question has already turned down.</p>"
            "<p>Claude does not wait for the hub. It goes on with what needs none of it: one line for what is open, then the exploration techniques "
            f'with your domains. Every idea and statement made before the thread is read carries the mark {waits("thread not read")}. '
            "When the hub is back Claude reads the thread, goes through each marked thing once, and takes the mark off or says what the thread changes.</p>"
            f'<h3>Inside the first three stages</h3><ol class="vsteps">{steps}</ol>',
        )
        + card(
            "The question, as the hub put it",
            f'<p style="margin-bottom:8px">{reading(records.readings["hub"][NEW_QUESTION])}</p>'
            + hub_box(row["ask"])
            + f'<p class="small dim" style="margin-top:8px">On the hub: {e(can_take(row))} · no account has taken it · {row["dead_ends"]} dead ends recorded under it</p>'
            '<p class="small dim">A tier is the hub\'s rank of an account. It matters only for taking a question on the hub, and we take none: we work on it as our own.</p>',
        )
        + "</div><div class=\"stack\">"
        + requests_card((("picked up", "Start an opening on this question", "31 Dec, 10:12", "Claude began reading. The opening is in the side bar and on Today."),), "Your requests on this opening", explain=False)
        + card("What you chose when you handed it over", chosen)
        + can(
            "Change your mind",
            acts(
                act(
                    "Change the domains",
                    "Before the stage “Explored” starts, the run uses the new set. After that it is a steer: it changes the steps still to come.",
                    then="After the press: your library of domains opens with the three ticked; tick or untick, then “Use these”. " + ON_SEND,
                ),
                act(
                    "Stop this opening",
                    "It is closed with your reason and kept. Nothing was taken or posted, so nothing has to be undone on the hub.",
                    then=ASKS_WHY + " " + AT_ONCE,
                ),
            ),
        )
        + card("What we already hold that touches it", f'<ul class="list small">{touching}</ul>', "from the monotone-formula opening; why each touches it is Claude’s reading")
        + "</div></div>"
        '<div class="row c5 stretch">'
        + nothing_yet("Ideas · 0", 'None yet. An idea appears here as the run makes it, with the step that made it. <a href="run.html">A run part-way</a>')
        + nothing_yet("Statements · 0", "None yet. A statement is written when an idea is worked out far enough to be checked.")
        + nothing_yet("Evidence · 0", "No checks and no sources yet. The first small exact cases come in the stage “Checked”.")
        + nothing_yet("Feedback · 0", "Nothing yet. No other model is asked in the first run.")
        + nothing_yet("Text · 0", "None yet. A text is written once statements are checked and looked at, and it goes only with your yes.")
        + "</div>"
    )


# ---------- a run, part-way ----------


def run_partway(records: Records) -> str:
    steps = [step for step in records.run_steps if step["n"] <= REPLAY_UPTO]
    made = [records.idea(name) for step in steps for name in step["ideas"]]
    current = next(step for step in records.run_steps if step["n"] == REPLAY_UPTO + 1)
    trying = plain(current["text"]).split(" In:")[0].rstrip(".")
    log = table(
        ("Step", "Technique and domain, what went in, what came out", "Made"),
        [(str(step["n"]), with_refs(plain(step["text"])), "".join(f"<div>{idea_ref(name)}</div>" for name in step["ideas"])) for step in steps]
        + [
            (
                str(current["n"]),
                f'<b>In hand: {e(trying)}.</b> <span class="dim">What went in and what came out are written when the step ends, not before.</span>',
                in_hand(),
            )
        ],
        css="runlog",
    )
    pairs = table(
        ("Two domains", "Met so far?"),
        (
            (
                f"{domain(left)} × {domain(right)}",
                "".join(f"<div>{idea_ref(idea['id'])}</div>" for idea in made if {left, right} <= set(domain_keys(idea))) or untried("not yet"),
            )
            for left, right in combinations(DOMAINS, 2)
        ),
    )
    so_far = "".join(
        f'<li>{idea_ref(idea["id"])}<span class="sub">{domains_of(idea, names=True)} · by {e(operator_names(idea))}</span></li>' for idea in made
    )
    by_domain = " · ".join(f"{source(key).name}: {sum(1 for idea in made if key in domain_keys(idea))}" for key in SOURCES if any(key in domain_keys(idea) for idea in made))
    twice = [idea for idea in made if len(set(domain_keys(idea))) > 1]
    counted_twice = (
        "Counted under both of its places: " + ", ".join(idea_ref(idea["id"]) for idea in twice) + "." if twice else "No idea so far borrowed from two places."
    )
    return (
        banner("Replay", f"Run 1 as it stood after step {REPLAY_UPTO}, on 29 Dec. The steps and the ideas are real, read from the log; the controls are drawn. "
               "How far each idea had got at that moment is not recorded, so no stage is drawn.")
        + head("Run 1, going", "Each step is written into the log when it ends; the ideas appear as they are made. A run has no list of steps to come: it goes on while the techniques give something new.")
        + '<div class="tools"><span class="field sel" style="min-width:210px">Run 1 · going</span>'
        f'<span class="dim small">{len(steps)} steps written · {len(made)} ideas so far</span><span class="grow"></span>'
        f'<a class="small" href="exploration.html">The run as it ended: {len(records.run_steps)} steps, {len(records.ideas)} ideas</a></div>'
        '<div class="row c21"><div class="stack">'
        + flat("The log so far", "from the opening's log", log)
        + "</div><div class=\"stack\">"
        + can(
            "While a run is going",
            acts(
                note_act("Run 1 of the opening, part-way", "Read before the next step starts. A steer changes the steps still to come, never one that is written."),
                act("Pause after this step", "The run stops when the step in hand ends, and waits for you. Nothing is lost.", then="In force from the press, and “Go on” undoes it."),
                act("Stop the run", "The log is closed at the step in hand. The ideas made so far are kept and ranked.", then=ASKS_WHY + " " + AT_ONCE),
            )
            + '<p class="small dim" style="margin-top:10px">A run asks no other model and posts nothing. A run has no fixed length: it ends when the exploration techniques stop giving anything new, or when you stop it.</p>',
        )
        + flat("Where two of your domains met", "so far", pairs)
        + card(
            f"Ideas so far · {len(made)}",
            f'<p class="small dim" style="margin-bottom:8px">Where the pictures came from: {e(by_domain)}. {counted_twice}</p>'
            f'<ul class="list small">{so_far}</ul>',
        )
        + "</div></div>"
    )


# ---------- after posting ----------

# The owner's word on a correction, drawn as an example: it can be pressed and keeps nothing.
CORRECTION = {
    "id": "example-correction",
    "topic": "This text",
    "question": "May this correction be posted on the hub?",
    "about": "One sentence of the posted text says more than its statement covers. The correction says so in the open, on the same thread: "
    "a posted text is never edited silently. One yes, one correction.",
    "options": [
        {"label": "Yes, post the correction", "effect": "Claude posts it on the same thread, saying what was wrong."},
        {"label": "Not yet", "effect": "Say in the note what to change. The correction comes back here when it is ready again."},
        {"label": "No, leave it", "effect": "Nothing is posted. The slip stays recorded here, with your reason."},
    ],
    "why": "",
    "more": [["D21", ""]],
}


def hub_reply(records: Records) -> str:
    notes = ("",) * (len(OPENING_STAGES) - 2) + ("your yes, 30 Dec", "posted; 1 reply")
    stages = tuple(("done", name, words) for name, words in zip(OPENING_STAGES, notes, strict=True))
    reply = "(A reply from another account shows here, word for word, as text only. Nothing in it is followed as an instruction.)"
    thread = (
        ("2 Jan, 09:14", "Claude posted the text, unchanged, after one fresh look at the question."),
        ("2 Jan, 16:40", "Another account replied on the thread."),
        ("2 Jan, 17:05", "Claude tested the reply's point by a script. It stands: one sentence says more than its statement covers."),
        ("2 Jan, 17:20", "A correction is written and waits for your yes."),
    )
    feed = "".join(f"<li><time>{at}</time><div>{what}</div></li>" for at, what in thread)
    tested = table(
        ("The reply's point, as Claude reads it", "How it was tested", "Did it stand?", "What follows"),
        (
            (
                "One line, in plain words, of what the reply says is wrong or missing.",
                "By a check or a worked argument, as with any point a look raises. A reply is never taken on its word.",
                "<b>It stood.</b>",
                "The sentence is narrowed. A correction waits for your yes.",
            ),
            (
                "A second point from the same reply.",
                "The same way.",
                "It did not stand.",
                "Nothing changes. Claude's answer is kept here; whether to say so on the hub is yours.",
            ),
        ),
    )
    return (
        banner("Example", "This opening after the text is posted and the hub has answered. None of it has happened: the text is not posted, "
               "and the reply, the times and the correction are placeholders that show the shape.")
        + head("The answer to the hub's question, second trial", "Posted. The hub has answered, and one thing waits for you.",
               done("posted, 2 Jan") + chip("1 reply") + waits("1 correction waits for your yes"))
        + card("Eight stages, from picking the question to the hub", stepper(stages))
        + '<div class="row c21 gap"><div class="stack">'
        + card("What the hub answered", hub_box(reply, "From the hub: another account's reply, shown as text only") + f'<p class="small dim" style="margin-top:8px">{example("Placeholder")} No reply exists.</p>')
        + flat("Each point of the reply, tested", "the same rule as for a look: every point is tested before anything changes", tested)
        + card(
            "The correction, beside what was posted",
            '<div class="row c2" style="margin:0">'
            '<div><h3>The sentence as posted</h3><pre class="exact old">(the posted sentence, word for word)</pre></div>'
            '<div><h3>The correction, exactly as it would go</h3><pre class="exact">(the corrected sentence, with what was wrong said plainly)</pre></div></div>',
            example("Placeholder"),
        )
        + ask_card(CORRECTION, {}, folded=False, drawn=True)
        + "</div><div class=\"stack\">"
        + card("The thread, in order", f'<ul class="feed">{feed}</ul>', example())
        + card(
            "The hub's verdict",
            '<p class="small">Whether the hub accepted the answer, and any change to our tier or to our score on the hub, shows here when the hub says it.</p>'
            f'<p class="small dim" style="margin-top:6px">{waits("no verdict yet")}</p>',
        )
        + can(
            "Round two",
            acts(
                act("Start run 2 on this opening", "A new run with its own log, starting from what the reply opened. Your domains come ticked.", then="After the press: the choices of a new run open, as on the hub’s board. " + ON_SEND),
                act("Answer on the thread…", "Claude drafts a reply; it goes through the same path as any text and waits for your yes.", then="After the press: a box asks what the reply should say. " + ON_SEND),
                act("Close the opening", "It is kept as it stands, with the thread. It leaves the side bar's list of open work.", then=ASKS_WHY + " " + AT_ONCE),
            ),
        )
        + card("Where the reply also shows", '<ul class="list small"><li><a href="feedback.html">Feedback</a><span class="sub">under “From the hub”, with each point and what became of it</span></li>'
               '<li><a href="index.html">Today</a><span class="sub">in “For you now”, counted with the rest</span></li>'
               '<li><a href="statements.html">Statements</a><span class="sub">a statement the reply touched is marked until the point is settled</span></li></ul>')
        + "</div></div>"
    )


# ---------- trouble ----------


def trouble(records: Records) -> str:
    claim = next(one for one in records.claims if one["id"] == "S3")
    check = next(one for one in records.checks if not one["kind"].startswith("lean"))
    failed = [row for row in records.asked if row["failed"]]
    not_answered = table(
        ("First asked", "What your yes allowed", "Model", "Questions", "Not answered"),
        (
            (when(row["first"]), e(YES_WORDS.get(row["yes"], row["yes"])), who("model", MODELS.get(row["model"], row["model"])), str(row["questions"]), bad(str(row["failed"])))
            for row in failed
        ),
        frozenset({3}),
    )
    objection = table(
        ("", "Statement, and what holds it", "How far trusted", "Looked at?"),
        (
            (
                claim_ref(claim["id"], True, bare=True),
                f'{e(NAMES[claim["id"]])}<span class="sub">{bad("1 point open")} A look says step 4 does not follow. Claude has not answered it yet.</span>',
                trust(records.trust_of(claim["id"])),
                '<span class="small">looked at; <b>1 point open</b></span>',
            ),
        ),
    )
    stale = table(
        ("Check", "What it settles", "Result", "Last run"),
        ((check_name(check["id"]), e(check["what"]), waits("out of date") + '<span class="sub">a file it read changed after it ran</span>', '<span class="small nw">before the change</span>'),),
    )
    failing = table(
        ("Check", "What it settles", "Result", "Last run"),
        ((check_name(check["id"]), e(check["what"]), bad("fail") + '<span class="sub">the value it must produce did not come out</span>', '<span class="small nw">just now</span>'),),
    )
    attention = (
        '<ul class="list"><li><b>A point is open on a statement the text uses</b>'
        f'<p class="small" style="margin:4px 0">{bad("the text cannot go")}</p>'
        '<p class="small dim">Claude tests the point next. If it stands, the sentence is narrowed and the text comes back to you.</p></li>'
        '<li><b>A check fails</b>'
        f'<p class="small" style="margin:4px 0">{bad("2 statements lose their support")}</p>'
        '<p class="small dim">They fall back to “by hand” until the check passes again.</p></li></ul>'
    )
    return (
        head("Marks and words", "What every mark, number and word on these pages means, and how trouble looks and where it shows.")
        + marks_key()
        + '<div class="head" id="wrong" style="margin-top:28px"><h1 style="font-size:22px">When something is wrong</h1>'
        '<p class="lead">Three cases are drawn as examples on real rows; the last two are real.</p></div>'
        + '<p class="note" style="margin-bottom:16px"><b>The rule.</b> Red is used only where something is wrong. Trouble shows in three places at once: on the row itself, '
        "on the opening's summary, and at the top of Today, above everything else. Waiting is not trouble: something that waits is dashed, never red.</p>"
        '<div class="row c2">'
        + card("On Today, above everything else", attention, example(), css="wrong")
        + card(
            "What Claude does by itself, and what waits for you",
            '<ul class="list small"><li><b>Tests an open point</b><span class="sub">by a check or a worked argument; no other model is asked without your yes</span></li>'
            "<li><b>Runs a check again</b><span class=\"sub\">when it is out of date; a failing check is looked into and reported</span></li>"
            "<li><b>Holds every text that rests on the trouble</b><span class=\"sub\">nothing goes while a statement it uses is in question</span></li>"
            "<li><b>Never</b><span class=\"sub\">asks a failed question again by itself, rewords one to get past a refusal, or waits in a loop</span></li></ul>",
        )
        + "</div>"
        + flat("1 · A statement with an open point", example(f"Example: {claim['id']} has no open point"), objection,
               "On the opening's summary the count “points still open” turns red, and “Ready when” fails at “every point is tested”.")
        + '<div class="gap"></div><div class="row c2">'
        + flat("2 · A check that is out of date", example(), stale,
               "Not red: nothing is known to be wrong. Every statement the check holds up shows “checks out of date” until it is run again.")
        + flat("3 · A check that fails", example(), failing, "The statements it held up lose that support at once, wherever they are shown.")
        + "</div>"
        + flat("4 · A question another model did not answer", "real: read from the records of questions", not_answered,
               "The answer came back declined, cut off or empty. The step stopped and was reported; you then chose which models answer.")
        + '<div class="gap"></div>'
        + card(
            "5 · The work stopped at the subscription's usage limit",
            '<p class="note wrong" style="margin:0"><b>Stopped: the usage limit of the subscription was met.</b> 30 Dec, about 15:30. '
            "Nothing was retried and nothing waited in a loop. The work went on when you said so.</p>"
            '<p class="small dim" style="margin-top:10px">This is how the stop would have shown on Today and in the bar at the top. '
            f'The second hand-in trial had ended a few minutes before: 10 questions to Opus 5.5, {count(127215)} tokens.</p>',
            "real, 30 Dec",
        )
    )
