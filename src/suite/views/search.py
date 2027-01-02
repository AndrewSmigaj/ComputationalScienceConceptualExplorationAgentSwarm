"""A step of the search as the pages say it: its chain of techniques with the domains its frame collision
collided, and the same step in one line of words.

Every page that names a step says it this way, so a step reads the same in the tree, under an idea and in
the owner's own answer."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from suite.domain import explorations as rules
from suite.domain.explorations import FRAME_COLLISION, OPENING, Placed, Step
from suite.domain.ideas import Domain, Idea
from suite.views import site
from suite.views.opening import Ref, Work
from suite.views.wording import capital, n_of

THE_OPENING = "the opening"
UNWRITTEN = (
    "Not written in the log. The step borrowed a picture from the domain shown, and by your account of "
    "the search that is a frame collision. Claude’s reading."
)
NOT_A_DOMAIN = "not one of the record’s domains"

# What an address of a page of the search asks for, as pairs of a name and a value.
Query = tuple[tuple[str, str], ...]


@dataclass(frozen=True)
class Tag:
    """Where a picture was borrowed from: one of the owner's domains, or our own earlier work."""

    tag: str
    name: str
    says: str
    earlier: bool = False


OUR_OWN = Tag("Earlier", "Our earlier work", "borrowed from our own earlier work; not a domain", earlier=True)


def tag_of(domain: Domain) -> Tag:
    """One of the owner's domains as the pages tag it."""
    return Tag(domain.short, capital(domain.name), domain.given_as)


@dataclass(frozen=True)
class Tech:
    """One technique of a chain as it is drawn."""

    name: str
    collide: bool = False  # the frame collision: the domains stand inside it
    unwritten: bool = False  # the log does not write it: Claude's reading
    tags: tuple[Tag, ...] = ()  # what it collided


@dataclass(frozen=True)
class Chain:
    links: tuple[Tech, ...]
    on: tuple[Tag, ...] = ()  # what the step borrowed from without a frame collision
    unwritten_says: str = UNWRITTEN  # what the mark on a link the log does not write stands for


def technique_names(work: Work) -> dict[str, str]:
    """Each technique's name by its code: the manual's, and for a code the manual does not hold the name
    the record of ideas writes beside it."""
    held = work.claim_set.ideas
    written = (
        operator.partition(" ") for idea in (held.ideas if held else ()) for operator in idea.operators
    )
    names = {code: name or code for code, _, name in written}
    return names | {one.code: one.name for one in work.techniques}


def level_names(work: Work) -> dict[str, str]:
    """What the manual calls each of its levels, by the level's short code. A level it gives no name is
    left out, and so is every level where the manual cannot be read."""
    return {one.level: one.level_name for one in work.techniques if one.level_name}


def _tags(work: Work, domains: Sequence[str], earlier: bool) -> tuple[Tag, ...]:
    held = work.claim_set.ideas
    by_name = {one.name: one for one in (held.domains if held else ())}
    tags = [
        tag_of(by_name[name]) if name in by_name else Tag(name[:4], name, NOT_A_DOMAIN) for name in domains
    ]
    return (*tags, *((OUR_OWN,) if earlier else ()))


def chain(work: Work, step: Step) -> Chain:
    names = technique_names(work)
    borrowed = _tags(work, step.domains, step.earlier)
    links = tuple(
        Tech(
            name=names.get(link.technique, link.technique),
            collide=link.technique == FRAME_COLLISION,
            unwritten=not link.written,
            tags=borrowed if link.technique == FRAME_COLLISION else (),
        )
        for link in step.chain
    )
    return Chain(links=links, on=() if step.collides else borrowed)


def collision_words(domains: Sequence[str], earlier: bool = False) -> str:
    """What a frame collision collided, in words: biology × aerodynamics."""
    return " × ".join([*domains, *(("our earlier work",) if earlier else ())])


def start_words(work: Work, start: str) -> str:
    return THE_OPENING if start == OPENING else f"{start} {work.idea_ref(start).name}".strip()


def chain_words(work: Work, codes: Sequence[str], domains: Sequence[str], earlier: bool = False) -> str:
    """A chain in words, in order: Frame Collision (biology × aerodynamics), then Discord Injection."""
    names = technique_names(work)
    collided = collision_words(domains, earlier)
    return ", then ".join(
        f"{names.get(code, code)} ({collided})"
        if code == FRAME_COLLISION and collided
        else names.get(code, code)
        for code in codes
    )


def step_line(
    work: Work, start: str, codes: Sequence[str], domains: Sequence[str], earlier: bool = False
) -> str:
    """A step in one line: where it starts, then its chain."""
    return f"From {start_words(work, start)}: {chain_words(work, codes, domains, earlier)}"


def label(work: Work, one: Placed) -> str:
    """A step by its number; with its run while the search has more than one."""
    alone = len(work.claim_set.explorations) < 2
    return f"step {one.step.n}" if alone else f"run {one.run} · step {one.step.n}"


def tree_anchor(one: Placed) -> str:
    """Where a step stands in the tree of the Exploration page."""
    return f"tree-{one.run}-{one.step.n}"


def log_anchor(one: Placed) -> str:
    """Where a step stands in what the log tells, on the Exploration page."""
    return f"step-{one.run}-{one.step.n}"


def start_query(start: str) -> Query:
    """What the address of the builder asks for when a step is to start from one place."""
    return (("start", start),) if start != OPENING else ()


@dataclass(frozen=True)
class Came:
    """The step that made an idea: where it started, the techniques it chained, and where it borrowed its
    picture. Where no record of the run is kept, only the step's number and the places borrowed from."""

    words: str
    tags: tuple[Tag, ...]
    start: Ref | None = None  # the idea the step started from; none for the opening
    chain: Chain | None = None  # none where the run has no record
    href: str = ""  # the step in what the log tells, on the Exploration page
    in_log: str = ""  # the words of that link


def borrowed(work: Work, idea: Idea) -> tuple[Tag, ...]:
    """Where an idea's pictures were borrowed from, each place once, in the order written."""
    held = work.claim_set.ideas
    by_name = {one.name: one for one in (held.domains if held else ())}
    found: list[Tag] = []
    for frame in idea.frames:
        domain = by_name.get(frame.domain)
        tag = OUR_OWN if domain is None else tag_of(domain)
        if tag not in found:
            found.append(tag)
    return tuple(found)


def came(work: Work, idea: Idea) -> Came:
    tags = borrowed(work, idea)
    one = rules.maker(work.search, idea.id)
    if one is None:
        made = idea.made_by
        return Came(words=f"run {made.run} · step {made.step}", tags=tags)
    here = site.opening_path(work.name, site.EXPLORATION.key)
    return Came(
        words=label(work, one),
        tags=tags,
        start=work.idea_ref(one.step.start) if one.step.start != OPENING else None,
        chain=chain(work, one.step),
        href=f"{here}#{log_anchor(one)}",
        in_log=f"step {one.step.n} of run {one.run}, in the log",
    )


def began(work: Work, start: str) -> str:
    """How many steps started from one place, in words; empty when none did."""
    number = len(rules.started_at(work.search, start))
    return f"{n_of(number, 'step')} started from it" if number else ""


def start_href(work: Work, start: str) -> str:
    """The address of the builder with a step set to start from one place."""
    here = site.opening_path(work.name, site.EXPLORATION.key)
    return f"{here}?start={start}#build" if start != OPENING else f"{here}#build"
