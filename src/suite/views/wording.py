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


def capital(words: str) -> str:
    """Words with their first letter a capital, the rest as written."""
    return words[:1].upper() + words[1:]


def n_of(number: int, one: str) -> str:
    """A number of things as every page writes it: 1 step, 3 steps."""
    return f"{count(number)} {one}" if number == 1 else f"{count(number)} {one}s"


def took(seconds: float) -> str:
    """How long something ran, as every page writes it: 4 s, 44 min, 1 h 12 min."""
    whole = round(seconds)
    if whole < 60:
        return f"{max(whole, 1)} s" if seconds > 0 else "0 s"
    minutes = round(seconds / 60)
    if minutes < 60:
        return f"{minutes} min"
    return f"{minutes // 60} h {minutes % 60} min" if minutes % 60 else f"{minutes // 60} h"


def plain(entry: str) -> str:
    """A record's entry as running words: without the marks its file sets round a name, on one line."""
    return " ".join(entry.replace("**", "").replace("`", "").split())


def first_and_rest(entry: str) -> tuple[str, str]:
    """A record's entry as its first sentence, whole, and what follows it. A full stop after a capital or
    a digit ends no sentence: it stands in a name or a number."""
    parts = re.split(r"(?<=[^A-Z0-9])\. ", plain(entry), maxsplit=1)
    return parts[0].rstrip(".") + ".", parts[1] if len(parts) > 1 else ""
