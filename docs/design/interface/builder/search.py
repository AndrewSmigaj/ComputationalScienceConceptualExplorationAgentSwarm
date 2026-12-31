"""The search on one opening, as the owner describes it (D29).

A step starts from the opening or from an idea already found, chains one or more exploration techniques, and brings
a domain in only through a frame collision. The ideas a search makes are then filtered down to a few candidates.
Everything here is worked out from the run's log and the record of ideas; nothing is stored.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations

from data import DOMAINS, EARLIER, NAMES, Records, Row, domain_key, domain_keys, level_of, technique_codes

# The technique of the owner's manual that brings a domain in.
COLLISION = "CEO-L3-01"
# The start of a step that began at the opening itself, in the log and in the words of a step.
OPENING = ""
OPENING_WORDS = "the opening"


@dataclass(frozen=True)
class Link:
    """One technique in a step's chain. Not written: the log names no frame collision, though a domain lent the picture."""

    code: str
    name: str
    written: bool = True


@dataclass(frozen=True)
class Step:
    """One step of a run: where it started, the techniques it chained, the domains it collided, and the idea it made."""

    n: int
    start: str
    chain: tuple[Link, ...]
    domains: tuple[str, ...]
    earlier: bool
    idea: Row

    @property
    def collides(self) -> bool:
        return any(link.code == COLLISION for link in self.chain)


def steps_of(records: Records) -> list[Step]:
    """The steps of the run, each with the idea it made. The record of ideas gives the chain and the domains; the log gives the start."""
    names = dict(records.operators)
    by_id = {idea["id"]: idea for idea in records.ideas}
    steps = []
    for row in records.run_steps:
        for idea_id in row["ideas"]:
            idea = by_id[idea_id]
            codes = technique_codes(idea)
            keys = domain_keys(idea)
            domains = tuple(key for key in keys if key in DOMAINS)
            chain = tuple(Link(code, names[code]) for code in codes)
            if domains and COLLISION not in codes:
                chain = (Link(COLLISION, names[COLLISION], written=False), *chain)
            steps.append(Step(row["n"], row["from"], chain, domains, EARLIER.key in keys, idea))
    missing = set(by_id) - {step.idea["id"] for step in steps}
    if missing or len(steps) != len(by_id):
        raise ValueError(f"the run's log and the record of ideas disagree on which step made which idea: {sorted(missing)}")
    return steps


def started_at(steps: list[Step]) -> dict[str, list[Step]]:
    """The steps under the place each started from: OPENING, or an idea's number."""
    under: dict[str, list[Step]] = {}
    for step in steps:
        under.setdefault(step.start, []).append(step)
    return under


def furthest_line(steps: list[Step]) -> list[str]:
    """The longest line of ideas, each started from the one before; the first started from the opening."""
    start_of = {step.idea["id"]: step.start for step in steps}

    def line(idea_id: str) -> list[str]:
        return [idea_id] if start_of[idea_id] == OPENING else [*line(start_of[idea_id]), idea_id]

    return max((line(idea_id) for idea_id in start_of), key=len)


def collisions() -> list[tuple[str, ...]]:
    """Every frame collision the library allows from one start: each domain against the start itself, then each pair of domains."""
    return [*((key,) for key in DOMAINS), *combinations(DOMAINS, 2)]


def collided(steps: list[Step], start: str) -> dict[tuple[str, ...], list[Step]]:
    """The steps from one start, under the domains each collided."""
    return {combo: [step for step in steps if step.start == start and set(step.domains) == set(combo)] for combo in collisions()}


def by_level(records: Records) -> dict[str, list[tuple[str, str]]]:
    """The manual's exploration techniques, as (code, name), under the level each stands on."""
    levels: dict[str, list[tuple[str, str]]] = {}
    for code, name in records.operators:
        levels.setdefault(level_of(code), []).append((code, name))
    return levels


def steps_with(steps: list[Step], code: str) -> list[Step]:
    return [step for step in steps if any(link.code == code for link in step.chain)]


def collision_words(domains: tuple[str, ...] | list[str], earlier: bool = False) -> str:
    """The domains of a collision in words: "biology × aerodynamics"."""
    names = [DOMAINS[key].name.lower() for key in domains] + (["our earlier work"] if earlier else [])
    return " × ".join(names)


def start_words(start: str) -> str:
    return OPENING_WORDS if start == OPENING else f"{start} {NAMES[start]}"


def step_words(start: str, chain: list[str], domains: tuple[str, ...] | list[str], collision: str, earlier: bool = False) -> str:
    """A step said in one line, the same on the page and in the script beside it: where from, the chain in order, the domains after the collision."""
    said = [f"{name} ({collision_words(domains, earlier)})" if name == collision and (domains or earlier) else name for name in chain]
    return f"From {start_words(start)}: " + ", then ".join(said)


def tried_key(start: str, chain: list[str], domains: tuple[str, ...] | list[str]) -> str:
    """What makes two steps the same step: the start, the techniques and the domains, in any order."""
    return "|".join((start_words(start), "+".join(sorted(chain)), "+".join(sorted(DOMAINS[key].name.lower() for key in domains))))


def counts(records: Records) -> Row:
    """How the search stands, counted from the log and the record of ideas."""
    steps = steps_of(records)
    under = started_at(steps)
    work, in_text, closed = records.ranked()
    kept = [*work, *in_text]
    from_opening = collided(steps, OPENING)
    return {
        "steps": len(steps),
        "ideas": len(records.ideas),
        "from_opening": len(under.get(OPENING, [])),
        "starts": sorted((start for start in under if start != OPENING), key=lambda idea_id: int(idea_id.split("-")[1])),
        "line": furthest_line(steps),
        "collisions": len(from_opening),
        "untried": [combo for combo, made in from_opening.items() if not made],
        "techniques": len(records.operators),
        "used": sum(1 for code, _ in records.operators if steps_with(steps, code)),
        "unwritten": sum(1 for step in steps if any(not link.written for link in step.chain)),
        "aside": len(closed),
        "kept": len(kept),
        "to_work_on": len(work),
        "stated": sum(1 for idea in kept if records.claims_of(idea["id"])),
        "in_text": len(in_text),
        "pictures": sum(1 for idea in records.ideas for frame in idea["frames"] if domain_key(frame) in DOMAINS),
    }
