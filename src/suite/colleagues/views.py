"""What a colleague is shown of an opening.

A colleague works on the problem together with Claude, so it is shown what Claude worked from: the opening's
log, its ideas, and the index of the technique library. It is shown nothing else: no claim's record with its
evidence and its trust status, no review, no check's result, no answer key, no note of Claude's and nothing
of the owner's. The question is made of this view and never of a claim set, so it cannot show a colleague
more even by mistake.
"""

from __future__ import annotations

from suite.domain.ideas import STATUS_WORDS, Frame, Idea, Ideas
from suite.domain.shapes import Record

# The heading of the technique library's page under which its index stands. What comes before it tells an
# agent of ours how to use the library, which a colleague with nothing to open cannot do.
INDEX = "## Index"


class Shown(Record):
    log: str = ""  # the opening's log, as it is written; empty when it has none
    ideas: str = ""  # its ideas in words; empty when it has none
    techniques: str = ""  # the technique library's index; empty when there is none


def _stands(idea: Idea) -> str:
    stands = idea.stands
    if stands.rank is None:
        return f"{stands.where.value}: {stands.reason} ({stands.why})"
    return f"{stands.where.value}, rank {stands.rank} ({stands.why})"


def _frame(frame: Frame) -> str:
    return f"{frame.domain} ({frame.picture})" if frame.domain else frame.picture


def _idea(idea: Idea) -> str:
    lines = (
        f"{idea.id}. {idea.title}",
        f"  status: {idea.status}; {_stands(idea)}",
        f"  made by: run {idea.made_by.run}, step {idea.made_by.step}",
        f"  operators: {'; '.join(idea.operators)}",
        f"  frames: {'; '.join(_frame(frame) for frame in idea.frames)}",
        f"  statement: {idea.statement}",
        f"  result: {idea.result}",
        f"  trust: {'; '.join(idea.trust)}",
        f"  known: {idea.known}",
        f"  evidence: {', '.join(idea.evidence) or 'none'}",
        f"  next check ({idea.next_cost.value}): {idea.next_check}",
    )
    return "\n".join(lines)


def ideas_in_words(ideas: Ideas) -> str:
    """The ideas file as a colleague reads it: every idea with every field that says something about it."""
    runs = ", ".join(f"run {run.n} ({run.on.isoformat()})" for run in ideas.runs)
    head = (
        f"{len(ideas.ideas)} ideas of {runs} on: {ideas.title}",
        f"Domains the owner gave: {'; '.join(domain.given_as for domain in ideas.domains)}",
        f"Status words, typed by hand: {', '.join(STATUS_WORDS)}",
        "Ranking: rank 1 is where Claude would spend the next effort; an idea set aside has no rank",
    )
    return "\n\n".join(("\n".join(head), *(_idea(idea) for idea in ideas.ideas)))


def index_of(page: str) -> str:
    """The technique library's index: its page from the heading of the index on, without that heading.
    Empty when the page has no such heading."""
    before, heading, after = page.partition(f"{INDEX}\n")
    return after.strip() if heading and (not before or before.endswith("\n")) else ""


def shown(logs: tuple[str, ...], ideas: Ideas | None, library_page: str | None) -> Shown:
    """What a colleague is shown of an opening with these logs and ideas, the technique library's page
    being `library_page`."""
    return Shown(
        log="\n\n".join(text.strip() for text in logs),
        ideas="" if ideas is None else ideas_in_words(ideas),
        techniques="" if library_page is None else index_of(library_page),
    )
