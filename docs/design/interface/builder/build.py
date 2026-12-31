"""Builds the sketches of the interface into ../sketches, from the project's own records.

Run it from anywhere:  python3 docs/design/interface/builder/build.py
It reads records and writes HTML pages; it asks no model, reads no hub and runs no check.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pages_global as outer
import pages_opening as inner
from data import load
from parts import Page, frame

OUT = Path(__file__).resolve().parents[1] / "sketches"
OPENING = ("How slowly can a monotone formula shrink?", "opening.html")

PAGES = (
    Page("index.html", "Today", "today", (("Today", ""),), outer.today),
    Page("hub-board.html", "The hub's board", "hub-board", (("The hub", "hub-board.html"), ("Board", "")), outer.hub_board),
    Page("hub-map.html", "Map of directions", "hub-map", (("The hub", "hub-board.html"), ("Map of directions", "")), outer.hub_map),
    Page(
        "hub-question.html",
        "A question on the hub",
        "hub-board",
        (("The hub", "hub-board.html"), ("Board", "hub-board.html"), ("Question 002a3b14235f", "")),
        outer.hub_question,
    ),
    Page("opening.html", "Opening: summary", "opening", (OPENING, ("Summary", "")), inner.summary, "summary"),
    Page("lenses.html", "Opening: lenses", "opening", (OPENING, ("Lenses", "")), inner.lenses, "lenses"),
    Page("ideas.html", "Opening: ideas", "opening", (OPENING, ("Ideas", "")), inner.ideas, "ideas"),
    Page("idea-map.html", "Opening: map of ideas", "opening", (OPENING, ("Map", "")), inner.idea_map_page, "map"),
    Page("attempts.html", "Opening: attempts", "opening", (OPENING, ("Attempts", "")), inner.attempts, "attempts"),
    Page("attempt.html", "Opening: one attempt", "opening", (OPENING, ("Attempts", "attempts.html"), ("R-6", "")), inner.attempt, "attempts"),
    Page("statements.html", "Opening: statements", "opening", (OPENING, ("Statements", "")), inner.statements, "statements"),
    Page("statement.html", "Opening: one statement", "opening", (OPENING, ("Statements", "statements.html"), ("S1", "")), inner.statement, "statements"),
    Page("checks.html", "Opening: checks and sources", "opening", (OPENING, ("Checks and sources", "")), inner.checks, "checks"),
    Page("feedback.html", "Opening: feedback", "opening", (OPENING, ("Feedback", "")), inner.feedback, "feedback"),
    Page("text.html", "Opening: texts", "opening", (OPENING, ("Texts", "")), inner.text, "texts"),
    Page("process.html", "Process and steps", "process", (("The method", ""), ("Process and steps", "")), outer.process),
    Page("lenses-operators.html", "Lenses and operators", "lenses-operators", (("The method", ""), ("Lenses and operators", "")), outer.lenses_operators),
    Page("techniques.html", "Techniques", "techniques", (("The method", ""), ("Techniques", "")), outer.techniques),
    Page("lab.html", "Critics and questions", "lab", (("Checking", ""), ("Critics and questions", "")), outer.lab),
    Page("decisions.html", "Decisions", "decisions", (("The record", ""), ("Decisions", "")), outer.decisions),
)


def broken_links(pages: dict[str, str]) -> list[str]:
    """Links between the sketches that lead nowhere."""
    problems = []
    for name, text in pages.items():
        for target in sorted(set(re.findall(r'href="([^"#]+\.html)"', text))):
            if target not in pages:
                problems.append(f"{name} links to {target}, which is not a sketch")
    return problems


def walk(pages: dict[str, str]) -> str:
    """The pages in the order of a walk through them, and where each page's own links lead."""
    titles = {page.file: page.title for page in PAGES}
    lines = ["The sketched pages, in the order of a walk through them. Every page also has the side bar, which leads to:",
             "Today, Board, Map of directions, the opening, Process and steps, Lenses and operators, Techniques,",
             "Critics and questions, Decisions. The pages of the opening share one row of tabs.", ""]
    for number, page in enumerate(PAGES, start=1):
        body = pages[page.file].split('<main class="page">', 1)[1]
        links = []
        for target, inside in re.findall(r'<a [^>]*href="([^"#]+\.html)"[^>]*>(.*?)</a>', body, flags=re.S):
            words = " ".join(re.sub(r"<[^>]+>", " ", inside).split())
            line = f"    '{words}' leads to {target} ({titles[target]})"
            if words and line not in links:
                links.append(line)
        lines.append(f"{number}. {page.file}: {page.title}")
        lines.extend(links or ["    no links of its own"])
    return "\n".join(lines) + "\n"


def main() -> int:
    records = load()
    built = {page.file: frame(page, number, len(PAGES), records) for number, page in enumerate(PAGES, start=1)}
    problems = broken_links(built)
    if problems:
        print("\n".join(problems))
        return 1
    OUT.mkdir(parents=True, exist_ok=True)
    for name, text in built.items():
        (OUT / name).write_text(text, encoding="utf-8", newline="\n")
    (OUT / "walk.txt").write_text(walk(built), encoding="utf-8", newline="\n")
    print(f"{len(built)} sketches written to {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
