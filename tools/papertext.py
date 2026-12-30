"""Takes the text out of a downloaded PDF, for the kept copy of an opened source.

    python3 -I tools/papertext.py <the PDF> <where the text goes>

A downloaded file is not trusted. It lies in a new folder of its own, and this is started with -I, so that
Python loads nothing from that folder, from the folder it is started in or from the environment. The PDF
reader (PyMuPDF) lives in the system Python's own packages, outside the suite's environment, and -I leaves
those out as well, so their folder is added here by name. The pages are written one after another, each under
a line of its own that gives its number, "===== page 3 =====", so that a passage can be placed; a form feed
would not do, because old papers' text carries that sign where the page has the letters "fi". Prints how
many pages there were and how many characters were written.

The text is other people's work: it stays under data/sources/, which git leaves out.
"""

from __future__ import annotations

import importlib
import site
import sys
from pathlib import Path


def text_of(pdf: Path) -> tuple[int, str]:
    """The number of pages of the PDF and their text, each page under a line that gives its number."""
    sys.path.append(site.getusersitepackages())
    reader = importlib.import_module("fitz")
    with reader.open(pdf) as document:
        pages = [page.get_text() for page in document]
    return len(pages), "".join(f"===== page {n} =====\n{page}\n" for n, page in enumerate(pages, start=1))


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    pdf, out = Path(argv[0]), Path(argv[1])
    if out.exists():
        print(f"{out} is there already; a kept copy is not written over")
        return 2
    pages, text = text_of(pdf)
    out.write_text(text, encoding="utf-8", newline="\n")
    print(f"{pages} pages, {len(text)} characters written to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
