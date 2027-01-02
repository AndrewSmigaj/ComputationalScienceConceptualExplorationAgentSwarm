"""Takes a picture of each built page with this computer's Edge browser, into docs/screens.

    python3 tools/devenv.py run python tools/capture.py [<name> ...] [--small <folder>]

It starts the suite's own program on a free port, pictures the pages and stops the program. Every picture is
taken over the real records with an empty desk made for the picture, never the owner's own: what they keep
and send there is their own words, and a picture goes into a public repository. So a picture shows a page as
the records make it, with nothing of the owner's on it.

A state that has not happened is pictured from the made-up project of tools/examples.py (the table
EXAMPLES): every such page says at its top that it is an example, and its picture's name begins with
"example-".

A page can also be pictured as it looks once it has been used (the table USED): the steps are made on the
desk made for the picture, which is thrown away with it. Each page is pictured twice: once tall, to find
where its content ends, then at that height. With --small it also writes reduced copies, cut into pieces,
that are quick to look through. It runs inside the suite's environment, because it needs the Pillow library;
the browser is the one Windows has.
"""

from __future__ import annotations

import argparse
import os
import signal
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from collections.abc import Iterator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageChops

import examples
from browser import Browser

ROOT = Path(__file__).resolve().parent.parent
SCREENS = ROOT / "docs" / "screens"
EDGE = "/mnt/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
# Every built page, by the name of its picture. A page that is built gets its row here.
PAGES = {
    "key": "/key",
    "for-you": "/for-you",
    "text": "/openings/475edf736ec8/text",
    "summary": "/openings/475edf736ec8/summary",
    "ideas": "/openings/475edf736ec8/ideas",
    "ideas-map": "/openings/475edf736ec8/ideas?view=map",
    "ideas-attempts": "/openings/475edf736ec8/ideas?view=attempts",
    "idea": "/openings/475edf736ec8/ideas/R-6",
    "statements": "/openings/475edf736ec8/statements",
    "statement": "/openings/475edf736ec8/statements/S1",
    "evidence": "/openings/475edf736ec8/evidence",
    "feedback": "/openings/475edf736ec8/feedback",
    "exploration": "/openings/475edf736ec8/exploration",
    # Reached from an idea's page: the run's log opens at the step that made the idea.
    "exploration-log": "/openings/475edf736ec8/exploration#step-1-6",
    # A step as far as it is built is in the address: a start, a chain of two techniques, one domain.
    "exploration-building": (
        "/openings/475edf736ec8/exploration?start=R-2&technique=CEO-L3-01&technique=CEO-L1-01&domain=biology"
    ),
}


# Every state that has not happened, by the name of its picture: a page of the made-up project.
EXAMPLES = {
    "example-first-day": "/openings/first-day/summary",
    "example-run-going": "/openings/run-going/exploration",
    "example-posted": "/openings/posted/summary",
    "example-posted-text": "/openings/posted/text",
    "example-point-open": "/openings/point-open/statements",
    "example-point-open-summary": "/openings/point-open/summary",
    "example-point-open-text": "/openings/point-open/text",
    "example-check-out-of-date": "/openings/check-out-of-date/evidence",
    "example-check-fails": "/openings/check-fails/evidence",
    "example-check-fails-statements": "/openings/check-fails/statements",
    "example-ideas-hundreds": "/openings/hundreds/ideas",
    "example-exploration-hundreds": "/openings/hundreds/exploration",
}
ADDRESSES = PAGES | EXAMPLES


@dataclass(frozen=True)
class Fill:
    """Words written into a field. `within` names the part of the page the field is in."""

    name: str
    words: str
    within: str = ""


@dataclass(frozen=True)
class Press:
    """A press on the button, the link or the fold that shows `words`."""

    words: str
    within: str = ""


@dataclass(frozen=True)
class Go:
    """Open another page, by the name of its picture."""

    page: str


@dataclass(frozen=True)
class AsClaude:
    """A command of the suite run on the desk made for the picture, as Claude runs it on the real one."""

    args: tuple[str, ...]


@dataclass(frozen=True)
class Used:
    """A built page as it looks once the owner has used the pages: what is done, in order, and the page
    that is pictured at the end."""

    page: str
    steps: tuple[Fill | Press | Go | AsClaude, ...]
    at: str = ""  # the place on the page the picture's address ends with, to show a fold open


S17, BUILT, LINE_7, STEP_2 = "#ask-s17-look", "#ask-built-pages", "tr:has(#line-7)", "#step-2"
# What the owner does before anything is sent. The words written are examples, and say so.
ANSWERED: tuple[Fill | Press | Go | AsClaude, ...] = (
    Go("for-you"),
    Press("Yes, keep them", BUILT),
    Press("Should another model look at statement S17 now?", S17),
    Fill("note", "An example, written for this picture: yes, but tell me what it found in two lines.", S17),
    Press("Yes, one look by Opus 5.5 now", S17),
    Press("Disagree, or add a note", "#decided-just-before"),
    Fill("note", "An example, written for this picture: an hour is fine.", "#decided-just-before"),
    Press("Keep note", "#decided-just-before"),
    Go("text"),
    Press("Note on this line", LINE_7),
    Fill("note", "An example, written for this picture: say what “the usual case” is here.", LINE_7),
    Press("Keep note", LINE_7),
)
# A note left on a step of a statement's proof.
STEP_NOTED: tuple[Fill | Press | Go | AsClaude, ...] = (
    Press("✎ Note", STEP_2),
    Fill("note", "An example, written for this picture: why is one gate enough here?", STEP_2),
    Press("Keep note", STEP_2),
)
# Every pictured state of a page in use, by the name of its picture.
USED = {
    "text-held": Used(
        "text",
        (
            Go("text"),
            Fill(
                "note",
                "An example, written for this picture: is part 4 the usual case or the worst one?",
                "#your-word",
            ),
            Press("Hold it: I have a question first"),
        ),
    ),
    "text-noted": Used("text", ANSWERED),
    "for-you-answered": Used("for-you", ANSWERED),
    "for-you-sent": Used(
        "for-you",
        (
            *ANSWERED,
            Go("for-you"),
            Press("Send to Claude"),
            AsClaude(("desk",)),
            AsClaude(("desk", "--answer", "d-1", "--says", "An example answer: recorded as approved.")),
        ),
    ),
    "statement-noted": Used("statement", (Go("statement"), *STEP_NOTED)),
    "exploration-chosen": Used(
        "exploration-building",
        (
            Go("exploration-building"),
            Press("Add this step", "#build"),
            Go("exploration-building"),
            Press("+", "#collisions"),
        ),
    ),
    "ideas-moved": Used(
        "ideas",
        (Go("ideas"), Press("▼", "#R-4"), Go("ideas"), Press("Bring back", "#R-8")),
    ),
    "idea-stopped": Used(
        "idea",
        (
            Go("idea"),
            Press("Stop it", "#steer"),
            Fill(
                "note",
                "An example, written for this picture: the hub's own note covers it.",
                "details.stopit",
            ),
            Press("Do it", "details.stopit"),
        ),
    ),
    "evidence-asked": Used("evidence", (Go("evidence"), Press("Run all again", "#you-can"))),
    "summary-sent": Used(
        "summary",
        (
            Go("statement"),
            *STEP_NOTED,
            Go("evidence"),
            Press("Run all again", "#you-can"),
            Go("for-you"),
            Press("Send to Claude"),
            AsClaude(("desk",)),
        ),
    ),
}
# The states of the made-up project once its pages have been used, by the name of their pictures.
EXAMPLES_USED = {
    "example-run-paused": Used(
        "example-run-going", (Go("example-run-going"), Press("Pause after this step", "#going"))
    ),
    "example-run-stopped": Used(
        "example-run-going",
        (
            Go("example-run-going"),
            Press("Stop the run", "#going"),
            Fill(
                "note",
                "An example, written for this picture: the last three steps gave nothing new.",
                "#going details.stopit",
            ),
            Press("Do it", "#going details.stopit"),
        ),
    ),
}
WIDTH, TALL, LEAST = 1440, 9000, 900
SIDE_BAR = 260
PAPER = (245, 243, 238)
SMALL_WIDTH, SMALL_PIECE = 840, 3300
READY_WITHIN = 60.0


def windows(path: Path, flag: str) -> str:
    done = subprocess.run(["wslpath", flag, str(path)], check=True, capture_output=True, text=True)
    return done.stdout.strip()


def a_free_port() -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return int(probe.getsockname()[1])


@contextmanager
def serving(env: Mapping[str, str], root: Path = ROOT) -> Iterator[int]:
    """The suite's own program serving the pages of the project at `root` until the block ends; gives its
    port."""
    port = a_free_port()
    program = subprocess.Popen(
        [str(Path(sys.executable).with_name("suite")), "serve", "--port", str(port)],
        env={**env, "SUITE_ROOT": str(root)},
        stdout=subprocess.DEVNULL,
    )
    try:
        started = time.monotonic()
        while True:
            if program.poll() is not None:
                raise SystemExit("the program that serves the pages ended at once")
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{port}/key", timeout=10).close()
                break
            except (ConnectionError, urllib.error.URLError):
                if time.monotonic() - started > READY_WITHIN:
                    raise SystemExit(f"the pages did not answer within {READY_WITHIN:.0f} seconds") from None
                time.sleep(0.2)
        yield port
    finally:
        if program.poll() is None:
            program.send_signal(signal.SIGINT)
            try:
                program.wait(timeout=20)
            except subprocess.TimeoutExpired:
                program.kill()


@contextmanager
def a_desk_of_its_own() -> Iterator[Path]:
    """A folder in the place of the suite's own, with an empty desk: what is pressed for a picture, or by
    a visitor, is kept there and thrown away with it. What the program needs from the real folder is
    linked, not copied."""
    with tempfile.TemporaryDirectory(prefix="suite-desk-") as made:
        home = Path(made)
        examples.a_home(home)
        yield home


@contextmanager
def the_made_up_project() -> Iterator[Path]:
    """The project of states that have not happened, made for the pictures and thrown away with them."""
    with tempfile.TemporaryDirectory(prefix="suite-examples-") as made:
        root = Path(made)
        examples.make(root)
        yield root


def picture(address: str, out: Path, height: int) -> None:
    out.unlink(missing_ok=True)
    subprocess.run(
        [
            EDGE,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--force-device-scale-factor=1",
            f"--window-size={WIDTH},{height}",
            f"--screenshot={windows(out.parent, '-w')}\\{out.name}",
            address,
        ],
        check=False,
        capture_output=True,
        timeout=90,
    )
    if not out.exists():
        raise SystemExit(f"no picture was written for {address}")


def content_ends(out: Path) -> int:
    """The row where the page's own content ends, looking right of the side bar."""
    with Image.open(out) as image:
        main = image.convert("RGB").crop((SIDE_BAR, 0, image.width, image.height))
    box = ImageChops.difference(main, Image.new("RGB", main.size, PAPER)).getbbox()
    return box[3] if box else main.height


def small(out: Path, folder: Path) -> list[Path]:
    """Reduced copies of a picture in `folder`, a tall one cut into pieces first."""
    folder.mkdir(parents=True, exist_ok=True)
    made = []
    with Image.open(out) as image:
        pieces = -(-image.height // SMALL_PIECE)
        step = -(-image.height // pieces)
        for index in range(pieces):
            piece = image.crop((0, index * step, image.width, min((index + 1) * step, image.height)))
            size = (SMALL_WIDTH, round(piece.height * SMALL_WIDTH / piece.width))
            path = folder / f"{out.stem}.{index + 1}.png"
            piece.resize(size, Image.Resampling.LANCZOS).save(path)
            made.append(path)
    return made


def take(name: str, address: str, folder: Path | None) -> None:
    """The picture called `name` of the page at `address`, as tall as its content."""
    out = SCREENS / f"{name}.png"
    picture(address, out, TALL)
    height = min(max(content_ends(out) + 36, LEAST), TALL)
    picture(address, out, height)
    print(f"{out.relative_to(ROOT)}: {WIDTH} x {height}")
    for copy in small(out, folder) if folder else []:
        print(f"  small: {copy}")


def use(
    page: Browser,
    steps: tuple[Fill | Press | Go | AsClaude, ...],
    port: int,
    env: Mapping[str, str],
    root: Path = ROOT,
) -> None:
    """Do each step in order, in the browser or, for Claude's side, with the suite's own command."""
    for step in steps:
        if isinstance(step, Go):
            page.open(f"http://localhost:{port}{ADDRESSES[step.page]}")
        elif isinstance(step, Fill):
            page.fill(step.name, step.words, step.within)
        elif isinstance(step, Press):
            page.press(step.words, step.within)
        else:
            suite = str(Path(sys.executable).with_name("suite"))
            subprocess.run(
                [suite, *step.args], env={**env, "SUITE_ROOT": str(root)}, check=True, capture_output=True
            )


def main(argv: list[str]) -> int:
    names = [*PAGES, *USED, *EXAMPLES, *EXAMPLES_USED]
    parser = argparse.ArgumentParser(description="Take a picture of each built page into docs/screens.")
    parser.add_argument("names", nargs="*", metavar="name", help=f"all if none: {', '.join(names)}")
    parser.add_argument("--small", type=Path, help="a folder for reduced copies to look through")
    args = parser.parse_args(argv)
    unknown = [name for name in args.names if name not in names]
    if unknown:
        parser.error(f"no picture is called {', '.join(unknown)}; there are: {', '.join(names)}")
    wanted = args.names or names
    SCREENS.mkdir(parents=True, exist_ok=True)
    pictured(wanted, PAGES, USED, ROOT, args.small)
    if any(name in EXAMPLES or name in EXAMPLES_USED for name in wanted):
        with the_made_up_project() as root:
            pictured(wanted, EXAMPLES, EXAMPLES_USED, root, args.small)
    return 0


def pictured(
    wanted: list[str], pages: Mapping[str, str], used: Mapping[str, Used], root: Path, folder: Path | None
) -> None:
    """Take those of the wanted pictures that are of the project at `root`: its pages as they stand, then
    each state of it in use, on a desk of its own."""
    as_they_are = [name for name in wanted if name in pages]
    if as_they_are:
        with a_desk_of_its_own() as home, serving({**os.environ, "SUITE_HOME": str(home)}, root) as port:
            for name in as_they_are:
                take(name, f"http://localhost:{port}{pages[name]}", folder)
    for name in (name for name in wanted if name in used):
        state = used[name]
        with a_desk_of_its_own() as home:
            env = {**os.environ, "SUITE_HOME": str(home)}
            with serving(env, root) as port:
                with Browser() as page:
                    use(page, state.steps, port, env, root)
                take(name, f"http://localhost:{port}{ADDRESSES[state.page]}{state.at}", folder)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
