"""A made-up search on the made-up opening, for the tests of runs and of the Exploration page: a manual of
five techniques, two domains, four ideas and the run of four steps that made them.

The tree it makes: steps 1 and 2 start from the opening; step 3 starts from I-2, and step 4 from I-3. Of the
three collisions the two domains allow from the opening, "weather" alone is not tried. Step 2's frame
collision is one the log does not write, and step 4 borrows from our own earlier work."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from typing import Any

from suite.domain.claimsets import ClaimSet
from suite.domain.desk import Shown
from suite.domain.explorations import Exploration, Link, Step, techniques_of
from suite.domain.ideas import Domain, Frame, Idea, Ideas, MadeBy, Where
from suite.domain.ideas import Stands as IdeaStands
from suite.domain.shapes import written
from suite.views.opening import Work
from tests.opening import some_work
from tests.project import IDEAS, SET, Project
from tests.support import A_DOMAIN, an_idea, ranked, some_ideas

TURN, PUSH, SWAP, COLLIDE, DRIFT = "CEO-L1-01", "CEO-L1-02", "CEO-L2-01", "CEO-L3-01", "CEO-L3-02"
MANUAL = """\
# A made-up manual

## 1.1 The first level

### 1.1.1 Turn It Over (CEO-L1-01)

Words about it.

### 1.1.2 Small Push (CEO-L1-02)

## 2.1 The second level

### 2.1.1 Swap The Roles (CEO-L2-01)

## 3.1 The third level

### 3.1.1 Two Pictures (CEO-L3-01)

### 3.1.2 Slow Drift (CEO-L3-02)
"""
TECHNIQUES = techniques_of(MANUAL)
WEATHER = Domain(name="weather", short="Wx", given_as="weather and its fronts")
SECTION = "The steps"
TOLD = {
    1: "Two Pictures with clockwork, then Turn It Over. Out: count by turning. → I-1.",
    2: "Swap The Roles, clockwork and weather. Out: gears as fronts. → I-2.",
    3: "Two Pictures with weather. In: I-2. Out: a front of gears. → I-3.",
    4: "Small Push on our own earlier count. In: I-3. Out: the count again. → I-4.",
}
THE_STEPS = f"\n## {SECTION}\n\n" + "".join(f"{n}. **{words}**\n" for n, words in TOLD.items())


def _more(number: int, title: str, **changes: Any) -> Idea:
    fields: dict[str, Any] = {
        "id": f"I-{number}",
        "title": title,
        "made_by": MadeBy(run=1, step=number),
        "statement": f"{title}.",
        "status": "idea only",
        "evidence": (),
        "stands": IdeaStands(where=Where.CANDIDATE, rank=number, why="made up"),
    }
    return an_idea(**(fields | changes))


def searched(*more: Idea) -> Ideas:
    """The made-up opening's two ideas and two found deeper, each as the step of its number made it."""
    first, second = IDEAS.ideas
    made = (
        first.model_copy(
            update={
                "operators": (f"{COLLIDE} Two Pictures", f"{TURN} Turn It Over"),
                "frames": (Frame(domain="clockwork", picture="an escapement"),),
            }
        ),
        second.model_copy(
            update={
                "operators": (f"{SWAP} Swap The Roles",),
                "frames": (
                    Frame(domain="clockwork", picture="a spring"),
                    Frame(domain="weather", picture="a front"),
                ),
            }
        ),
        _more(
            3,
            "A front of gears",
            operators=(f"{COLLIDE} Two Pictures",),
            frames=(Frame(domain="weather", picture="a squall"),),
        ),
        _more(
            4,
            "The count again",
            operators=(f"{PUSH} Small Push",),
            frames=(Frame(picture="our own earlier count"),),
        ),
    )
    return some_ideas(*ranked(*made, *more), opening="widgets", domains=(A_DOMAIN, WEATHER))


STEPS = (
    Step(n=1, chain=(Link(technique=COLLIDE), Link(technique=TURN)), domains=("clockwork",), made=("I-1",)),
    Step(
        n=2,
        chain=(Link(technique=COLLIDE, written=False), Link(technique=SWAP)),
        domains=("clockwork", "weather"),
        made=("I-2",),
    ),
    Step(n=3, start="I-2", chain=(Link(technique=COLLIDE),), domains=("weather",), made=("I-3",)),
    Step(n=4, start="I-3", chain=(Link(technique=PUSH),), earlier=True, made=("I-4",)),
)


def a_run(**changes: Any) -> Exploration:
    """The run of four steps that made the four ideas, at rest; `changes` change its record."""
    fields: dict[str, Any] = {"version": 1, "run": 1, "on": date(2026, 1, 2), "steps": STEPS}
    return Exploration(**(fields | changes))


def going(*more: Step) -> Exploration:
    """The same run still going: its four steps, then the steps given."""
    return a_run(going=True, steps=(*STEPS, *more))


IN_HAND = Step(n=5, start="I-4", chain=(Link(technique=DRIFT),), in_hand=True)


def searched_work(
    sheet: tuple[Shown, ...] | None = (), run: Exploration | None = None, **changes: Any
) -> Work:
    """The made-up opening with its search, as the pages are handed it: the four ideas, the run, what its
    log tells of each step, and the manual's techniques. No text of it is on its way out."""
    run = run or a_run(log="log.md", log_section=SECTION)
    fields: dict[str, Any] = {
        "ideas": searched(),
        "explorations": (run,),
        "told": {run.run: TOLD},
        "texts": (),
    }
    return replace(some_work(sheet, **(fields | changes)), techniques=TECHNIQUES)


def _gone_on(more: int) -> tuple[Ideas, Exploration, dict[int, str]]:
    numbers = range(5, 5 + more)
    steps = tuple(
        Step(
            n=n,
            start="I-3" if n % 5 == 0 else f"I-{n - 1}" if n % 5 == 1 else "",
            chain=(Link(technique=TURN),),
            made=(f"I-{n}",),
        )
        for n in numbers
    )
    made = {n: _more(n, f"Idea {n}", operators=(f"{TURN} Turn It Over",), frames=()) for n in numbers}
    late = tuple(idea for n, idea in made.items() if n != 6)
    ideas = searched().model_copy(
        update={"ideas": ranked(*searched().ideas, made[6], *late, below=len(late))}
    )
    run = a_run(log="log.md", log_section=SECTION, steps=(*STEPS, *steps))
    return ideas, run, TOLD | {n: f"Turn It Over. → I-{n}." for n in numbers}


def gone_on(more: int = 50, sheet: tuple[Shown, ...] | None = ()) -> Work:
    """The same search gone on for `more` steps after the four, each of which made one idea. Every fifth
    step starts from I-3, the step after it from the idea that one made, and the others from the opening.
    The four ideas and I-6 are candidates; the rest are kept below the line."""
    ideas, run, told = _gone_on(more)
    return searched_work(sheet, run=run, ideas=ideas, told={run.run: told})


def gone_on_disk(project: Project, more: int = 50) -> None:
    """Write that larger search into the made-up project's folder, in the place of the search of four."""
    ideas, run, told = _gone_on(more)
    on_disk(project, run)
    project.store.write_ideas(SET, ideas)
    with (project.folder / "log.md").open("a", encoding="utf-8") as log:
        log.write("".join(f"{n}. **{words}**\n" for n, words in told.items() if n not in TOLD))


def on_disk(project: Project, run: Exploration | None = None) -> Exploration:
    """Write the search into the made-up project's folder: the ideas, the run and, in its log, what each
    step did. The manual goes where the suite looks for the owner's."""
    run = run or a_run(log="log.md", log_section=SECTION)
    project.store.write_ideas(SET, searched())
    with (project.folder / "log.md").open("a", encoding="utf-8") as log:
        log.write(THE_STEPS)
    project.store.write_exploration(SET, run)
    manual = project.root / "docs" / "conceptual_exploration_field_manual.md"
    manual.parent.mkdir(parents=True, exist_ok=True)
    manual.write_text(MANUAL, encoding="utf-8")
    return run


def as_written(run: Exploration) -> str:
    return written(run)


def a_claim_set_with(run: Exploration, **changes: Any) -> ClaimSet:
    """A claim set that holds the four ideas and one run, with nothing else in it."""
    fields: dict[str, Any] = {"id": SET, "ideas": searched(), "explorations": (run,)}
    return ClaimSet(**(fields | changes))
