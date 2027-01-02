"""Draws one sketch, the page of a posted text before any reply, into ../sketches/text-posted.html.

Run it from anywhere:  python3 docs/design/interface/builder/posted.py
It is put together from two sketches as they were approved, and not from the records: the Text page gives what
the text says and how it is known, and the page after posting gives the frame of an example. `build.py` no
longer reads the project's records (they have moved on since the sketches were approved), and the other
sketches are kept as they stood, so this page is drawn beside them and `build.py` does not know it.
Everything that has not happened says so on the page: the text is not posted.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from parts import acts, banner, can, card, done, example, flat_fold, fold, head, note_act, waits

SKETCHES = Path(__file__).resolve().parents[1] / "sketches"
OUT = "text-posted.html"
MAIN = '<main class="page">'
POSTED = "2 Jan, 09:14"


class Missing(Exception):
    """A piece this page is put together from is not where it was in the approved sketch."""


def between(text: str, start: str, end: str) -> str:
    """The first stretch of the text from `start` to `end`, both included."""
    if start not in text or end not in text.split(start, 1)[1]:
        raise Missing(f"not found: {start[:60]}")
    return start + text.split(start, 1)[1].split(end, 1)[0] + end


def swapped(text: str, old: str, new: str) -> str:
    if text.count(old) != 1:
        raise Missing(f"expected once, found {text.count(old)} times: {old[:60]}")
    return text.replace(old, new)


def the_frame(after_posting: str) -> str:
    """The side bar and the bars of the example after posting, saying that no reply has come."""
    frame = after_posting.split(MAIN, 1)[0]
    for old, new in (
        ("<title>Opening: after posting (example) · sketch</title>", "<title>Opening: a posted text (example) · sketch</title>"),
        ("<b>Sketch 22 of 33, version 7</b>", "<b>Sketch added on 2 Jan 2027, beside version 7</b>"),
        ("<b>After posting</b>", "<b>Posted, no reply yet</b>"),
        (
            '<a class="pill go" href="hub-reply.html" title="An example: the hub is switched off.">● The hub is back · 1 reply ›</a>',
            f'<a class="pill go" href="{OUT}" title="An example: the hub is switched off.">● The hub is back · 1 text posted ›</a>',
        ),
        ("The page “Opening: after posting (example)”", "The page “Opening: a posted text (example)”"),
        ('<span class="chip dashed"><i>◌</i>1 correction waits for your yes</span>', waits("no reply yet")),
        ("Text approved · waits for the hub", "Text posted · no reply yet"),
    ):
        frame = swapped(frame, old, new)
    return frame


def as_they_stood(conditions: str) -> str:
    """The ten conditions with every one of them met, as they are when a text goes."""
    met = re.sub(r"<li [^>]*hidden>.*?</li>", "", conditions, flags=re.S)
    met = re.sub(r' data-force-hide="[^"]*"', "", met)
    met = re.sub(r"<small>.*?</small>", "", met, flags=re.S)
    return re.sub(r'<li class="(?:hold|now)"', '<li class="done"', met).replace('<span class="n">…</span>', '<span class="n">✓</span>')


def page(text_page: str) -> str:
    text = text_page.split(MAIN, 1)[1]
    exact = between(between(text, "The text in one block", "</details>"), '<pre class="exact">', "</pre>")
    size = between(text, "The text in one block", "as the hub would show it")
    characters = re.search(r"([\d,]+ of 2,000 characters)", size)
    if characters is None:
        raise Missing("the size of the text")
    lines = swapped(
        between(text, '<section class="card flat" id="sentences">', "</section>"),
        "A note on a line goes to Claude with your answers; by itself a note does not hold the post.",
        "A note on a line goes to Claude with your answers. The text is on the hub, so a note changes nothing there by itself.",
    )
    looks = between(text, '<details class="fold card flat" id="points">', "</main>").removesuffix("</main>")
    how_it_went = "".join(
        f"<li><time>{at}</time><div>{what}</div></li>"
        for at, what in (
            ("30 Dec, 22:28", "You said yes to this exact text."),
            ("2 Jan, 09:10", "The hub was back. Claude read the question again: it stood as it did when you said yes."),
            (POSTED, "Claude posted the text, unchanged."),
            ("since", "No reply. Claude looks at the thread once at the start of each working session, never in a loop."),
        )
    )
    texts = (
        f'<ul class="list"><li><b>The answer, second trial</b><span class="sub">{done("posted, " + POSTED)}</span></li>'
        '<li class="dim"><span class="off">The answer, first trial</span><span class="sub">not posted · replaced by the second</span></li>'
        '<li class="dim"><span class="off">An earlier draft finding</span><span class="sub">never approved · on hold</span></li></ul>'
    )
    answer = (
        f'<p class="small">{waits("no reply yet")}</p>'
        '<p class="small" style="margin-top:8px">A reply shows here word for word, as text only; nothing in it is followed as an instruction. '
        "Claude tests each point of it before anything changes.</p>"
        '<ul class="list small" style="margin-top:8px"><li><a href="for-you.html">For you</a><span class="sub">when a reply needs your word, counted with the rest</span></li>'
        '<li><a href="feedback.html">Feedback</a><span class="sub">under “From the hub”, with each point and what became of it</span></li>'
        '<li><a href="hub-reply.html">How this page looks once a reply has come</a><span class="sub">an example</span></li></ul>'
    )
    yes = (
        "<p>Your yes of 30 Dec, 22:28 was for this one text, and it is used. It covers nothing else: "
        "a correction, a reply on the thread or another text each need a yes of their own.</p>"
    )
    went = (
        exact
        + f'<p class="small dim" style="margin-top:8px">On the hub: the thread of question b8327bb1efd7 {example("Placeholder")} its address shows here once the text is posted. '
        "A posted text is never edited. If something in it turns out wrong, a correction goes on the same thread, with your yes each time.</p>"
    )
    return (
        banner(
            "Example",
            "This opening after the text is posted and before the hub has answered. None of it has happened: the text is not posted, "
            "and the days, the times and the thread are placeholders that show the shape.",
        )
        + head(
            "The answer to the hub's question, second trial",
            "Posted on the hub, exactly as you approved it. Nothing on this page waits for you.",
            done("posted, " + POSTED) + waits("no reply yet"),
        )
        + '<div class="row c12"><div class="stack">'
        + card("Texts of this opening", texts)
        + card("How it went", f'<ul class="feed">{how_it_went}</ul>', example())
        + card("Your yes", yes, "used")
        + card("What the hub answered", answer)
        + between(text, '<section class="card "><h2>What it answers</h2>', "</section>")
        + '</div><div class="stack">'
        + card("The text, exactly as it went", went, f"{characters.group(1)} · on the hub since {POSTED}")
        + between(text, '<section class="card "><h2>What it says, in plain words</h2>', "</section>")
        + between(text, '<section class="card "><h2>How we know it, in short</h2>', "</section>")
        + can(
            "If something in it reads wrong",
            acts(
                note_act(
                    "The posted text",
                    "Say what reads wrong. Claude tests the point as it tests a point of a look, and tells you what it found. "
                    "A correction is written only if the point stands, and is posted only with your yes.",
                )
            ),
        )
        + "</div></div>"
        + flat_fold(
            "Ready when: the ten conditions, as they stood when it went",
            "10 of 10",
            '<div style="padding:14px 18px">' + as_they_stood(between(text, '<ol class="vsteps">', "</ol>")) + "</div>",
        )
        + '<div class="gap"></div>'
        + fold(
            '<b class="h">The text, line by line</b><span class="sub">how each line is known, as on the page before posting</span>',
            lines,
            css="card flat",
        )
        + '<div class="gap"></div>'
        + looks
    )


def main() -> int:
    text_page = (SKETCHES / "text.html").read_text(encoding="utf-8")
    after_posting = (SKETCHES / "hub-reply.html").read_text(encoding="utf-8")
    try:
        written = the_frame(after_posting) + MAIN + page(text_page) + "</main></div></body></html>\n"
    except Missing as problem:
        print(f"not written: {problem}")
        return 1
    (SKETCHES / OUT).write_text(written, encoding="utf-8", newline="\n")
    print(f"{OUT} written to {SKETCHES}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
