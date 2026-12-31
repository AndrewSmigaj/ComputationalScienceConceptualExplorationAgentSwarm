"""Presses the controls of the sketches in this computer's Edge and says whether each did what it should.

Run it from WSL:  python3 docs/design/interface/builder/selftest.py
It opens three pages with #selftest at the end of their address; the page's own script then presses its controls
(../sketches/app.selftest.js) and writes the result on the page, which is read here. Nothing is kept in the browser.
"""

from __future__ import annotations

import re
import subprocess
import sys

from capture import EDGE, SKETCHES, windows

PAGES = ("for-you.html", "documents.html", "decisions.html", "exploration.html", "domains.html", "text.html", "text-before.html", "statement.html")


def result(page: str) -> str:
    address = "file:///" + windows(SKETCHES / page, "-m") + "#selftest"
    dom = subprocess.run(
        [EDGE, "--headless=new", "--disable-gpu", "--virtual-time-budget=4000", "--dump-dom", address],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=90,
    ).stdout
    found = re.search(r'data-selftest="([^"]*)"', dom)
    return found.group(1) if found else "FAILED: the page gave no result"


def main() -> int:
    results = {page: result(page) for page in PAGES}
    for page, said in results.items():
        print(f"{page}: {said}")
    return 0 if all(said.startswith("passed") for said in results.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
