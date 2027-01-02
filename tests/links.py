"""What the tests of links share: every address the pages of a project lead to, each followed once."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from html.parser import HTMLParser
from urllib.parse import parse_qsl, urlsplit


class _Page(HTMLParser):
    """The links of a page and the places on it a link can lead to."""

    def __init__(self, page: str) -> None:
        super().__init__(convert_charrefs=True)
        self.links: list[str] = []
        self.places: set[str] = set()
        self.feed(page)
        self.close()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        held = {name: value or "" for name, value in attrs}
        if "id" in held:
            self.places.add(held["id"])
        if tag == "a" and "href" in held:
            self.links.append(held["href"])


@dataclass(frozen=True)
class Followed:
    """What following every link found: the addresses read, and the links that lead nowhere."""

    read: tuple[str, ...]
    dead: tuple[str, ...]  # "<page> -> <link>: <what the program answered>"
    lost: tuple[str, ...]  # "<page> -> <link>": the page is there, the place on it is not
    outside: tuple[str, ...]  # "<page> -> <link>": a link that leaves this computer


def _kind(address: str) -> tuple[str, tuple[str, ...]]:
    """What stands for an address when deciding whether it was read already: its path and the names of what
    it asks for. A page that builds its links from what is chosen has no end of addresses; one of each
    kind is read."""
    split = urlsplit(address)
    return split.path, tuple(sorted({name for name, _ in parse_qsl(split.query, keep_blank_values=True)}))


def followed(get: Callable[[str], tuple[int, str]], start: str = "/") -> Followed:
    """Read the page at `start` and every page its links lead to, and theirs. `get` answers an address
    with the program's status and the page."""
    pages: dict[tuple[str, tuple[str, ...]], _Page | int] = {}
    read, waiting = [], [start]
    found: list[tuple[str, str]] = []
    outside = []
    while waiting:
        address = waiting.pop()
        kind = _kind(address)
        if kind in pages:
            continue
        status, text = get(address)
        read.append(address)
        if status != 200:
            pages[kind] = status
            continue
        page = pages[kind] = _Page(text)
        for link in page.links:
            split = urlsplit(link)
            if split.scheme or split.netloc:
                outside.append(f"{address} -> {link}")
                continue
            # A link with no path leads to a place on the page it is on.
            target = split._replace(path=split.path or urlsplit(address).path, fragment="").geturl()
            found.append((address, link))
            waiting.append(target)
    dead, lost = [], []
    for address, link in found:
        split = urlsplit(link)
        target = split._replace(path=split.path or urlsplit(address).path, fragment="").geturl()
        led_to = pages[_kind(target)]
        if isinstance(led_to, int):
            dead.append(f"{address} -> {link}: {led_to}")
        elif split.fragment and split.fragment not in led_to.places:
            lost.append(f"{address} -> {link}")
    return Followed(tuple(read), tuple(dead), tuple(lost), tuple(outside))
