"""Takes a picture of every sketch with this computer's Edge browser, into ../captures.

Run it from WSL:  python3 docs/design/interface/builder/capture.py [page.html ...]
Each page is pictured twice: once tall, to measure where its content ends, then at that height, so that the
picture holds the whole page and no empty paper below it. Needs Edge on Windows and the Pillow library.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parents[1]
SKETCHES = HERE / "sketches"
CAPTURES = HERE / "captures"
EDGE = "/mnt/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
WIDTH, TALL, LEAST = 1440, 9000, 900
PART = 2400  # a picture taller than this is also cut into parts, so that its words stay readable when it is shown small
SIDE_BAR = 260
PAPER = (245, 243, 238)
# Pages pictured a second time in a state the page's own script fills in (see ../sketches/app.js): an EXAMPLE of
# answers and notes (#demo), or the page in use, with its folds open and a note being written (#used).
STATES = {
    "for-you.html": ("for-you-answered", "#demo"),
    "document.html": ("document-noted", "#demo"),
    "opening.html": ("opening-in-use", "#used"),
    "exploration.html": ("exploration-in-use", "#used"),
    "run.html": ("run-in-use", "#used"),
    "ideas.html": ("ideas-in-use", "#used"),
    "idea.html": ("idea-in-use", "#used"),
    "statement.html": ("statement-in-use", "#used"),
    "feedback.html": ("feedback-in-use", "#used"),
    "text.html": ("text-in-use", "#used"),
}


def windows(path: Path, flag: str) -> str:
    return subprocess.run(["wslpath", flag, str(path)], check=True, capture_output=True, text=True).stdout.strip()


def picture(page: Path, out: Path, height: int, state: str = "") -> None:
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
            "file:///" + windows(page, "-m") + state,
        ],
        check=False,
        capture_output=True,
        timeout=90,
    )
    if not out.exists():
        raise RuntimeError(f"no picture was written for {page.name}")


def content_ends(out: Path) -> int:
    """The row where the page's own content ends, looking right of the side bar."""
    with Image.open(out) as image:
        main = image.convert("RGB").crop((SIDE_BAR, 0, image.width, image.height))
    box = ImageChops.difference(main, Image.new("RGB", main.size, PAPER)).getbbox()
    return box[3] if box else main.height


def parts(out: Path) -> int:
    """Cuts a tall picture into equal parts beside it; returns how many."""
    for old in out.parent.glob(f"{out.stem}.part*.png"):
        old.unlink()
    with Image.open(out) as image:
        if image.height <= PART:
            return 1
        number = -(-image.height // PART)
        step = -(-image.height // number)
        for index in range(number):
            image.crop((0, index * step, image.width, min((index + 1) * step, image.height))).save(out.with_name(f"{out.stem}.part{index + 1}.png"))
    return number


def main(names: list[str]) -> int:
    CAPTURES.mkdir(exist_ok=True)
    pages = [SKETCHES / name for name in names] if names else sorted(page for page in SKETCHES.glob("*.html") if not page.name.startswith("doc-"))
    takes = [(page, page.stem, "") for page in pages] + [(page, *STATES[page.name]) for page in pages if page.name in STATES]
    for page, name, state in takes:
        out = CAPTURES / (name + ".png")
        picture(page, out, TALL, state)
        height = min(max(content_ends(out) + 36, LEAST), TALL)
        picture(page, out, height, state)
        cut = parts(out)
        print(f"{out.name}: {WIDTH} x {height}" + (f", also in {cut} parts" if cut > 1 else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
