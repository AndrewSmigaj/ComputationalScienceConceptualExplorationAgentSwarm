"""Builds the sketches of the interface into ../sketches, from the project's own records.

Run it from anywhere:  python3 docs/design/interface/builder/build.py
It reads records and writes HTML pages; it asks no model, reads no hub and runs no check.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pages_desk as desk
import pages_exploration as exploration
import pages_home as home
import pages_hub as hub
import pages_ideas as ideas
import pages_method as method
import pages_opening as opening
import pages_states as states
import pages_texts as texts
from data import Records, load
from parts import NEW_QUESTION, NEW_TITLE, SKETCHED_CLAIM, SKETCHED_DECISION, SKETCHED_IDEA, Page, frame

OUT = Path(__file__).resolve().parents[1] / "sketches"
OURS = ("How slowly can a monotone formula shrink?", "opening.html")
HUB = ("The hub", "hub-board.html")
METHOD = ("The method", "process.html")
RECORD = ("The record", "decisions.html")
LINK = re.compile(r'href="([^"#]*)(?:#([^"]*))?"')


def ours(file: str, title: str, crumb: tuple[tuple[str, str], ...], body, tab: str, state: str = "main") -> Page:  # noqa: ANN001
    """A page of our opening. Its state says which bar the page carries: as things are, or the example after posting."""
    return Page(file, "Opening: " + title, "opening", (OURS, *crumb), body, tab, state)


PAGES = (
    Page("index.html", "Today", "today", (("Today", ""),), home.today),
    Page("for-you.html", "For you", "for-you", (("For you", ""),), desk.for_you),
    Page("hub-board.html", "The hub's board", "hub-board", (HUB, ("Board", "")), hub.hub_board),
    Page("hub-map.html", "Directions on the hub", "hub-map", (HUB, ("Directions", "")), hub.hub_map),
    Page("hub-question.html", "An unheld question on the hub", "hub-board", (HUB, ("Board", "hub-board.html"), ("Question " + NEW_QUESTION, "")), hub.hub_question),
    Page("opening-new.html", "Example: an opening on its first day", "new", (("Openings", "index.html"), (NEW_TITLE, "")), states.opening_new, "summary", "new"),
    ours("opening.html", "summary", (("Summary", ""),), opening.summary, "summary"),
    ours("exploration.html", "exploration", (("Exploration", ""),), exploration.exploration, "exploration"),
    ours("exploration-many.html", "exploration at the size of hundreds (example)", (("Exploration", "exploration.html"), ("At the size of hundreds", "")), exploration.exploration_many, "exploration"),
    ours("run.html", "a run part-way (replay)", (("Exploration", "exploration.html"), ("Run 1, part-way", "")), states.run_partway, "exploration"),
    ours("ideas.html", "ideas, ranked", (("Ideas", ""),), ideas.ideas, "ideas"),
    ours("ideas-many.html", "ideas at the size of hundreds (example)", (("Ideas", "ideas.html"), ("At the size of hundreds", "")), ideas.ideas_many, "ideas"),
    ours("idea-map.html", "ideas, the map", (("Ideas", "ideas.html"), ("Map", "")), ideas.idea_descent, "ideas"),
    ours("idea-board.html", "ideas, the attempts", (("Ideas", "ideas.html"), ("Attempts", "")), ideas.idea_board, "ideas"),
    ours("idea.html", "one idea", (("Ideas", "ideas.html"), (SKETCHED_IDEA, "")), ideas.idea, "ideas"),
    ours("statements.html", "statements", (("Statements", ""),), opening.statements, "statements"),
    ours("statement.html", "one statement", (("Statements", "statements.html"), (SKETCHED_CLAIM, "")), opening.statement, "statements"),
    ours("checks.html", "evidence", (("Evidence", ""),), opening.evidence, "evidence"),
    ours("feedback.html", "feedback", (("Feedback", ""),), opening.feedback, "feedback"),
    ours("text-before.html", "a text before your yes (replay)", (("Text", "text.html"), ("Before your yes", "")), texts.text_before, "texts"),
    ours("text.html", "the text that waits", (("Text", ""),), texts.text, "texts"),
    ours("hub-reply.html", "after posting (example)", (("Text", "text.html"), ("After posting", "")), states.hub_reply, "texts", "posted"),
    Page("process.html", "Process", "process", (METHOD, ("Process", "")), method.process),
    Page("exploration-techniques.html", "Exploration techniques", "exploration-techniques", (METHOD, ("Exploration techniques", "")), method.exploration_techniques),
    Page("domains.html", "Domains", "domains", (METHOD, ("Domains", "")), method.domains),
    Page("techniques.html", "Known techniques", "techniques", (METHOD, ("Known techniques", "")), method.techniques),
    Page("technique.html", "One known technique", "techniques", (METHOD, ("Known techniques", "techniques.html"), (method.SKETCHED_TECHNIQUE, "")), method.technique),
    Page("states.html", "Marks and words", "states", (METHOD, ("Marks and words", "")), states.trouble),
    Page("decisions.html", "Decisions", "decisions", (RECORD, ("Decisions", "")), desk.decisions),
    Page("decision.html", "One decision", "decisions", (RECORD, ("Decisions", "decisions.html"), (SKETCHED_DECISION, "")), desk.decision),
    Page("documents.html", "Documents", "documents", (RECORD, ("Documents", "")), desk.documents),
    Page("document.html", "One document", "documents", (RECORD, ("Documents", "documents.html"), ("The process for handing a text in", "")), desk.document),
    Page("lab.html", "Asked of other models", "lab", (RECORD, ("Asked of other models", "")), home.lab),
)


def broken_links(pages: dict[str, str]) -> list[str]:
    """Links between the sketches that lead nowhere: a page that is not sketched, or a place on a page that is not there."""
    problems = []
    for name, text in pages.items():
        for target, place in sorted(set(LINK.findall(text))):
            if target == "app.css":
                continue
            page = target or name
            if page not in pages:
                problems.append(f"{name} links to {page}, which is not a sketch")
            elif place and f'id="{place}"' not in pages[page]:
                problems.append(f"{name} links to {page}#{place}, and that page has no such place")
    return problems


def walk(pages: dict[str, str], readers: dict[str, str]) -> str:
    """The pages in the order of a walk through them, and where each page's own links lead."""
    titles = {**{page.file: page.title for page in PAGES}, **readers}
    lines = [
        "The sketched pages, in the order of a walk through them. Every page also has the side bar, which leads to:",
        "Today, For you, the opening, the hub's board (also as 'Start one from the hub'), Directions, Process, Exploration techniques, Domains,",
        "Known techniques, Marks and words, Decisions, Documents, Asked of other models. The pages of the opening share one row of seven tabs.",
        "The bar at the top of every page has 'Key to the marks', 'Note on this page' and 'For you', which leads to for-you.html.",
        "",
    ]
    for number, page in enumerate(PAGES, start=1):
        body = pages[page.file].split('<main class="page">', 1)[1]
        links = []
        for target, inside in re.findall(r'<a [^>]*href="([^"#]+\.html)(?:#[^"]*)?"[^>]*>(.*?)</a>', body, flags=re.S):
            words = " ".join(re.sub(r"<[^>]+>", " ", inside).split())
            line = f"    '{words}' leads to {target} ({titles[target]})"
            if words and line not in links:
                links.append(line)
        lines.append(f"{number}. {page.file}: {page.title}")
        lines.extend(links or ["    no links of its own"])
    return "\n".join(lines) + "\n"


def reading_pages(records: Records) -> list[Page]:
    """Every listed document on the reading page. They are not numbered sketches and are not pictured."""
    crumb = (RECORD, ("Documents", "documents.html"))
    return [Page(file, "Document: " + name, "documents", (*crumb, (name, "")), body) for file, name, body in desk.other_documents(records)]


def main() -> int:
    records = load()
    built = {page.file: frame(page, number, len(PAGES), records) for number, page in enumerate(PAGES, start=1)}
    readers = reading_pages(records)
    built.update({page.file: frame(page, 0, len(PAGES), records) for page in readers})
    problems = broken_links(built)
    if problems:
        print("\n".join(problems))
        return 1
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.html"):
        if old.name not in built:
            old.unlink()
    for name, text in built.items():
        (OUT / name).write_text(text, encoding="utf-8", newline="\n")
    (OUT / "walk.txt").write_text(walk(built, {page.file: page.title for page in readers}), encoding="utf-8", newline="\n")
    print(f"{len(PAGES)} sketches and {len(readers)} documents written to {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
