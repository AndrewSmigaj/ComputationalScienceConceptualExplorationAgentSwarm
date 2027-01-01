"""Takes a picture of each built page with this computer's Edge browser, into docs/screens.

    python3 tools/devenv.py run python tools/capture.py [<name> ...] [--small <folder>]

It starts the suite's own program on a free port, pictures the pages and stops the program; on the owner's
own desk nothing is pressed. Each page is pictured twice: once tall, to find where its content ends, then at
that height. With --small it also writes reduced copies, cut into pieces, that are quick to look through.

A page can also be pictured as it looks once it has been used (the table USED): the program is then started
over the real records with an empty desk made for the picture, the presses are made there, and the desk is
thrown away. It runs inside the suite's environment, because it needs the Pillow library; the browser is the
one Windows has.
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

from browser import Browser

ROOT = Path(__file__).resolve().parent.parent
SCREENS = ROOT / "docs" / "screens"
EDGE = "/mnt/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
# Every built page, by the name of its picture. A page that is built gets its row here.
PAGES = {
    "key": "/key",
    "text": "/openings/475edf736ec8/text",
}


@dataclass(frozen=True)
class Used:
    """A built page as it looks once the owner has used it: what is written into its fields, then pressed."""

    page: str
    fills: tuple[tuple[str, str], ...] = ()
    presses: tuple[str, ...] = ()


# Every pictured state of a page in use, by the name of its picture. The words written are examples.
USED = {
    "text-held": Used(
        "text",
        fills=(("note", "An example, written for this picture: is part 4 the usual case or the worst one?"),),
        presses=("Hold it: I have a question first",),
    ),
}
# What the program needs from the suite's own folder to show a text as it really stands.
NEEDED_FROM_HOME = ("private-strings.txt",)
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
def serving(env: Mapping[str, str]) -> Iterator[int]:
    """The suite's own program serving the pages of this project until the block ends; gives its port."""
    port = a_free_port()
    program = subprocess.Popen(
        [str(Path(sys.executable).with_name("suite")), "serve", "--port", str(port)],
        env={**env, "SUITE_ROOT": str(ROOT)},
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
def a_desk_for_the_picture() -> Iterator[Path]:
    """A folder in the place of the suite's own, with an empty desk: what is pressed for a picture is kept
    there and thrown away with it. What the program needs from the real folder is linked, not copied."""
    real = Path(os.environ["SUITE_HOME"])
    with tempfile.TemporaryDirectory(prefix="suite-picture-") as made:
        home = Path(made)
        for name in NEEDED_FROM_HOME:
            if (real / name).exists():
                (home / name).symlink_to(real / name)
        yield home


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


def main(argv: list[str]) -> int:
    names = [*PAGES, *USED]
    parser = argparse.ArgumentParser(description="Take a picture of each built page into docs/screens.")
    parser.add_argument("names", nargs="*", metavar="name", help=f"all if none: {', '.join(names)}")
    parser.add_argument("--small", type=Path, help="a folder for reduced copies to look through")
    args = parser.parse_args(argv)
    unknown = [name for name in args.names if name not in names]
    if unknown:
        parser.error(f"no picture is called {', '.join(unknown)}; there are: {', '.join(names)}")
    wanted = args.names or names
    SCREENS.mkdir(parents=True, exist_ok=True)
    as_they_are = [name for name in wanted if name in PAGES]
    if as_they_are:
        with serving(os.environ) as port:
            for name in as_they_are:
                take(name, f"http://localhost:{port}{PAGES[name]}", args.small)
    for name in (name for name in wanted if name in USED):
        used = USED[name]
        with a_desk_for_the_picture() as home, serving({**os.environ, "SUITE_HOME": str(home)}) as port:
            address = f"http://localhost:{port}{PAGES[used.page]}"
            with Browser() as page:
                page.open(address)
                for field, words in used.fills:
                    page.fill(field, words)
                for words in used.presses:
                    page.press(words)
            take(name, address, args.small)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
