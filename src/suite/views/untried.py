"""What the search on an opening has not tried, and what its log tells: the owner's domains collided from
the opening, the ideas that steps have started from, the manual's techniques by level, and each run step
by step.

None of these is a share of a whole: every idea found is a new place to start. They show where the search
has been, so that the owner can see where it has not."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from suite.domain import explorations as rules
from suite.domain.explorations import FRAME_COLLISION, OPENING, Exploration, Placed
from suite.views import search as said
from suite.views.opening import Ref, Work
from suite.views.search import Query, Tag, tag_of
from suite.views.wording import n_of

ALONE = "alone, against the start itself"
TRIED_AGAIN = "A tried collision can be tried again with another picture, or chained with another technique."
IN_HAND = "In hand: {step}. What went in and what came out are written when the step ends, not before."
NOT_TOLD = "The log tells nothing of this step."
# How many ideas that were a starting point are listed before the rest of them are folded together.
STARTS_OPEN = 12
# How many steps that tried one collision from the opening its cell names before it folds the rest.
CELL_OPEN = 4


@dataclass(frozen=True)
class Tried:
    """A step that tried a collision, with the idea it made."""

    ref: Ref | None
    words: str
    anchor: str


@dataclass(frozen=True)
class Cell:
    """One collision of the owner's domains from the opening: the steps that tried it, or the press that
    chooses it."""

    blank: bool = False  # the same pair stands in the other half of the table
    label: str = ""
    tried: tuple[Tried, ...] = ()
    more: tuple[Tried, ...] = ()  # the steps that tried it beyond the first few, folded together
    more_says: str = ""
    step: Query = ()  # the fields of the press that adds it to the steps of the owner's choice
    line: str = ""  # the step it would be, in one line
    chosen: bool = False


@dataclass(frozen=True)
class CollisionRow:
    tag: Tag
    cells: tuple[Cell, ...]


@dataclass(frozen=True)
class StartRow:
    """An idea that steps have started from, with the collisions tried from it."""

    ref: Ref
    tried: str
    open: str
    start: Query


@dataclass(frozen=True)
class TechRow:
    name: str
    steps: int
    unwritten: str  # how many of them the log does not write
    chained: str
    made: tuple[tuple[Ref, str], ...]  # the ideas made, each with how far it got


@dataclass(frozen=True)
class LevelRows:
    level: str
    rows: tuple[TechRow, ...]
    unused: tuple[str, ...]  # the techniques of the level that no step has used
    says: str = ""  # what the manual calls the level


@dataclass(frozen=True)
class LogRow:
    anchor: str
    n: int
    told: str
    made: tuple[Ref, ...]
    in_hand: bool = False


@dataclass(frozen=True)
class LogTable:
    title: str
    aside: str
    rows: tuple[LogRow, ...]


@dataclass(frozen=True)
class Untried:
    tags: tuple[Tag, ...]
    rows: tuple[CollisionRow, ...]
    collisions_aside: str
    starts: tuple[StartRow, ...]
    more_starts: tuple[StartRow, ...]  # the starting points beyond the first few, folded together
    more_starts_says: str
    never: str
    never_open: str
    levels: tuple[LevelRows, ...]
    techniques_aside: str
    logs: tuple[LogTable, ...]
    again: str = TRIED_AGAIN
    alone: str = ALONE


def _others(work: Work, one: Placed, but: str) -> list[str]:
    names = said.technique_names(work)
    return [names.get(code, code) for code in one.step.codes() if code != but]


def _tried(work: Work, one: Placed) -> Tried:
    others = _others(work, one, FRAME_COLLISION)
    words = said.label(work, one) + (f" · then {', then '.join(others)}" if others else "")
    made = one.step.made
    return Tried(ref=work.idea_ref(made[0]) if made else None, words=words, anchor=said.tree_anchor(one))


def _cell(work: Work, combo: tuple[str, ...], chosen: Sequence[str]) -> Cell:
    tried = rules.collided(work.search, OPENING, combo)
    label = ALONE if len(combo) == 1 else ""
    if tried:
        steps = tuple(_tried(work, one) for one in tried)
        more = steps[CELL_OPEN:]
        return Cell(
            label=label,
            tried=steps[:CELL_OPEN],
            more=more,
            more_says=f"+ {n_of(len(more), 'more step')} tried it" if more else "",
        )
    line = said.step_line(work, OPENING, (FRAME_COLLISION,), combo)
    fields = (("opening", work.name), ("start", OPENING), ("technique", FRAME_COLLISION))
    return Cell(
        label=label, step=(*fields, *(("domain", name) for name in combo)), line=line, chosen=line in chosen
    )


def _collisions(work: Work, chosen: Sequence[str]) -> tuple[CollisionRow, ...]:
    held = work.claim_set.ideas
    domains = held.domains if held else ()
    rows = []
    for at, domain in enumerate(domains):
        cells = [
            Cell(blank=True)
            if other < at
            else _cell(work, (domain.name,) if other == at else (domain.name, domains[other].name), chosen)
            for other in range(len(domains))
        ]
        rows.append(CollisionRow(tag=tag_of(domain), cells=tuple(cells)))
    return tuple(rows)


def _came_of(steps: Sequence[Placed]) -> str:
    """What the steps of one collision came to: the ideas they made, and for a step that made none
    whether it is still in hand or ended with nothing."""
    came: list[str] = []
    for one in steps:
        if one.step.made:
            came.extend(one.step.made)
        else:
            came.append(
                f"step {one.step.n}, in hand" if one.step.in_hand else f"step {one.step.n} made nothing"
            )
    return ", ".join(came)


def _starts(work: Work, carried: Query) -> tuple[StartRow, ...]:
    held = work.claim_set.ideas
    combos = rules.collisions([one.name for one in held.domains] if held else [])
    rows = []
    for idea_id in rules.starts(work.search):
        tried = [(combo, rules.collided(work.search, idea_id, combo)) for combo in combos]
        words = "; ".join(
            f"{said.collision_words(combo)} ({_came_of(steps)})" for combo, steps in tried if steps
        )
        open_ = sum(1 for _, steps in tried if not steps)
        rows.append(
            StartRow(
                ref=work.idea_ref(idea_id),
                tried=words or "none",
                open=f"{open_} of {len(combos)}",
                start=(*said.start_query(idea_id), *carried),
            )
        )
    return tuple(rows)


def _tech_row(work: Work, code: str, name: str, steps: Sequence[Placed]) -> TechRow:
    held = work.claim_set.ideas
    by_id = {one.id: one for one in held.ideas} if held else {}
    unwritten = sum(
        1 for one in steps for link in one.step.chain if link.technique == code and not link.written
    )
    beside = sorted({other for one in steps for other in _others(work, one, code)})
    made = tuple(
        (work.idea_ref(idea), work.stage(by_id[idea]).value if idea in by_id else "")
        for one in steps
        for idea in one.step.made
    )
    return TechRow(
        name=name,
        steps=len(steps),
        unwritten=f"{unwritten} of them not written in the log †" if unwritten else "",
        chained=", ".join(beside) or "alone",
        made=made,
    )


def _levels(work: Work) -> tuple[LevelRows, ...]:
    names = said.technique_names(work)
    found: dict[str, tuple[list[TechRow], list[str]]] = {}
    for code in sorted(names):
        rows, unused = found.setdefault(code.split("-")[1], ([], []))
        steps = rules.with_technique(work.search, code)
        if steps:
            rows.append(_tech_row(work, code, names[code], steps))
        else:
            unused.append(names[code])
    called = said.level_names(work)
    return tuple(
        LevelRows(level=level, rows=tuple(rows), unused=tuple(unused), says=called.get(level, ""))
        for level, (rows, unused) in found.items()
    )


def _log(work: Work, run: Exploration) -> LogTable:
    told = work.claim_set.told.get(run.run, {})
    rows = []
    for step in run.steps:
        one = Placed(run.run, step)
        words = said.chain_words(work, step.codes(), step.domains, step.earlier)
        rows.append(
            LogRow(
                anchor=said.log_anchor(one),
                n=step.n,
                told=IN_HAND.format(step=words) if step.in_hand else told.get(step.n, NOT_TOLD),
                made=tuple(work.idea_ref(idea) for idea in step.made),
                in_hand=step.in_hand,
            )
        )
    where = "as the opening’s log has them" if run.log else "no log is named for this run"
    return LogTable(
        title=f"Run {run.run}, step by step",
        aside=f"{n_of(len(run.steps), 'step')}, {where}",
        rows=tuple(rows),
    )


def untried(work: Work, chosen: Sequence[str] = (), carried: Query = ()) -> Untried:
    """`chosen` are the steps of the owner's choice, one line each; `carried` is what the address of the
    builder keeps of the step being built when another start is pressed."""
    held = work.claim_set.ideas
    rows = _collisions(work, chosen)
    cells = [cell for row in rows for cell in row.cells if not cell.blank]
    tried = sum(1 for cell in cells if cell.tried)
    open_ = len(cells) - tried
    starts = _starts(work, carried)
    never = (len(held.ideas) if held else 0) - len(starts)
    levels = _levels(work)
    used = sum(len(level.rows) for level in levels)
    known = used + sum(len(level.unused) for level in levels)
    return Untried(
        tags=tuple(row.tag for row in rows),
        rows=rows,
        collisions_aside=f"{tried} of {len(cells)} tried"
        + ("; press + to choose one that is not" if open_ else ""),
        starts=starts[:STARTS_OPEN],
        more_starts=starts[STARTS_OPEN:],
        more_starts_says=f"+ {n_of(len(starts) - STARTS_OPEN, 'more starting point')}, folded",
        never=n_of(never, "idea") if never else "",
        never_open=f"all {len(cells)}, from each",
        levels=levels,
        techniques_aside=f"{used} of {known} used in a chain; the rest are named under each level",
        logs=tuple(_log(work, run) for run in work.claim_set.explorations),
    )
