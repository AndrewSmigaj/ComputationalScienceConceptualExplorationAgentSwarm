"""The texts of one opening: the text that waits to be posted, and the same page as it stood before the owner's yes."""

from __future__ import annotations

from data import Records, Row, plain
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
    reading,
    same,
    table,
    waits,
    with_refs,
)

WORDS = (
    ("proved", "proved: a Lean file compiles"),
    ("computed", "computed: a script's output"),
    ("argued", "argued: a proof by hand in numbered steps, no machine"),
    ("observed", "observed: a pattern from cases"),
    ("cited", "cited: an opened source, the passage kept"),
)
THE_YES = "30 Dec, 22:28"
YES_MORE = [["D21", ""], ["D19", ""]]
NOT_PART = (
    "The numbers at the left are not part of the text; they are the numbers its sentences have in the records. "
    "Where a sentence begins is Claude's reading. A note on a sentence goes to Claude with your answers; by itself a note does not hold the post."
)


def hand_count(records: Records) -> tuple[int, int]:
    """How many sentences of the text assert something, and how many of those are argued by hand only."""
    asserting = [row for row in records.sentences if row["word"] != "none"]
    by_hand = [row for row in asserting if "argued" in row["word"] and "proved" not in row["word"] and "computed" not in row["word"]]
    return len(asserting), len(by_hand)


def by_word(records: Records) -> str:
    """Which sentences carry which of the six words, so the weight of the text can be seen before it is read."""
    lines = ""
    for word, meaning in WORDS:
        numbers = [row["n"] for row in records.sentences if word in row["word"]]
        if numbers:
            lines += f"<dt>{e(meaning)}</dt><dd>sentences {e(', '.join(numbers))}</dd>"
    silent = [row["n"] for row in records.sentences if row["word"] == "none"]
    lines += f"<dt>no claim: a definition, a pointer or a limit</dt><dd>sentences {e(', '.join(silent))}</dd>"
    asserting, by_hand = hand_count(records)
    return (
        f"<p><b>{by_hand} of the {asserting} sentences that assert something are argued by hand only.</b> "
        "Another model read each argument and its points were tested; no machine has checked them.</p>"
        f'<dl class="kv small" style="grid-template-columns:1fr 1fr;margin-top:10px">{lines}</dl>'
    )


def in_plain_words(records: Records) -> str:
    """What each part of the text says, in Claude's plain words: for reading before the text itself."""
    lines = "".join(f"<li>{e(line)}</li>" for line in records.readings["text"]["parts"])
    return f'{reading("What each part says. Written to explain; the text itself is below, word for word.")}<ul class="bul small" style="margin-top:8px">{lines}</ul>'


def known_how(row: Row, numbered: bool) -> str:
    """How one sentence is known: its word, what it rests on, and what holds it one press away."""
    word = '<span class="dim">no claim</span>' if row["word"] == "none" else f'<b>{e(row["word"])}</b>'
    rests = with_refs(row["claim"].removeprefix("none: "))
    holds = f' <details class="rest"><summary>what holds it</summary>{e(plain(row["holds"]))}</details>' if row["holds"] else ""
    lead = f'<span class="faint">{e(row["n"])}:</span> ' if numbered else ""
    return f'<div class="how">{lead}{word} <span class="small">· {rests}</span>{holds}</div>'


def sentence_rows(records: Records) -> str:
    """The text cut into its sentences: the exact words, and beside each how it is known. A note goes on the sentence itself."""
    trace = {int(row["n"]): row for row in records.sentences}
    seen: set[int] = set()
    rows = []
    for numbers, words in records.text_spans():
        label = ", ".join(str(number) for number in numbers)
        if seen.issuperset(numbers):
            how = f'<span class="small dim">sentence {label} goes on here</span>'
        else:
            how = "".join(known_how(trace[number], len(numbers) > 1) for number in numbers)
        seen.update(numbers)
        ends_part = " last" if words.endswith("\n\n") else ""
        rows.append(
            (
                f'<span class="n">{label}</span>',
                f'<div class="words{ends_part}">{e(words.strip())}</div>',
                how + note(f"The text that waits, sentence {label}", "Note on this sentence", small=True),
            )
        )
    return same(NOT_PART, "Reading this table") + table(("", "The text, word for word", "How we know it"), rows, css="sentences")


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
    return f"{right} of the {len(points)} points were right when tested; the other says “When tested” under it"


def ready(records: Records, states: list[str]) -> str:
    """The ten conditions of a text, each in Claude's plain words; the process page's own wording shows to a pointer."""
    notes = {"hold": "when the hub is back", "now": "waits for you"}
    return '<ol class="vsteps">' + "".join(
        f'<li class="{state}" title="{e("In the process page’s words: " + recorded)}"><span class="n">{"✓" if state == "done" else "…"}</span><div>{e(words)}'
        + (f"<small>{notes[state]}</small>" if state in notes else "")
        + "</div></li>"
        for state, words, recorded in zip(states, records.readings["ready"], records.ready_when, strict=True)
    ) + "</ol>"


def listing(current: str) -> str:
    return (
        f'<ul class="list"><li><b>The answer, second trial</b><span class="sub">{current}</span></li>'
        '<li class="dim"><span class="off">The answer, first trial</span><span class="sub">not posted · replaced by the second</span></li>'
        '<li class="dim"><span class="off">An earlier draft finding</span><span class="sub">never approved · on hold</span></li></ul>'
    )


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
    """The owner's yes on the text that waits. It stands until they change it, so the only choices are the two that change it."""
    return {
        "id": "text-yes",
        "topic": "This text",
        "question": "Your yes stands. Change it?",
        "rest": "your yes stands",
        "about": f"You said yes to this exact text on {THE_YES}, and the text has not changed since. It goes when the hub is back, after one fresh look at the question; "
        "if the question has changed by then, nothing is posted and Claude reports. Your pause on taking part does not hold it: the yes was for this one text. "
        "Leave this as it is and the yes stands.",
        "options": [
            {"label": "Take my yes back", "effect": "The post is not made. The text goes back to waiting for your yes, and that shows in your list. Nothing else changes."},
            {"label": "Hold it: I have a question first", "effect": "Write it in the note. Nothing is posted until Claude has answered and you have said yes again."},
        ],
        "why": "",
        "more": YES_MORE,
    }


def whole_text(records: Records, title: str) -> str:
    return flat_fold(title, f"{count(len(records.text))} of 2,000 characters, as the hub would show it", f'<div style="padding:14px 18px"><pre class="exact">{e(records.text)}</pre></div>')


def looks_found(records: Records, open_: bool = False) -> str:
    return flat_fold(
        "What the looks at this text found",
        f"{len(records.points)} points, all by Opus 5.5; {stood(records.points)}.",
        points_table(records.points),
        anchor="points",
        open_=open_,
    )


def text(records: Records) -> str:
    return (
        head("The answer to the hub's question, second trial", "The text that goes to the hub: what it says, how each sentence is known, and your word on it.")
        + '<div class="row c12"><div class="stack">'
        + card("Texts of this opening", listing(waits("text approved · waits for the hub")))
        + card("Ready when", ready(records, ["done"] * 8 + ["hold", "done"]), "9 of 10")
        + card("What it answers", hub_box(records.question))
        + "</div><div class=\"stack\">"
        + ask_card(yes_stands(), {}, folded=False, mark="yours to change, any time")
        + '<p class="small dim" style="margin:8px 0 0"><a href="text-before.html">This page as it stood when you were asked</a></p>'
        + card("What it says, in plain words", in_plain_words(records))
        + card("How we know it, in short", by_word(records))
        + "</div></div>"
        + flat("The text, sentence by sentence", f"{len(records.sentences)} sentences; a statement's number opens the statement", sentence_rows(records), anchor="sentences")
        + '<div class="gap"></div>'
        + whole_text(records, "The text in one block, exactly as it would go")
        + '<div class="gap"></div>'
        + looks_found(records)
    )


def text_before(records: Records) -> str:
    now = sorted(records.in_the_text(), key=lambda name: int(name[1:]))
    added = [name for name in now if name not in records.first_claims]
    dropped = [name for name in records.first_claims if name not in now]

    def refs(names: list[str]) -> str:
        return "".join(f"<div>{claim_ref(name)}</div>" for name in names) or "none"

    means = (
        f'<p style="margin-top:10px">{reading("The second text adds what the hub’s question asks for and the first did not have: the known values, each from an opened source, and how our numbers sit beside them.")}</p>'
        if added
        else ""
    )
    return (
        banner("Replay", "This page as it stood on 30 Dec at about 22:20, before your yes. The records are real; the question at the end is shown as you answered it.")
        + head("The answer to the hub's question, second trial", "A text is waiting for your word. Read what it says and what changed, then the text and what the looks found. The question is at the end.")
        + '<div class="row c12"><div class="stack">'
        + card("Texts of this opening", listing(waits("waits for your yes")))
        + card("Ready when", ready(records, ["done"] * 8 + ["hold", "now"]), "8 of 10")
        + card("What it answers", hub_box(records.question))
        + "</div><div class=\"stack\">"
        + card("What it says, in plain words", in_plain_words(records))
        + card("How we know it, in short", by_word(records))
        + card(
            "What changed since the text you read before",
            f'<p>You read the first trial\'s page on 30 Dec, 14:01. The second trial is written afresh: no sentence is the same, and it is {count(len(records.text))} characters where the first was {count(len(records.first_text))}.</p>'
            + means
            + f'<dl class="kv small" style="margin-top:10px"><dt>New in this text</dt><dd>{refs(added)}</dd><dt>No longer used</dt><dd>{refs(dropped)}</dd>'
            f"<dt>Kept from before</dt><dd>{refs([name for name in now if name in records.first_claims])}</dd></dl>",
        )
        + "</div></div>"
        + flat("The text, sentence by sentence", f"{len(records.sentences)} sentences; a statement's number opens the statement", sentence_rows(records), anchor="sentences")
        + '<div class="gap"></div>'
        + looks_found(records, open_=True)
        + '<div class="gap"></div>'
        + whole_text(records, "The second trial in one block, exactly as it would go")
        + '<div class="gap"></div>'
        + flat_fold("The first trial, as you read it", "not posted; replaced by the second", f'<div style="padding:14px 18px"><pre class="exact old">{e(records.first_text)}</pre></div>')
        + '<div class="gap"></div>'
        + ask_card(yes_asked(records), {}, folded=False, mark="asked on 30 Dec", given="Yes, post it", said=THE_YES)
        + '<p class="small dim" style="margin:8px 0 0">The question as you answered it; it cannot be changed here. '
        'Your yes can be changed on <a href="text.html">the page as it is now</a>.</p>'
    )
