"""The suite's own forms turned into the words a page says: every date in one form, a record's entry
without its marks, and a long entry as its first sentence with the rest behind it."""

from __future__ import annotations

import re
from datetime import date, datetime

MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def day(one: date) -> str:
    """A day as every page writes it: 30 Dec."""
    return f"{one.day} {MONTHS[one.month - 1]}"


def when(moment: datetime) -> str:
    """A moment as every page writes it: 30 Dec, 22:28. The clock is the one the moment was written in."""
    return f"{day(moment)}, {moment:%H:%M}"


def count(number: int) -> str:
    """A count as every page writes it: 1,997."""
    return f"{number:,}"


def plain(entry: str) -> str:
    """A record's entry as running words: without the marks its file sets round a name, on one line."""
    return " ".join(entry.replace("**", "").replace("`", "").split())


def first_and_rest(entry: str) -> tuple[str, str]:
    """A record's entry as its first sentence, whole, and what follows it. A full stop after a capital or
    a digit ends no sentence: it stands in a name or a number."""
    parts = re.split(r"(?<=[^A-Z0-9])\. ", plain(entry), maxsplit=1)
    return parts[0].rstrip(".") + ".", parts[1] if len(parts) > 1 else ""
