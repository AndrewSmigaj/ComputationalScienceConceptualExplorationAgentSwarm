"""Takes a picture of each built page with this computer's Edge browser, into docs/screens.

    python3 tools/devenv.py run python tools/capture.py [<name> ...] [--small <folder>]

It starts the suite's own program on a free port, pictures the pages and stops the program; nothing is
pressed. Each page is pictured twice: once tall, to find where its content ends, then at that height. With
--small it also writes reduced copies, cut into pieces, that are quick to look through. It runs inside the
suite's environment, because it needs the Pillow library; the browser is the one Windows has.
"""

from __future__ import annotations

import argparse
import os
import signal
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parent.parent
SCREENS = ROOT / "docs" / "screens"
EDGE = "/mnt/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
# Every built page, by the name of its picture. A page that is built gets its row here.
PAGES = {
    "key": "/key",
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


def serve(port: int) -> subprocess.Popen[bytes]:
    """The suite's own program, serving the pages of this project; returns once it answers."""
    program = subprocess.Popen(
        [str(Path(sys.executable).with_name("suite")), "serve", "--port", str(port)],
        env=os.environ | {"SUITE_ROOT": str(ROOT)},
        stdout=subprocess.DEVNULL,
    )
    started = time.monotonic()
    while True:
        if program.poll() is not None:
            raise SystemExit("the program that serves the pages ended at once")
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{port}/key", timeout=10).close()
            return program
        except (ConnectionError, urllib.error.URLError):
            if time.monotonic() - started > READY_WITHIN:
                program.kill()
                raise SystemExit(f"the pages did not answer within {READY_WITHIN:.0f} seconds") from None
            time.sleep(0.2)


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


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Take a picture of each built page into docs/screens.")
    parser.add_argument("names", nargs="*", metavar="name", help=f"all if none: {', '.join(PAGES)}")
    parser.add_argument("--small", type=Path, help="a folder for reduced copies to look through")
    args = parser.parse_args(argv)
    unknown = [name for name in args.names if name not in PAGES]
    if unknown:
        parser.error(f"no page is called {', '.join(unknown)}; there are: {', '.join(PAGES)}")
    SCREENS.mkdir(parents=True, exist_ok=True)
    port = a_free_port()
    program = serve(port)
    try:
        for name in args.names or PAGES:
            address = f"http://localhost:{port}{PAGES[name]}"
            out = SCREENS / f"{name}.png"
            picture(address, out, TALL)
            height = min(max(content_ends(out) + 36, LEAST), TALL)
            picture(address, out, height)
            print(f"{out.relative_to(ROOT)}: {WIDTH} x {height}")
            for copy in small(out, args.small) if args.small else []:
                print(f"  small: {copy}")
    finally:
        program.send_signal(signal.SIGINT)
        program.wait(timeout=20)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
