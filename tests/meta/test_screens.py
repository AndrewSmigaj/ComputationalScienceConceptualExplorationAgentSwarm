"""Guards: the pictures of the built pages. Every built page has its row in the capture tool and a picture."""

from __future__ import annotations

from pathlib import Path

import capture
from suite.views import site

ROOT = Path(__file__).resolve().parents[2]


def test_every_built_page_of_the_map_is_pictured() -> None:
    built = {page.path for page in site.PAGES if page.built}
    assert built <= set(capture.PAGES.values())
    missing = [name for name in capture.PAGES if not (capture.SCREENS / f"{name}.png").is_file()]
    assert missing == []
    assert capture.SCREENS == ROOT / "docs" / "screens"
