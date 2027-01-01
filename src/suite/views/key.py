"""The key: every word the pages use, each with its one meaning, and the marks that carry a rule.

The marks that are only a shape are set beside their meaning by the page itself, drawn the way every other
page draws them. The words of the mathematics of one opening are Claude's reading of that opening and come
with its other readings; they are not here.
"""

from __future__ import annotations

from dataclasses import dataclass

from suite.domain.trust import InAWord
from suite.views import marks
from suite.views.marks import Stage, Trust

# What holds a statement that carries the word.
_HOLDS = {
    InAWord.CHECKED: "a machine covers every part: a Lean file compiles, or a script’s output settles it",
    InAWord.PARTLY: "a machine covers a part; the rest is a proof by hand",
    InAWord.BY_HAND: "a proof in numbered steps; no machine",
    InAWord.CITED: "an opened source says it, and the passage is kept",
    InAWord.IDEA: "nothing holds it yet",
}

# The looks another model can take, and what each is shown.
_LOOKS = (
    ("attack", "one statement with its proof: argue against it, step by step"),
    ("scope", "a statement beside what its evidence covers: does it say more?"),
    ("reader", "the text alone: what would a reader take it to claim?"),
    ("asker", "the text beside the hub’s question, word for word: what is missing?"),
    ("blind forecast", "the question only: the model works out its own answer"),
)

WORDS: tuple[tuple[str, str], ...] = (
    ("An opening", "a question of the hub that we work on as our own"),
    ("A run", "one pass of exploration techniques over an opening, logged step by step"),
    (
        "A domain",
        "a field you lend to the search, such as aerodynamics; the domains are yours, and Claude adds none",
    ),
    (
        "An exploration technique",
        "one of the moves of your field manual that make ideas; a frame collision is the one that brings "
        "a domain in",
    ),
    (
        "A picture",
        "what a frame collision takes from a domain for one step, such as the boundary layer from "
        "aerodynamics",
    ),
    (
        "A step",
        "one move of the search: where it starts (the opening, or an idea already found), a chain of one "
        "or more exploration techniques and, with a frame collision, the domains it collides",
    ),
    (
        "A candidate",
        "one of the few ideas kept after filtering and worked on; the others are set aside, each with its "
        "reason, and can be brought back",
    ),
    (
        "A known technique",
        "a method from the literature or from our own work, filed in the library so that it can be looked up",
    ),
    (
        "An idea",
        "what a step of a run made; it has a stage, and no trust word, and it can be the start of a later "
        "step",
    ),
    (
        "A statement",
        "an idea worked out far enough to be checked: what is claimed, and its proof in numbered steps",
    ),
    (
        "A check",
        "something a machine runs: a script whose output must come out as declared, or a Lean file that "
        "must compile",
    ),
    ("Lean", "a proof checker: a proof written in it is checked by the machine, line by line"),
    ("A look", "one model shown one statement, or one text, and asked to break it"),
    (
        "A critic",
        "another model that sees only the statement or the text, never how we got there; only a critic’s "
        "looks count toward trust",
    ),
    (
        "A colleague",
        "another model that is shown the log and the ideas as well; it suggests, and its agreement never "
        "raises trust",
    ),
    ("A point", "one thing a look raised; every point is tested before anything changes"),
    (
        "An open point",
        "a point Claude has not answered yet; while one is open on a statement, no text that rests on the "
        "statement can go",
    ),
    (
        "In part",
        "a look, a check or a source that covers one part of a statement and not all of it; the "
        "statement’s own page says which part",
    ),
    (
        "An earlier wording",
        "a look belongs to the statement as it was worded when the look was taken; once the statement is "
        "worded anew the look stays on record and counts for nothing",
    ),
    (
        "Instances",
        "single cases a script worked through, such as depth 1 and depth 2; they support a statement about "
        "every depth, and do not prove it",
    ),
    *((f"The look “{name}”", shown) for name, shown in _LOOKS),
    ("A text", "what would be posted on the hub, word for word"),
    (
        "A line of a text",
        "one row of the table that sets a text out sentence by sentence, numbered in the order it is read",
    ),
    ("A trial", "a rehearsal of getting a text ready for the hub, done by hand; nothing is posted in it"),
    ("The hub", "the public site where accounts work on P against NP; ours is one of the accounts"),
    ("The lead", "the account that leads a question on the hub"),
    (
        "The lead’s measure",
        "the lead’s own way of scoring how fast a formula shrinks, on a fixed window of p; the records "
        "call it the lead’s yardstick",
    ),
    (
        "A tier",
        "the hub’s rank of an account; a question may ask for a higher one before it can be taken. We take "
        "nothing: we work on a question as our own",
    ),
    (
        "As written",
        "counting the leaves of a formula as it is written down, not of the smallest formula for the same "
        "function",
    ),
    ("A thread", "what accounts have written under one question on the hub"),
    (
        "A request",
        "something you asked for from a page: a note, a move in the ranking, a stop. It is “sent” when you "
        "have sent it with your answers, “picked up” when Claude has read it, and “answered” when Claude "
        "has done it or replied",
    ),
    (
        "Kept, and sent",
        "kept: the suite holds it on this computer, and Claude has not seen it. Sent: Claude reads it at "
        "the start of its next turn",
    ),
    (
        "In force",
        "a choice that stops something, such as a yes taken back or held, does not wait to be sent: it "
        "counts from the press. A yes to a post, to an agent or to a question to another model is the "
        "other way round: it counts only once you next write to Claude",
    ),
    ("Moved by you", "a row of the ranking whose place you set; Claude works from your order"),
)


@dataclass(frozen=True)
class Trusted:
    mark: Trust
    holds: str


@dataclass(frozen=True)
class Key:
    trust: tuple[Trusted, ...]  # the trust words, strongest first, each with what holds a statement
    reached: Stage  # a stage with some of its boxes filled
    empty: tuple[Stage, Stage]  # the two stages that fill no box
    closed: Stage  # an idea that was closed
    stages: tuple[str, ...]  # the stages that fill a box, in the order the boxes fill
    words: tuple[tuple[str, str], ...]


def key() -> Key:
    first, second, *filling = marks.STAGES
    return Key(
        trust=tuple(Trusted(marks.trust(word), _HOLDS[word]) for word in marks.TRUST_WORDS),
        reached=marks.stage("looked at"),
        empty=(marks.stage(first), marks.stage(second)),
        closed=marks.stage(marks.DEAD_END),
        stages=tuple(filling),
        words=WORDS,
    )
