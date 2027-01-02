"""The Exploration of an opening: how its search has gone, what is untried, and what is tried next.

The search is a tree: a step starts from the opening or from an idea already found, chains one or more of
the manual's techniques and, with a frame collision, collides the owner's domains. The page reads the
records of the runs and the record of ideas, and writes neither. What the owner chooses here is their
answer to one question, kept on their desk: a step they build is one line of that answer, and a pause or
a stop of a run that is going is a stop, in force from the press."""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass, replace

from suite.domain import desk, waiting
from suite.domain import explorations as rules
from suite.domain.desk import Kind, Named, Shown
from suite.domain.explorations import FRAME_COLLISION, OPENING, Exploration, Placed
from suite.domain.ideas import Where
from suite.domain.waiting import Ask
from suite.views import for_you, marks, notes, site, untried
from suite.views import ideas as ideas_view
from suite.views import search as said
from suite.views.evidence import Tile
from suite.views.ideas import Box
from suite.views.opening import Ref, Work
from suite.views.search import Came, Chain, Query, Tag, tag_of
from suite.views.statements import Option
from suite.views.untried import Untried
from suite.views.wording import day, n_of, when

LEAD = (
    "How the search on this opening has gone: where each step started, the techniques it chained, the "
    "domains it collided, and what is untried."
)
NOTHING_RUNS = "Nobody is asking now, and nothing runs until you choose."
A_RUN_GOES = "A run is going: you can pause it or stop it below."
NOT_A_SHARE = (
    "None of these is a share of the whole search. Every idea found is a new place to start, so the "
    "search grows with each step."
)
READING_A_LINE = (
    "the step, its techniques in order, the idea it made and how far that idea got. A domain stands "
    "inside the frame collision that brought it in: one domain is set against the starting point itself, "
    "two against each other."
)
NO_MANUAL = (
    "Your manual of exploration techniques could not be read, so only the techniques already used are listed."
)
NEEDS_COLLISION = "A domain comes in with {name}: choose it under 2 and your domains appear here."
NOTHING_BUILT = "Nothing chosen yet. A step needs at least one technique."
TWO_AT_MOST = "A frame collision collides one domain or two. Take one out to choose another."
TRIED_AGAIN = "A step can be tried again: another picture from the same domain is a new step."
NO_STEP_CHOSEN = (
    "No step chosen. Build one below, press “Start a step here” in the tree, or press + on a collision "
    "not tried."
)
DROPS = "Taking another choice above drops these steps."
# What the choices of the question are called on the desk.
UNTRIED, MY_STEPS, DEEPER, NEW_DOMAIN, NOTHING = "untried", "my-steps", "deeper", "new-domain", "nothing"
BUILD_FIRST = "Build a step below, or press + on a collision not tried: it becomes your answer."
# The two ways to hold a run that is going.
PAUSE, STOP = "pause", "stop"
HOLDS = {PAUSE: "Pause after this step", STOP: "Stop the run"}
RUN_RULES = (
    "A run asks no other model and posts nothing. A run has no fixed length: it ends when the exploration "
    "techniques stop giving anything new, or when you stop it."
)
ON_THIS_RUN = "✎ Note on this"
# A search of more steps than this is drawn folded: a start shows its first branches, and the rest of
# them, with everything more than two steps deep, opens at a press.
FOLD_FROM = 40
# How many ideas of the furthest line the figure names before it says how many follow.
LINE_NAMED = 3
OPEN_BRANCHES = 6
OPEN_DEEP = 2
FOLDED = "folded: a branch says how many ideas lie under it, and how many of them are candidates"
START_NEXT = (
    "A recursive search goes on from what it found. Claude ranks the places to start by what is gained "
    "if the idea holds; the order is yours to change on Ideas."
)


class NotDone(Exception):
    """A press on the page that is refused; the message says why."""


# ---------- the tree ----------


@dataclass(frozen=True)
class Made:
    """An idea a step made, with how far the work on it got and the steps that started from it."""

    ref: Ref
    stage: marks.Stage
    began: str
    start: Query  # what the address of the builder asks for when a step is to start from it


@dataclass(frozen=True)
class Node:
    """One step in the tree, with the steps that started from the ideas it made."""

    anchor: str
    label: str
    chain: Chain
    made: tuple[Made, ...]
    in_hand: bool
    under: tuple[Node, ...]
    ideas: int = 0  # the ideas made by the steps under it
    candidates: int = 0  # how many of those are candidates
    leads: int = 0  # the candidates it made itself or has under it: what a folded tree orders by
    # In a folded tree only: what lies under it in words, whether it is drawn open, and the branches
    # beyond its first few, which open together at a press.
    holds: str = ""
    open: bool = True
    more: tuple[Node, ...] = ()
    more_says: str = ""


@dataclass(frozen=True)
class Tree:
    title: str  # what the opening asks
    began: str
    start: Query
    nodes: tuple[Node, ...]
    aside: str
    unwritten: bool  # a link of some chain is Claude's reading, so the tree explains the mark
    folded: bool = False
    holds: str = ""
    more: tuple[Node, ...] = ()
    more_says: str = ""
    reading: str = READING_A_LINE
    unwritten_says: str = said.UNWRITTEN


def _began(steps: Sequence[Placed], start: str) -> str:
    number = len(rules.started_at(steps, start))
    return f"{n_of(number, 'step')} started here" if number else ""


def _made(work: Work, steps: Sequence[Placed], idea_id: str, building: Building) -> Made:
    held = work.claim_set.ideas
    idea = next((one for one in held.ideas if one.id == idea_id), None) if held else None
    stage = marks.stage(work.stage(idea).value) if idea else marks.Stage(word="not in the record of ideas")
    start = _query(replace(building, start=idea_id))
    return Made(ref=work.idea_ref(idea_id), stage=stage, began=_began(steps, idea_id), start=start)


def _lies_under(ideas: int, candidates: int) -> str:
    if not ideas:
        return ""
    among = n_of(candidates, "candidate") if candidates else "no candidate"
    return f"{n_of(ideas, 'idea')} under it · {among}"


def _branches(nodes: Sequence[Node], fold: bool) -> tuple[tuple[Node, ...], tuple[Node, ...]]:
    """The branches under one start: those drawn, and those folded together behind them. A folded tree
    puts first the branches that lead to most candidates, then those with most ideas under them; a tree
    that is not folded keeps the order of the steps and draws them all."""
    if not fold:
        return tuple(nodes), ()
    ordered = sorted(nodes, key=lambda one: (-one.leads, -one.ideas))
    return tuple(ordered[:OPEN_BRANCHES]), tuple(ordered[OPEN_BRANCHES:])


def _more_says(more: Sequence[Node], where: str) -> str:
    return f"+ {n_of(len(more), 'more step')} from {where}, folded" if more else ""


def _node(
    work: Work,
    steps: Sequence[Placed],
    one: Placed,
    building: Building,
    fold: bool,
    candidates: frozenset[str],
    depth: int = 1,
) -> Node:
    under = tuple(
        _node(work, steps, child, building, fold, candidates, depth + 1)
        for idea_id in one.step.made
        for child in rules.started_at(steps, idea_id)
    )
    ideas = sum(len(child.made) + child.ideas for child in under)
    beneath = sum(child.leads for child in under)
    drawn, more = _branches(under, fold)
    return Node(
        anchor=said.tree_anchor(one),
        label=said.label(work, one),
        chain=said.chain(work, one.step),
        made=tuple(_made(work, steps, idea_id, building) for idea_id in one.step.made),
        in_hand=one.step.in_hand,
        under=drawn,
        ideas=ideas,
        candidates=beneath,
        leads=beneath + sum(1 for idea_id in one.step.made if idea_id in candidates),
        holds=_lies_under(ideas, beneath) if fold else "",
        open=not fold or depth < OPEN_DEEP,
        more=more,
        more_says=_more_says(more, "here"),
    )


def _candidates(work: Work) -> frozenset[str]:
    """The ideas above the line, as the pages show them: the record, with the owner's word on top."""
    shown = ideas_view.arranged(work)
    if shown is None:
        return frozenset()
    return frozenset(one.id for one in shown.ideas.ideas if one.stands.where is Where.CANDIDATE)


def tree(work: Work, building: Building) -> Tree:
    steps = work.search
    from_opening = rules.started_at(steps, OPENING)
    opening = work.claim_set.opening
    deeper = len(steps) - len(from_opening)
    fold = len(steps) > FOLD_FROM
    candidates = _candidates(work)
    nodes = tuple(_node(work, steps, one, building, fold, candidates) for one in from_opening)
    drawn, more = _branches(nodes, fold)
    ideas = sum(len(one.made) + one.ideas for one in nodes)
    return Tree(
        title=opening.title if opening else work.name,
        began=_began(steps, OPENING),
        start=_query(replace(building, start=OPENING)),
        nodes=drawn,
        aside=FOLDED
        if fold
        else (
            f"{n_of(len(steps), 'step')}: {len(from_opening)} from the opening, "
            f"{deeper} from an idea already found"
        ),
        unwritten=any(not link.written for one in steps for link in one.step.chain),
        folded=fold,
        holds=_lies_under(ideas, sum(one.leads for one in nodes)) if fold else "",
        more=more,
        more_says=_more_says(more, "the opening"),
    )


@dataclass(frozen=True)
class StartNext:
    """A candidate no step has started from yet."""

    place: int
    ref: Ref
    came: Came
    gain: str
    start: Query


@dataclass(frozen=True)
class WhereNext:
    rows: tuple[StartNext, ...]
    says: str


def where_next(work: Work, building: Building) -> WhereNext | None:
    """Where a search that has grown large could go on from: the candidates no step has started from,
    best first. None for a search small enough to be read whole, and when every candidate was a start."""
    shown = ideas_view.arranged(work)
    if shown is None or len(work.search) <= FOLD_FROM:
        return None
    started = set(rules.starts(work.search))
    ranked = sorted(
        (one for one in shown.ideas.ideas if one.stands.where is Where.CANDIDATE and one.id not in started),
        key=lambda one: one.stands.rank or 0,
    )
    if not ranked:
        return None
    rows = []
    for place, idea in enumerate(ranked, start=1):
        line = work.idea_line(idea)
        rows.append(
            StartNext(
                place=place,
                ref=work.idea_ref(idea.id),
                came=said.came(work, idea),
                gain=line.more if line else "",
                start=_query(replace(building, start=idea.id)),
            )
        )
    never = len(shown.ideas.ideas) - len(started)
    says = (
        f"{START_NEXT} {n_of(never, 'idea')} never started a step, and an idea set aside can still start one."
    )
    return WhereNext(rows=tuple(rows), says=says)


# ---------- a step as far as the owner has built it ----------


@dataclass(frozen=True)
class Building:
    """A step as far as it is built, as the page's address says it."""

    start: str = OPENING
    chain: tuple[str, ...] = ()
    domains: tuple[str, ...] = ()


def _query(building: Building) -> Query:
    return (
        *said.start_query(building.start),
        *(("technique", code) for code in building.chain),
        *(("domain", name) for name in building.domains),
    )


def _known(work: Work) -> tuple[frozenset[str], dict[str, str], tuple[str, ...]]:
    """What a step can be built from: the ideas found, the techniques by code, and the owner's domains."""
    held = work.claim_set.ideas
    ideas = frozenset(one.id for one in held.ideas) if held else frozenset()
    return ideas, said.technique_names(work), tuple(one.name for one in held.domains) if held else ()


def understood(work: Work, asked: Building) -> Building:
    """What an address asks to be built, as far as the records know it: a start, a technique or a domain
    they do not hold is left out, and so are domains while no frame collision is in the chain. An address
    changes nothing, so one that is not what the page sends is not refused."""
    ideas, names, domains = _known(work)
    chain = tuple(dict.fromkeys(code for code in asked.chain if code in names))
    collide = FRAME_COLLISION in chain
    kept = tuple(dict.fromkeys(name for name in asked.domains if name in domains)) if collide else ()
    return Building(
        start=asked.start if asked.start in ideas else OPENING,
        chain=chain,
        domains=kept[: rules.DOMAINS_MOST],
    )


@dataclass(frozen=True)
class Pick:
    """One thing the builder offers, as a link that puts it in or takes it out."""

    label: str
    query: Query
    on: bool = False
    order: int = 0  # its place in the chain, for a technique that is in it
    collision: bool = False
    tag: Tag | None = None
    off: bool = False  # it cannot be added as things stand


@dataclass(frozen=True)
class Level:
    name: str
    picks: tuple[Pick, ...]
    says: str = ""  # what the manual calls the level


@dataclass(frozen=True)
class Builder:
    starts: tuple[Option, ...]
    carried: Query  # what the form that sets the start carries along: the chain and the domains
    levels: tuple[Level, ...]
    domains: tuple[Pick, ...]  # shown once a frame collision is in the chain
    need: str
    line: str
    whole: bool  # it can be added
    was: str  # said when this very step was taken already
    added: bool  # it is one of the steps chosen
    step: Query  # the fields of the press that adds it, or takes it out
    trouble: str = ""
    full: str = ""  # why no further domain can be pressed, once that is so


def _toggled(chain: tuple[str, ...], code: str) -> tuple[str, ...]:
    return tuple(one for one in chain if one != code) if code in chain else (*chain, code)


def _step_fields(work: Work, building: Building) -> Query:
    return (("opening", work.name), ("start", building.start), *_query(replace(building, start=OPENING)))


def _levels(work: Work, building: Building) -> tuple[Level, ...]:
    # The manual's techniques, or where it cannot be read those the search has used.
    names = said.technique_names(work)
    codes = sorted(names)
    found: dict[str, list[Pick]] = {}
    for code in codes:
        chain = _toggled(building.chain, code)
        domains = building.domains if FRAME_COLLISION in chain else ()
        found.setdefault(code.split("-")[1], []).append(
            Pick(
                label=names[code],
                query=_query(replace(building, chain=chain, domains=domains)),
                on=code in building.chain,
                order=building.chain.index(code) + 1 if code in building.chain else 0,
                collision=code == FRAME_COLLISION,
            )
        )
    called = said.level_names(work)
    return tuple(
        Level(name=level, picks=tuple(picks), says=called.get(level, "")) for level, picks in found.items()
    )


def _domain_picks(work: Work, building: Building) -> tuple[Pick, ...]:
    held = work.claim_set.ideas
    if held is None or FRAME_COLLISION not in building.chain:
        return ()
    full = len(building.domains) >= rules.DOMAINS_MOST
    return tuple(
        Pick(
            label=tag_of(one).name,
            query=_query(replace(building, domains=_toggled(building.domains, one.name))),
            on=one.name in building.domains,
            tag=tag_of(one),
            off=full and one.name not in building.domains,
        )
        for one in held.domains
    )


def _was(work: Work, building: Building) -> str:
    same = rules.same_step(work.search, building.start, building.chain, building.domains)
    if not same:
        return ""
    made = [f"{idea} {work.idea_ref(idea).name}".strip() for one in same for idea in one.step.made]
    which = ", ".join(said.label(work, one) for one in same)
    return f"This was {which}" + (f", which made {', '.join(made)}" if made else "") + f". {TRIED_AGAIN}"


def builder(work: Work, building: Building, chosen: Sequence[str]) -> Builder:
    held = work.claim_set.ideas
    ideas = held.ideas if held else ()
    names = said.technique_names(work)
    whole = not rules.not_whole(building.chain, building.domains)
    line = said.step_line(work, building.start, building.chain, building.domains) if whole else ""
    starts = (
        Option(OPENING, "The opening", on=building.start == OPENING),
        *(
            Option(one.id, f"{one.id} · {work.idea_ref(one.id).name}", on=building.start == one.id)
            for one in ideas
        ),
    )
    domains = _domain_picks(work, building)
    return Builder(
        starts=starts,
        carried=_query(replace(building, start=OPENING)),
        levels=_levels(work, building),
        domains=domains,
        need=NEEDS_COLLISION.format(name=names.get(FRAME_COLLISION, "a frame collision")),
        line=line or NOTHING_BUILT,
        whole=whole,
        was=_was(work, building) if whole else "",
        added=bool(line) and line in chosen,
        step=_step_fields(work, building),
        trouble="" if work.techniques else NO_MANUAL,
        full=TWO_AT_MOST if any(one.off for one in domains) else "",
    )


# ---------- what is tried next: the question, and the steps of the owner's choice ----------


def ask_id(name: str) -> str:
    """The question of one opening, as the desk names it."""
    return "tried-next-" + (re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "opening")


def _last_run(work: Work) -> Exploration | None:
    runs = work.claim_set.explorations
    return runs[-1] if runs else None


def question(work: Work) -> Ask:
    """What is tried next on the opening, with what each choice costs in steps and what Claude would
    pick. The pick is Claude's rule: the collisions of the owner's domains not tried from the opening
    first, a bounded piece of work; then one step deeper from each idea still to work on."""
    steps = work.search
    held = work.claim_set.ideas
    domains = [one.name for one in held.domains] if held else []
    open_ = [combo for combo in rules.collisions(domains) if not rules.collided(steps, OPENING, combo)]
    run = _last_run(work)
    becomes = (
        f"It becomes step {len(run.steps) + 1} of run {run.run}"
        if run
        else "It becomes the first step of run 1"
    )
    counted = ideas_view.counted(work)
    to_work_on = counted.to_work_on if counted else 0
    options: list[waiting.Option] = []
    if len(open_) == 1:
        only = open_[0]
        label = (
            f"Collide {only[0]} with {only[1]}, from the opening"
            if len(only) > 1
            else f"Set {only[0]} against the opening itself"
        )
        effect = (
            "The one frame collision of your domains not tried from the opening. "
            f"{becomes} and is written into the log. No other model is asked."
        )
        options.append(waiting.Option(id=UNTRIED, label=label, effect=effect, cost="1 step"))
        why = "It is the one collision of your domains not tried from the opening, and it costs one step."
    elif open_:
        listed = "; ".join(said.collision_words(combo) for combo in open_)
        effect = (
            f"Each becomes a step, one at a time, and is written into the log: {listed}. No other model "
            "is asked."
        )
        label = f"The {len(open_)} collisions of your domains not tried from the opening"
        options.append(waiting.Option(id=UNTRIED, label=label, effect=effect, cost=n_of(len(open_), "step")))
        why = "They are the collisions of your domains not tried from the opening: a bounded piece of work."
    options.append(
        waiting.Option(
            id=MY_STEPS,
            label="Steps of my choice",
            effect=(
                "Build each one below: where it starts, its techniques in order and, with a frame "
                "collision, its domains. Or press + on a collision not tried, in the table further down. "
                "What you chose is listed here."
            ),
            cost="1 step each",
        )
    )
    if to_work_on:
        options.append(
            waiting.Option(
                id=DEEPER,
                label="Go deeper: one step from each idea still to work on",
                effect=(
                    f"Each of the {n_of(to_work_on, 'idea')} still to work on becomes a starting point, "
                    "once. For each, Claude chooses the collision and the techniques to chain and gives "
                    "its reason in the log. One step at a time; you can stop after any step."
                ),
                cost=n_of(to_work_on, "step"),
            )
        )
    options.append(
        waiting.Option(
            id=NEW_DOMAIN,
            label="A new domain first",
            effect=(
                "Name it in the note. It joins your library, and from the opening it is collided alone "
                "and against each domain you have, before anything else."
            ),
            cost=f"{n_of(1 + len(domains), 'step')} to begin with",
        )
    )
    options.append(
        waiting.Option(
            id=NOTHING,
            label="Nothing for now",
            effect="The opening rests, and the work stays on the suite.",
            cost="no steps",
        )
    )
    if open_:
        pick = UNTRIED
    elif to_work_on:
        pick = DEEPER
        why = (
            "Every collision of your domains has been tried from the opening, so the next new ground "
            "lies under the ideas found."
        )
    else:
        pick = NOTHING
        why = (
            "Every collision of your domains has been tried from the opening, and no idea is left to work on."
        )
    from_opening = len(rules.started_at(steps, OPENING))
    ideas = len(held.ideas) if held else 0
    going = next((one for one in work.claim_set.explorations if one.going), None)
    about = (
        f"The search has made {n_of(ideas, 'idea')} in {n_of(len(steps), 'step')}: {from_opening} started "
        f"from the opening and {len(steps) - from_opening} from an idea already found. "
        + (f"Run {going.run} is going now. " if going else "Nothing runs until you choose. ")
        + "A step is one start, a chain of one or more techniques and, for a frame collision, its "
        "domains; each is written into the log. The log holds no time for a single step, so each choice "
        "gives its cost in steps."
    )
    opening = work.claim_set.opening
    return Ask(
        id=ask_id(work.name),
        topic="This opening",
        source=f"What is tried next on {opening.title if opening else work.name}",
        question="What is tried next on this opening?",
        about=about,
        options=tuple(options),
        pick=pick,
        why=why,
        more=("D13", "D28", "D29"),
    )


def _in_play(work: Work, ask: Ask) -> Shown | None:
    """The owner's answer while it can still change what Claude does: kept and not sent, or sent and not
    yet answered."""
    has = for_you.held(ask, work.sheet or ())
    if has.unsent is not None:
        return has.unsent
    return has.standing if has.standing is not None and has.standing.entry.reply is None else None


def chosen(work: Work, ask: Ask | None = None) -> tuple[str, ...]:
    """The steps of the owner's choice that are in play, one line each."""
    one = _in_play(work, ask or question(work))
    mine = one is not None and one.entry.what is not None and one.entry.what.id == MY_STEPS
    return one.entry.items if one is not None and mine else ()


def _note(has: for_you.Held) -> str:
    """The note that stands beside the question."""
    noted = has.unsent or has.note or has.standing
    return noted.entry.note if noted else ""


def add_step(work: Work, asked: Building) -> tuple[tuple[str, ...], desk.Press | None]:
    """What the desk is handed when the owner adds a step they built: their answer becomes "Steps of my
    choice", with this step as one more line of it. Refused when it is no step the records allow."""
    if work.sheet is None or not work.claim_set.explorations:
        raise NotDone("This opening has no search to add a step to.")
    ideas, names, domains = _known(work)
    unknown = (
        asked.start not in ideas | {OPENING}
        or any(code not in names for code in asked.chain)
        or any(name not in domains for name in asked.domains)
        or len(set(asked.chain)) != len(asked.chain)
    )
    if unknown:
        raise NotDone("This is not a step the page offers.")
    wrong = rules.not_whole(asked.chain, asked.domains)
    if wrong:
        raise NotDone(wrong)
    ask = question(work)
    line = said.step_line(work, asked.start, asked.chain, asked.domains)
    have = chosen(work, ask)
    if line in have:
        raise NotDone("This step is chosen already.")
    has = for_you.held(ask, work.sheet)
    return for_you.pressed(ask, has, MY_STEPS, _note(has), items=(*have, line))


def remove_step(work: Work, line: str) -> tuple[tuple[str, ...], desk.Press | None]:
    """What the desk is handed when the owner takes a step of their choice out again. With the last one
    gone there is no answer left to keep: what was not sent goes, and its note stays as a note."""
    if work.sheet is None:
        raise NotDone("These pages were started without your desk.")
    ask = question(work)
    have = chosen(work, ask)
    if line not in have:
        raise NotDone("This step is not among those you chose.")
    rest = tuple(one for one in have if one != line)
    has = for_you.held(ask, work.sheet)
    if rest:
        return for_you.pressed(ask, has, MY_STEPS, _note(has), items=rest)
    if has.unsent is None:
        raise NotDone(
            "This is the last step of an answer you sent. Take the answer back on For you, or take "
            "another choice of the question."
        )
    note = has.unsent.entry.note
    return (has.unsent.entry.id,), notes.press(waiting.on_the_desk(ask), note) if note else None


@dataclass(frozen=True)
class Choosing:
    """The steps of the owner's choice, said under the question."""

    steps: tuple[str, ...]
    words: str
    state: str
    fields: Query  # what the press that takes one out carries, beside the step's own line


def _choosing(work: Work, ask: Ask, card: for_you.Card) -> Choosing:
    steps = chosen(work, ask)
    one = _in_play(work, ask)
    if not steps:
        return Choosing((), NO_STEP_CHOSEN, "", ())
    return Choosing(
        steps=steps,
        words=f"Your answer above is “{card.chose}”. {DROPS}",
        state=notes.stands(one) if one else "",
        fields=(("opening", work.name),),
    )


def card(work: Work, ask: Ask) -> for_you.Card:
    """The question's card. "Steps of my choice" is no answer without a step, so it cannot be pressed
    until one is chosen."""
    made = for_you.card(ask, work.sheet or ())
    empty = not chosen(work, ask)
    choices = tuple(
        replace(one, off=BUILD_FIRST) if one.value == MY_STEPS and empty and not one.on else one
        for one in made.choices
    )
    return replace(made, choices=choices)


# ---------- a run that is going ----------


def run_named(work: Work, run: int) -> Named:
    """A run as the owner's desk names it."""
    return Named(id=rules.on_the_desk(work.name, run), words=f"Run {run} of the search on “{work.brief}”")


def run_of(about: str) -> tuple[str, int] | None:
    """The opening and the run that a name on the desk stands for."""
    name, _, number = about.removeprefix(notes.RUN).rpartition("/")
    return (name, int(number)) if about.startswith(notes.RUN) and name and number.isdecimal() else None


def held_run(work: Work, run: int) -> Shown | None:
    """The owner's pause or stop on a run, while it holds."""
    about = run_named(work, run).id
    stops = (
        one
        for one in reversed(work.sheet or ())
        if one.entry.kind is Kind.STOP and one.entry.about.id == about
    )
    return next((one for one in stops if one.holds), None)


def stop_press(work: Work, run: int, what: str, reason: str) -> desk.Press:
    """What the owner's desk is handed when they pause or stop a run. It is in force from the press."""
    return desk.Press(
        kind=Kind.STOP,
        about=run_named(work, run),
        what=Named(id=what, words=HOLDS[what]),
        note=reason.strip(),
    )


@dataclass(frozen=True)
class Hold:
    """The owner's pause or stop on a run, while it holds."""

    words: str
    since: str
    reason: str
    lift: str


@dataclass(frozen=True)
class Going:
    """A run that is going, with the owner's ways to hold it."""

    run: int
    about: str  # its name on the desk
    in_hand: str
    hold: Hold | None
    note: notes.Place | None
    rules: str = RUN_RULES


def going(work: Work) -> Going | None:
    run = next((one for one in reversed(work.claim_set.explorations) if one.going), None)
    if run is None:
        return None
    step = rules.in_hand(run)
    named = run_named(work, run.run)
    stop = held_run(work, run.run)
    hold = None
    if stop is not None and stop.entry.what is not None:
        paused = stop.entry.what.id == PAUSE
        hold = Hold(
            words="Paused by you" if paused else "Stopped by you",
            since=when(stop.entry.kept),
            reason=stop.entry.note,
            lift="Go on" if paused else "Undo the stop",
        )
    in_hand = (
        f"Step {step.n} is in hand: "
        f"{said.step_line(work, step.start, step.codes(), step.domains, step.earlier)}."
        if step
        else "No step is in hand: the next one has not begun."
    )
    place = notes.place(named, ON_THIS_RUN, work.sheet) if work.sheet is not None else None
    return Going(run=run.run, about=named.id, in_hand=in_hand, hold=hold, note=place)


# ---------- the page ----------


@dataclass(frozen=True)
class RunLine:
    label: str
    counts: str


@dataclass(frozen=True)
class ExplorationPage:
    lead: str
    yours: str
    runs: tuple[RunLine, ...]
    boxes: tuple[Box, ...]
    under: str
    figures: tuple[Tile, ...]
    card: for_you.Card
    choosing: Choosing
    builder: Builder
    tree: Tree
    where: WhereNext | None  # only in a search large enough to be drawn folded
    going: Going | None
    untried: Untried
    here: str
    desk: bool
    unsent: int  # how many things the owner keeps and has not sent
    trouble: tuple[str, ...] = ()
    not_a_share: str = NOT_A_SHARE
    note_most: int = notes.NOTE_MOST
    not_built: str = site.NOT_BUILT
    send_href: str = site.YOURS
    holds: tuple[tuple[str, str], ...] = tuple(HOLDS.items())


def _run_line(work: Work, run: Exploration) -> RunLine:
    ideas = sum(len(step.made) for step in run.steps)
    written = sum(1 for step in run.steps if not step.in_hand)
    others = ", ".join(run.others) + " took part" if run.others else "no other model took part"
    if run.going:
        return RunLine(
            f"Run {run.run} · going", f"{n_of(written, 'step')} written · {n_of(ideas, 'idea')} so far"
        )
    return RunLine(
        f"Run {run.run} · {day(run.on)}", f"{n_of(written, 'step')} · {n_of(ideas, 'idea')} · {others}"
    )


def _the_line(line: Sequence[str]) -> str:
    """The furthest line of the search in words: its first ideas by their numbers, and how many follow."""
    named, more = line[:LINE_NAMED], len(line) - LINE_NAMED
    shown = " → ".join((said.THE_OPENING, *named))
    return f"{shown} → {n_of(more, 'idea')} more" if more > 0 else shown


def _figures(work: Work) -> tuple[Tile, ...]:
    steps = work.search
    held = work.claim_set.ideas
    ideas = len(held.ideas) if held else 0
    domains = [one.name for one in held.domains] if held else []
    line = rules.furthest_line(steps)
    starts = rules.starts(steps)
    combos = rules.collisions(domains)
    open_ = [said.collision_words(combo) for combo in combos if not rules.collided(steps, OPENING, combo)]
    used = {code for one in steps for code in one.step.codes()}
    manual = len(work.techniques)
    return (
        Tile(f"{len(line)} deep", "the furthest line of the search", _the_line(line)),
        Tile(
            f"{len(starts)} of {ideas}",
            "ideas used as a starting point",
            f"{ideas - len(starts)} have never been started from",
        ),
        Tile(
            f"{len(combos) - len(open_)} of {len(combos)}",
            "collisions of your domains tried from the opening",
            f"not tried: {'; '.join(open_)}" if open_ else "each domain alone and each pair",
        ),
        Tile(
            f"{len(used)} of {manual}" if manual else str(len(used)),
            "exploration techniques used in a chain",
            "the rest are listed under “What is untried”" if manual else "your manual could not be read",
        ),
    )


def exploration(work: Work, asked: Building | None = None) -> ExplorationPage | None:
    """The Exploration page of an opening; None when no run of its search is recorded."""
    if not work.claim_set.explorations:
        return None
    building = understood(work, asked or Building())
    ask = question(work)
    counted = ideas_view.counted(work)
    run_goes = going(work)
    steps = chosen(work, ask)
    shown = card(work, ask)
    return ExplorationPage(
        lead=LEAD,
        yours=A_RUN_GOES if run_goes else NOTHING_RUNS,
        runs=tuple(_run_line(work, run) for run in work.claim_set.explorations),
        boxes=counted.boxes if counted else (),
        under=counted.under if counted else "",
        figures=_figures(work),
        card=shown,
        choosing=_choosing(work, ask, shown),
        builder=builder(work, building, steps),
        tree=tree(work, building),
        where=where_next(work, building),
        going=run_goes,
        untried=untried.untried(work, steps, _query(replace(building, start=OPENING))),
        here=site.opening_path(work.name, site.EXPLORATION.key),
        desk=work.sheet is not None,
        unsent=sum(1 for one in work.sheet or () if one.entry.sent is None),
        trouble=work.trouble,
    )
