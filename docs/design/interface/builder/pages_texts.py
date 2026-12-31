"""The texts of one opening: the text that waits to be posted, and the same page as it stood before the owner's yes."""

from __future__ import annotations

from data import Records, Row
from parts import (
    LOOKS,
    act,
    acts,
    banner,
    brief,
    can,
    card,
    claim_ref,
    count,
    done,
    e,
    flat,
    flat_fold,
    head,
    hub_box,
    note_act,
    table,
    waits,
    with_claims,
    yours,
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
        ("#", "The sentence, in short", "Rests on", "Its word", "What holds it"),
        (
            (row["n"], e(row["sentence"]), with_claims(row["claim"]), e(row["word"]), f'<span class="dim">{e(row["holds"])}</span>')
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


def text(records: Records) -> str:
    return (
        head("The answer to the hub's question, second trial", "The text that goes to the hub, each sentence with how we know it, and your word on it.")
        + '<div class="row c12"><div class="stack">'
        + card("Texts of this opening", listing(waits("text approved · waits for the hub")))
        + card("Ready when", ready(records, ["done"] * 8 + ["hold", "done"]), "9 of 10")
        + card("What it answers", hub_box(records.question))
        + "</div><div class=\"stack\">"
        + '<p class="note said"><b>You said yes to this exact text on 30 Dec, 22:28.</b> It has not changed since. It goes when the hub is back, after one fresh look at the question. '
        "If the question has changed by then, nothing is posted and Claude reports. Your pause on taking part does not hold it: the yes was for this one text. "
        '<a href="text-before.html">This page as it stood before your yes</a></p>'
        + card("What this text asserts, and how we know", by_word(records))
        + card("The text, exactly as it would go", f'<pre class="exact">{e(records.text)}</pre>', f"{count(len(records.text))} of 2,000 characters")
        + can(
            "Your word on this text",
            acts(
                act("Take my yes back", "The post is not made. The text goes back to waiting for your yes, and that shows in your list. Nothing else changes."),
                note_act("The text that waits for the hub", "A question about the text. It goes to Claude with your answers; the text does not change without a new yes."),
            )
            + f'<p class="small dim" style="margin-top:10px">{done("Yes, post it: given 30 Dec, 22:28")}</p>',
        )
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
        + yours(
            "For you now",
            "Your word on this exact text",
            acts(
                act("Yes, post it", "Claude posts this exact text when the hub is back, after one fresh look at the question. One yes, one text: a changed text needs a new yes.", "go"),
                act("Not yet", "Opens a note to Claude: say what to change or what you want to know. The text comes back here when it is ready again."),
                act("No, do not post", "The text is kept, marked not posted, and leaves your list. The statements it rests on stay as they are."),
            ),
        )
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
        + flat_fold("Each sentence, and how we know it", f"{len(records.sentences)} sentences, each with its word and its statement. Open to read them.", sentences_table(records))
        + f'<p class="small dim gap">The {len(records.points)} points the looks raised are on <a href="text.html#points">the text\'s own page</a>.</p>'
    )
