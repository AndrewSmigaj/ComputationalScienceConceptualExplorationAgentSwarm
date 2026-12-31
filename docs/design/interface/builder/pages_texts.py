"""The texts of one opening: the text that waits to be posted, and the same page as it stood before the owner's yes."""

from __future__ import annotations

from data import Records, Row
from parts import (
    LOOKS,
    ask_card,
    banner,
    brief,
    card,
    claim_ref,
    count,
    e,
    flat,
    flat_fold,
    head,
    hub_box,
    note,
    table,
    waits,
    with_claims,
)

WORDS = (
    ("proved", "proved: a Lean file compiles"),
    ("computed", "computed: a script's output"),
    ("argued", "argued: a proof by hand in numbered steps, no machine"),
    ("observed", "observed: a pattern from cases"),
    ("cited", "cited: an opened source, the passage kept"),
)


def by_word(records: Records) -> str:
    """Which sentences carry which of the six words, so the weight of the text can be seen before it is read."""
    lines = ""
    for word, meaning in WORDS:
        numbers = [row["n"] for row in records.sentences if word in row["word"]]
        if numbers:
            lines += f"<dt>{e(meaning)}</dt><dd>sentences {e(', '.join(numbers))}</dd>"
    silent = [row["n"] for row in records.sentences if row["word"] == "none"]
    lines += f"<dt>no claim: a definition, a pointer or a limit</dt><dd>sentences {e(', '.join(silent))}</dd>"
    asserting = [row for row in records.sentences if row["word"] != "none"]
    by_hand = [row for row in asserting if "argued" in row["word"] and "proved" not in row["word"] and "computed" not in row["word"]]
    return (
        f'<p><b>{len(by_hand)} of the {len(asserting)} sentences that assert something are argued by hand only.</b> '
        "Another model read each argument and its points were tested; no machine has checked them. "
        "The table below says which sentence rests on what.</p>"
        f'<dl class="kv small" style="grid-template-columns:1fr 1fr;margin-top:10px">{lines}</dl>'
    )


def sentences_table(records: Records) -> str:
    return table(
        ("#", "The sentence, in short", "Rests on", "Its word", "What holds it", "Yours"),
        (
            (
                row["n"],
                e(row["sentence"]),
                with_claims(row["claim"]),
                e(row["word"]),
                f'<span class="dim">{e(row["holds"])}</span>',
                note(f'The text that waits, sentence {row["n"]}', "Note", small=True),
            )
            for row in records.sentences
        ),
    )


def points_table(points: list[Row]) -> str:
    """What the looks at the text raised. A point that did not simply stand says so in its first cell."""

    def point(row: Row) -> str:
        verdict = "" if row["stood"] == "Stood" else f'<span class="sub"><b>When tested:</b> {e(row["stood"])}</span>'
        return brief(row["point"]) + verdict

    return table(
        ("The point a look raised", "Which look", "How it was tested", "What changed in the text"),
        ((point(row), f'<b>{e(row["look"])}</b><span class="sub">{e(LOOKS.get(row["look"], ""))}</span>', brief(row["tested"]), brief(row["changed"])) for row in points),
    )


def stood(points: list[Row]) -> str:
    right = sum(1 for row in points if row["stood"] == "Stood")
    return f"{right} of the {len(points)} points were right when tested; the other is marked"


def ready(records: Records, states: list[str]) -> str:
    notes = {"hold": "when the hub is back", "now": "waits for you"}
    return '<ol class="vsteps">' + "".join(
        f'<li class="{state}"><span class="n">{"✓" if state == "done" else "…"}</span><div>{e(condition)}'
        + (f"<small>{notes[state]}</small>" if state in notes else "")
        + "</div></li>"
        for state, condition in zip(states, records.ready_when, strict=False)
    ) + "</ol>"


def listing(current: str) -> str:
    return (
        f'<ul class="list"><li><b>The answer, second trial</b><span class="sub">{current}</span></li>'
        '<li class="dim"><span class="off">The answer, first trial</span><span class="sub">not posted · replaced by the second</span></li>'
        '<li class="dim"><span class="off">An earlier draft finding</span><span class="sub">never approved · on hold</span></li></ul>'
    )


THE_YES = "30 Dec, 22:28"
YES_MORE = [["D21", ""], ["D19", ""]]


def yes_asked(records: Records) -> Row:
    """The owner's word on a text, as it was asked: one question, three choices, a note."""
    return {
        "id": "text-yes-asked",
        "topic": "This text",
        "question": "May this exact text be posted on the hub?",
        "about": f"It answers the hub's question in {count(len(records.text))} of 2,000 characters. One yes, one text: a changed text needs a new yes.",
        "options": [
            {"label": "Yes, post it", "effect": "Claude posts this exact text when the hub is back, after one fresh look at the question."},
            {"label": "Not yet", "effect": "Say in the note what to change or what you want to know. The text comes back here when it is ready again."},
            {"label": "No, do not post", "effect": "The text is kept, marked not posted, and leaves your list. The statements it rests on stay as they are."},
        ],
        "why": "",
        "more": YES_MORE,
    }


def yes_stands() -> Row:
    """The owner's word on the text that waits, as a choice they can change where the text is."""
    return {
        "id": "text-yes",
        "topic": "This text",
        "question": "Does your yes on this text still stand?",
        "about": f"You said yes to this exact text on {THE_YES}. The text has not changed since. It goes when the hub is back, after one fresh look at the question.",
        "options": [
            {"label": "Yes, it stands", "effect": "Nothing changes. If the question has changed by the time the hub is back, nothing is posted and Claude reports.", "pick": True},
            {"label": "Take my yes back", "effect": "The post is not made. The text goes back to waiting for your yes, and that shows in your list. Nothing else changes."},
            {"label": "Hold it: I have a question first", "effect": "Write it in the note. Nothing is posted until Claude has answered and you have said yes again."},
        ],
        "why": "The text is as you read it, and the yes was for this one text.",
        "more": YES_MORE,
    }


def text(records: Records) -> str:
    return (
        head("The answer to the hub's question, second trial", "The text that goes to the hub, each sentence with how we know it, and your word on it.")
        + '<div class="row c12"><div class="stack">'
        + card("Texts of this opening", listing(waits("text approved · waits for the hub")))
        + card("Ready when", ready(records, ["done"] * 8 + ["hold", "done"]), "9 of 10")
        + card("What it answers", hub_box(records.question))
        + "</div><div class=\"stack\">"
        + f'<p class="note said"><b>You said yes to this exact text on {THE_YES}.</b> Your pause on taking part does not hold it: the yes was for this one text. '
        '<a href="text-before.html">This page as it stood when you were asked</a></p>'
        + card("What this text asserts, and how we know", by_word(records))
        + card("The text, exactly as it would go", f'<pre class="exact">{e(records.text)}</pre>', f"{count(len(records.text))} of 2,000 characters")
        + ask_card(yes_stands(), {}, folded=False, mark="yours to change, any time")
        + "</div></div>"
        + flat("Each sentence, and how we know it", f"{len(records.sentences)} sentences; a statement's name opens the statement", sentences_table(records))
        + '<div class="gap"></div>'
        + flat_fold("What the looks at this text found", f"{len(records.points)} points, all by Opus 5.5; {stood(records.points)}. Open to read each point and what became of it.", points_table(records.points), anchor="points")
        + '<p class="small dim gap">Not drawn: each row lighting up its sentence in the text above. The trace records each sentence in short, not its exact words; the built page needs the exact words.</p>'
    )


def text_before(records: Records) -> str:
    now = sorted(records.in_the_text(), key=lambda name: int(name[1:]))
    added = [name for name in now if name not in records.first_claims]
    dropped = [name for name in records.first_claims if name not in now]

    def refs(names: list[str]) -> str:
        return " ".join(claim_ref(name) for name in names) or "none"

    return (
        banner("Replay", "This page as it stood on 30 Dec at about 22:20, before your yes. The records are real; the buttons are drawn.")
        + head("The answer to the hub's question, second trial", "A text is waiting for your word. Read what it claims and what changed, then say yes, not yet, or no.")
        + '<div class="row c12"><div class="stack">'
        + card("Texts of this opening", listing(waits("waits for your yes")))
        + card("Ready when", ready(records, ["done"] * 8 + ["hold", "now"]), "8 of 10")
        + card("What it answers", hub_box(records.question))
        + "</div><div class=\"stack\">"
        + ask_card(yes_asked(records), {}, folded=False, mark="asked on 30 Dec", given="Yes, post it", said=THE_YES)
        + '<p class="small dim" style="margin:-8px 0 14px">The question as you answered it; it cannot be changed here. '
        'Your yes can be changed on <a href="text.html">the page as it is now</a>.</p>'
        + card("What this text asserts, and how we know", by_word(records))
        + card(
            "What changed since the text you read before",
            f'<p>You read the first trial\'s page on 30 Dec, 14:01. The second trial is written afresh: no sentence is the same, and it is {count(len(records.text))} characters where the first was {count(len(records.first_text))}.</p>'
            f'<dl class="kv small" style="margin-top:10px"><dt>Rested on before</dt><dd>{refs(records.first_claims)}</dd>'
            f"<dt>Rests on now</dt><dd>{refs(now)}</dd><dt>New in this text</dt><dd>{refs(added)}</dd><dt>No longer used</dt><dd>{refs(dropped)}</dd></dl>",
        )
        + "</div></div>"
        + '<div class="row c2">'
        + card("The first trial, as you read it", f'<pre class="exact old">{e(records.first_text)}</pre>', "not posted")
        + card("The second trial, exactly as it would go", f'<pre class="exact">{e(records.text)}</pre>', f"{count(len(records.text))} of 2,000 characters")
        + "</div>"
        + flat("Each sentence, and how we know it", f"{len(records.sentences)} sentences; a statement's name opens the statement", sentences_table(records))
        + f'<p class="small dim gap">The {len(records.points)} points the looks raised are on <a href="text.html#points">the text\'s own page</a>.</p>'
    )
