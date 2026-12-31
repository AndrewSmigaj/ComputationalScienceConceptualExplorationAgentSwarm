"""The owner's desk: what needs their word, the decisions made, and the project's documents.

These are the pages where the owner chooses and leaves notes (D27). The questions, the choices and the one-line
descriptions come from ../data/desk.json, which is Claude's wording of the decision log and of the documents; it is
checked against both when the records are loaded.
"""

from __future__ import annotations

import re
from collections.abc import Callable

import prose
from data import ROOT, Records, Row, plain
from parts import (
    SKETCHED_DECISION,
    can,
    card,
    chip,
    count,
    decision_ref,
    done,
    e,
    first_sentence,
    flat,
    flat_fold,
    fold,
    head,
    note,
    reading,
    table,
    waits,
    when,
    who,
)

WORDS_A_MINUTE = 220
STILL_OPEN = ("waits for you", "open")


def facts(records: Records) -> dict[str, str]:
    """The numbers the questions quote, read from the records of what was asked of other models."""
    opus = [row for row in records.asked if row["model"] == "claude-opus-5-5"]
    opus_questions = sum(row["questions"] for row in opus)
    return {
        "questions": str(sum(row["questions"] for row in records.asked)),
        "yeses": str(len({row["yes"] for row in records.asked})),
        "opus_questions": str(opus_questions),
        "opus_average": count(int(round(sum(row["tokens"] for row in opus) / opus_questions, -3))),
    }


# ---------- one question, with its choices and a note ----------


def option(ask: Row, one: Row, numbers: dict[str, str]) -> str:
    picked = bool(one.get("pick"))
    pick = f'<span class="pick">{who("claude", "Claude would pick this")}</span>' if picked else ""
    why = f'<small class="why">Why: {e(ask["why"])}</small>' if picked else ""
    return (
        f'<label class="opt"><input type="radio" name="{e(ask["id"])}" value="{e(one["label"])}"{" data-pick" if picked else ""}>'
        f'<span><b>{e(one["label"])}</b>{pick}<small>{e(one["effect"].format(**numbers))}</small>{why}</span></label>'
    )


def ask_form(ask: Row, numbers: dict[str, str]) -> str:
    links = " ".join(f'<a href="{e(href)}">{e(label)}</a>' if href else decision_ref(label) for label, href in ask.get("more", []))
    return (
        f'<form data-ask="{e(ask["id"])}" data-q="{e(ask["question"])}"><p class="about">{e(ask["about"].format(**numbers))}</p>'
        f'<div class="opts">{"".join(option(ask, one, numbers) for one in ask["options"])}</div>'
        '<label class="notefield"><span>Note, if you like</span><textarea name="note" rows="1" placeholder="In your own words"></textarea></label>'
        + (f'<p class="askfoot small dim">More on this: {links}</p>' if links else "")
        + "</form>"
    )


def ask_card(ask: Row, numbers: dict[str, str], folded: bool) -> str:
    """One thing that needs the owner's word. Folded, it is one line: the question and what Claude would pick."""
    state = '<span class="askstate" data-state>not answered</span>'
    topic = f'<span class="tag">{e(ask["topic"])}</span>'
    if not folded:
        return (
            f'<section class="card ask" id="ask-{e(ask["id"])}"><div class="askhead">{topic}{chip("asked for now", "nowchip", "●")}{state}</div>'
            f'<h2>{e(ask["question"])}</h2>{ask_form(ask, numbers)}</section>'
        )
    pick = next(one["label"] for one in ask["options"] if one.get("pick"))
    return fold(
        f'<span class="askhead">{topic}{state}</span><b class="q">{e(ask["question"])}</b>'
        f'<span class="sub">{who("claude", "would pick:")} {e(pick)}</span>',
        ask_form(ask, numbers),
        anchor="ask-" + ask["id"],
        css="card ask",
    )


def rail() -> str:
    """What the owner has chosen and noted so far, and the one button that sends it. The script fills it."""
    return (
        '<section class="card yours rail" id="yours"><span class="tag">Yours to send</span><h2>Your answers and notes</h2>'
        '<p class="small dim" style="margin:-6px 0 8px">From every page, each note with where you left it. Kept as you go.</p>'
        '<p class="small dim" data-empty>Nothing chosen or noted yet.</p><ol class="mine" data-mine></ol>'
        '<div class="railacts"><button type="button" class="btn go" data-do="copy">Copy for Claude</button>'
        '<button type="button" class="btn" data-do="picks">Take Claude’s pick for the rest</button>'
        '<button type="button" class="btn quiet" data-do="clear" title="Removes every choice and every note kept in this browser">Clear all</button></div>'
        '<p class="small said" data-said hidden></p><textarea class="out" data-out readonly hidden></textarea>'
        '<p class="small dim sketchnote">In this sketch your choices and notes stay in this browser. “Copy for Claude” puts them on the clipboard as a short '
        "text: paste it into the conversation, and Claude records each one in the decision log. In the built suite they would reach Claude without the pasting.</p>"
        "</section>"
    )


def by_topic(asks: list[Row]) -> list[Row]:
    order = list(dict.fromkeys(ask["topic"] for ask in asks))
    return sorted(asks, key=lambda ask: order.index(ask["topic"]))


def for_you(records: Records) -> str:
    numbers = facts(records)
    word = records.asks("word")
    now = [ask for ask in word if ask.get("now")]
    later = by_topic([ask for ask in word if not ask.get("now")])
    decided, parked, approved = records.asks("decided"), records.asks("later"), records.asks("approved")
    decided_rows = "".join(
        f'<li><b>{e(ask["what"])}</b><span class="sub">{e(ask["why"])}</span>{note("Claude decided: " + ask["what"], "Disagree, or add a note")}</li>'
        for ask in decided
    )
    parked_rows = "".join(
        f'<li><div class="spread"><b>{e(ask["what"])}</b>{waits(ask["when"])}</div><span class="sub">{e(ask["so_far"])}</span></li>' for ask in parked
    )
    approved_rows = "".join(
        f'<li><div class="spread"><a href="{e(ask["href"])}"><b>{e(ask["what"])}</b></a>{waits("waits for the hub")}</div>'
        f'<span class="sub">{e(ask["when"])} {e(ask["held_by"])}</span></li>'
        for ask in approved
    )
    jump = (
        '<div class="tools"><span class="small dim">On this page:</span> '
        f'<a href="#now">Asked for now · {len(now)}</a> · <a href="#later">When you like · {len(later)}</a> · '
        f'<a href="#decided">Claude decided · {len(decided)}</a> · <a href="#parked">Comes up later · {len(parked)}</a> · '
        f'<a href="#approved">Approved, not yet done · {len(approved)}</a></div>'
    )
    return (
        head("For you", "Everything that needs your word, as one short question each. Choose, add a note if you like, and send them together. "
             "Open a question to see its choices; one press takes Claude’s pick for every question you have not answered.")
        + jump
        + '<div class="row c21"><div class="stack">'
        + f'<h3 class="band" id="now">Asked for now · {len(now)}</h3>'
        + "".join(ask_card(ask, numbers, folded=False) for ask in now)
        + f'<h3 class="band" id="later">When you like · {len(later)}</h3>'
        + "".join(ask_card(ask, numbers, folded=True) for ask in later)
        + card(f"Claude decided these · {len(decided)}", f'<ul class="list">{decided_rows}</ul>', "not yours to have to judge; say so if you disagree", anchor="decided")
        + card(f"Comes up later · {len(parked)}", f'<ul class="list">{parked_rows}</ul>', "nothing to do now", anchor="parked")
        + card(f"Approved, not yet done · {len(approved)}", f'<ul class="list">{approved_rows}</ul>', "you said yes; something else holds it", anchor="approved")
        + "</div>"
        + rail()
        + "</div>"
    )


def desk_card(records: Records) -> str:
    """Today's part of the desk: the question asked for now, whole, and a line for the rest."""
    numbers = facts(records)
    now, later = records.waiting_counts()
    asked = "".join(ask_card(ask, numbers, folded=False) for ask in records.asks("word") if ask.get("now"))
    return (
        f'<h3 class="band" id="waiting">For you now · {now}</h3>{asked}'
        + card(
            "",
            f'<p><a href="for-you.html#later"><b>{later} more questions, when you like</b></a> · {len(records.asks("decided"))} things Claude decided · '
            f'{len(records.asks("later"))} that come up later</p>'
            '<p class="small dim">A choice you make here is kept, and shows on <a href="for-you.html#yours">For you</a> with the rest, ready to send.</p>',
        )
    )


# ---------- the decisions made ----------


def decisions(records: Records) -> str:
    titles = {number: (title, day) for number, title, day in records.decisions}

    def group(topic: str, numbers: list[str]) -> str:
        rows = "".join(
            f'<li data-row>{decision_ref(number)}<span>{e(titles[number][0])}</span><time>{when(titles[number][1])}</time></li>'
            for number in sorted(numbers, key=lambda number: -int(number[1:]))
        )
        return card(f"{e(topic)} · {len(numbers)}", f'<ul class="dlist">{rows}</ul>')

    topics = sorted(records.desk["topics"].items(), key=lambda pair: -len(pair[1]))
    left = "".join(group(topic, numbers) for topic, numbers in topics[0::2])
    right = "".join(group(topic, numbers) for topic, numbers in topics[1::2])

    def allowed_row(row: Row) -> tuple[str, str, str, str]:
        used = not row["state"].lower().startswith("open")
        return (
            f'<span class="nw small">{e(when(row["when"]))}</span>',
            e(first_sentence(row["what"])),
            f'<span class="dim">{e(first_sentence(row["not"]))}</span>',
            (done("used") if used else waits("open")) + f'<span class="sub">{e(first_sentence(row["state"].split(": ", 1)[-1]))}</span>',
        )

    def open_item(row: Row) -> str:
        return (
            f'<li><div class="spread"><b>{e(first_sentence(row["what"]))}</b><span class="nw small dim">{e(when(row["when"]))}</span></div>'
            f'<p class="small" style="margin:6px 0 0">{waits("open")} {e(first_sentence(row["state"].split(": ", 1)[-1]))}</p>'
            + fold('<span class="small dim">What it does not cover</span>', f'<p class="small">{e(plain(row["not"]))}</p>', css="plainfold")
            + "</li>"
        )

    columns = ("When", "What you allowed, once", "What it did not cover", "Where it stands")
    still = [row for row in records.go_aheads if row["state"].lower().startswith("open")]
    used = [row for row in records.go_aheads if row not in still]
    now, later = records.waiting_counts()
    return (
        head("Decisions", "What you decided, by subject, and what you allowed once. A decision holds until you change it; a yes given once covers one thing and is then used up.")
        + '<div class="tools"><input type="search" class="field grow" data-filter placeholder="Search the decisions…">'
        f'<a class="pill you" href="for-you.html">Still needs your word: {now + later}</a></div>'
        f'<h3 class="band" id="standing">Standing decisions · {len(records.decisions)}<span>latest first in each subject; a number opens the decision</span></h3>'
        f'<div class="row c2"><div class="stack">{left}</div><div class="stack">{right}</div></div>'
        f'<h3 class="band" id="allowed">Allowed once · {len(records.go_aheads)}<span>{len(still)} still open</span></h3>'
        + card("Still open", f'<ul class="list">{"".join(open_item(row) for row in reversed(still))}</ul>', "said yes to, not yet done")
        + '<div class="gap"></div>'
        + flat_fold(f"Used up · {len(used)}", "Each was for one thing, and that thing is done. Open to see them, latest first.", table(columns, (allowed_row(row) for row in reversed(used))))
    )


def decision(records: Records) -> str:
    number = SKETCHED_DECISION
    title, day = next((title, day) for other, title, day in records.decisions if other == number)
    fields = list(records.decision_notes[number].items())
    named_by = [(other, title_) for other, title_, _ in records.decisions if other != number and number in " ".join(map(str, records.decision_notes.get(other, {}).values()))]
    allowed = [row for row in records.go_aheads if number in row["what"] + row["state"]]
    first_label, first_words = fields[0]
    rest = "".join(
        fold(f'<b>{e(label.capitalize())}</b><span class="sub">{e(first_sentence(words))}</span>', f"<p>{e(plain(words))}</p>", css="plainfold")
        for label, words in fields[1:]
    )
    links = "".join(f"<li>{decision_ref(other)} {e(text)}</li>" for other, text in named_by)
    links += "".join(f'<li><b>Allowed once, {e(when(row["when"]))}</b><span class="sub">{e(first_sentence(row["what"]))}</span></li>' for row in allowed)
    return (
        '<div class="head"><p class="back"><a href="decisions.html">Decisions</a> › one decision</p>'
        f'<h1>{e(title)}</h1><div class="meta"><span class="ref">{e(number)}</span><span class="chip">standing since {when(day)}</span>'
        f'<span class="chip">{e(records.topic_of(number))}</span></div></div>'
        '<div class="row c21"><div class="stack">'
        + card("", f"<h3>{e(first_label.capitalize())}</h3><p class=\"big\">{e(plain(first_words))}</p>{rest}")
        + "</div><div class=\"stack\">"
        + can("Change it, or ask about it", f'<p class="small dim" style="margin-bottom:10px">A decision changes only by your word. A note here goes to Claude with your answers; '
              f'the change gets an entry of its own, and this one stays in the log.</p>{note("Decision " + number, "Leave a note on this decision")}')
        + card("Named by", f'<ul class="list small">{links}</ul>' if links else '<p class="small dim">Nothing else names it.</p>', "other entries that point at it")
        + card("Where it shows on these pages", '<ul class="list small"><li><a href="lab.html">Asked of other models</a><span class="sub">who answers what</span></li>'
               '<li><a href="process.html">Process</a><span class="sub">handing in, step 5: the looks</span></li></ul>')
        + "</div></div>"
    )


# ---------- the documents ----------


def minutes(words: int) -> int:
    return max(1, round(words / WORDS_A_MINUTE))


def page_of(records: Records, doc: Row) -> str:
    """The page a document is read on: a page of its own kind, the sketched reading page, or a reading page of its own."""
    if doc.get("page"):
        return str(doc["page"])
    if doc["path"] == records.desk["sketched_document"]["path"]:
        return "document.html"
    return "doc-" + re.sub(r"[^a-z0-9]+", "-", doc["path"][len("docs/") : -len(".md")].lower()).strip("-") + ".html"


def documents(records: Records) -> str:
    def row(doc: Row) -> tuple[str, str, str, str]:
        name = f'<a href="{e(page_of(records, doc))}"><b>{e(doc["name"])}</b></a>'
        state = waits(doc["state"]) if doc["state"] in STILL_OPEN else chip(doc["state"])
        if doc.get("ask"):
            state = f'<a href="for-you.html#ask-{e(doc["ask"])}" title="the question it waits on">{state}</a>'
        return (f'{name}<span class="sub">{e(doc["line"])}</span>', state, f'<span class="nw small dim">{when(doc["changed"])}</span>', f'{minutes(doc["words"])} min')

    def place(group: str) -> str:
        return group.lower().replace(" ", "-")

    groups = "".join(
        flat(
            e(group),
            e(about),
            table(("Document", "Where it stands", "Changed", "To read"), (row(doc) for doc in records.documents if doc["group"] == group), frozenset({3}), "docs"),
            anchor=place(group),
        )
        for group, about in records.desk["groups"].items()
    )
    words = sum(doc["words"] for doc in records.documents)
    hours = words / WORDS_A_MINUTE / 60
    return (
        head("Documents", "Everything written down about how the work is done, what was planned and what came of it. One line each; a document opens folded, "
             "with a place for your note beside every section.")
        + '<div class="tools"><input type="search" class="field grow" data-filter placeholder="Search the documents…">'
        + " ".join(f'<a class="chip" href="#{e(place(group))}">{e(group)}</a>' for group in records.desk["groups"])
        + "</div>"
        f'<p class="note" style="margin-bottom:16px">{len(records.documents)} documents, about {count(int(round(words, -3)))} words: some {hours:.0f} hours of reading. '
        "Nobody should have to read them through. The one line is enough to know what a document is; open one only for the part you need.</p>"
        f'<div class="stack">{groups}</div>'
        + f'<p class="small dim gap">{reading("The one-line descriptions and the words for where a document stands are Claude’s, written for this page.")}</p>'
    )


def document(records: Records) -> str:
    """The reading page as it is sketched and pictured: one real document, with Claude's three lines of summary."""
    sketched = records.desk["sketched_document"]
    doc = next(one for one in records.documents if one["path"] == sketched["path"])
    return reading_page(doc, sketched["in_short"], sketched["open"])


def other_documents(records: Records) -> list[tuple[str, str, Callable[[Records], str]]]:
    """Every other listed document on the same reading page: its file, its name and its body. Not numbered sketches."""
    pages = []
    for doc in records.documents:
        file = page_of(records, doc)
        if not file.startswith("doc-"):
            continue
        if doc.get("copied") is False:
            pages.append((file, str(doc["name"]), lambda _records, doc=doc: file_only_page(doc)))
        else:
            pages.append((file, str(doc["name"]), lambda _records, doc=doc: reading_page(doc, [["What it is", doc["line"]]], "")))
    return pages


def document_head(doc: Row) -> str:
    state = waits(doc["state"]) if doc["state"] in STILL_OPEN else chip(doc["state"])
    return (
        f'<div class="head"><p class="back"><a href="documents.html">Documents</a> › {e(doc["group"])}</p>'
        f'<h1>{e(doc["name"])}</h1><div class="meta">{state}<span class="chip">changed {when(doc["changed"])}</span>'
        f'<span class="chip">{minutes(doc["words"])} min to read whole</span></div></div>'
    )


def file_only_page(doc: Row) -> str:
    """A document whose text the sketches do not copy: what it is, where it lies, and a place for a note on it."""
    return (
        document_head(doc)
        + '<div class="row reader"><div class="stack side-notes">'
        + can("Your notes", f'<p class="small dim" style="margin-bottom:10px">A note on this document goes to Claude with your answers.</p>'
              f'{note(doc["name"], "Note on the whole document")}')
        + '</div><div class="stack">'
        + card("In short", f'<dl class="kv"><dt>What it is</dt><dd>{e(doc["line"])}</dd><dt>Where it is</dt><dd><code>{e(doc["path"])}</code></dd></dl>'
               f'<p class="small gap">{reading("The first line is Claude’s, not part of the document.")}</p>')
        + card("Read it in its own file", '<p class="small">The sketches do not copy this document’s text: it is your own writing, and it is read where it lies. '
               'In the built suite this page shows the file itself, folded part by part like the other documents.</p>')
        + "</div></div>"
    )


def reading_page(doc: Row, in_short: list[list[str]], opened: str) -> str:
    text = prose.read((ROOT / doc["path"]).read_text(encoding="utf-8"), "How this document came about")
    sections = (*text.sections, text.lead) if text.sections else (prose.Section("The whole document", "whole", text.lead.body, text.lead.size),)
    summary = "These three lines are Claude’s summary, not part of the document." if len(in_short) > 1 else "This line is Claude’s, not part of the document."
    outline = "".join(f'<li><a href="#{e(section.place)}">{e(section.title)}</a><span class="sub">{e(section.size)}</span></li>' for section in sections)
    short = "".join(f"<dt>{e(label)}</dt><dd>{e(words)}</dd>" for label, words in in_short)
    body = "".join(
        fold(
            f'<b>{e(section.title)}</b><span class="sub">{e(section.size)}</span>',
            f'<div class="doc">{section.body}</div>{note(doc["name"] + " › " + section.title, "Note on this part")}',
            section.title == opened,
            section.place,
            "card sec",
        )
        for section in sections
    )
    return (
        document_head(doc)
        + '<div class="row reader"><div class="stack side-notes">'
        + card("In this document", f'<ul class="list small">{outline}</ul>')
        + can("Your notes", f'<p class="small dim" style="margin-bottom:10px">A note beside a part goes to Claude with your answers. '
              f'One for the whole document:</p>{note(doc["name"], "Note on the whole document")}')
        + '</div><div class="stack">'
        + card("In short", f'<dl class="kv">{short}</dl><p class="small gap">{reading(summary)}</p>')
        + body
        + "</div></div>"
    )
