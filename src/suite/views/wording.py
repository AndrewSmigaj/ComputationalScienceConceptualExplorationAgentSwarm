"""The suite's own forms turned into the words a page says: every date in one form."""

from __future__ import annotations

from datetime import date, datetime

MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def day(one: date) -> str:
    """A day as every page writes it: 30 Dec."""
    return f"{one.day} {MONTHS[one.month - 1]}"


def when(moment: datetime) -> str:
    """A moment as every page writes it: 30 Dec, 22:28. The clock is the one the moment was written in."""
    return f"{day(moment)}, {moment:%H:%M}"
