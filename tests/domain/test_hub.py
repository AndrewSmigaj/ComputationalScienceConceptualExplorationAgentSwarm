"""Guards: the hub's state by the looks taken. The last look says how it stands, and since which look."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from suite.domain.hub import Found, Look, LooksFile, Standing, standing
from tests.support import a_look

OFF, ON = Found.OFF, Found.ON


def test_nobody_has_looked() -> None:
    assert standing(()) is None


@pytest.mark.parametrize(
    ("found", "now", "since_hour"),
    [
        ((OFF,), OFF, 1),  # one look
        ((OFF, OFF, OFF), OFF, 1),  # every look found the same: since the first
        ((ON, OFF, OFF), OFF, 2),  # since the first look of the unbroken row
        ((OFF, ON), ON, 2),
        ((OFF, ON, OFF), OFF, 3),  # an earlier row of the same finding does not count
    ],
)
def test_the_last_look_says_how_it_stands_and_since_which_look(
    found: tuple[Found, ...], now: Found, since_hour: int
) -> None:
    looks = tuple(a_look(hour, one) for hour, one in enumerate(found, start=1))
    assert standing(looks) == Standing(found=now, looked=looks[-1].at, since=a_look(since_hour).at)


def test_looks_are_kept_oldest_first() -> None:
    assert LooksFile(version=1, looks=(a_look(7), a_look(8))).looks[-1] == a_look(8)
    for later in (a_look(7), a_look(6)):
        with pytest.raises(ValidationError, match="not later than the one before it"):
            LooksFile(version=1, looks=(a_look(7), later))


def test_a_look_names_its_clock() -> None:
    with pytest.raises(ValidationError):
        Look.model_validate({"at": "2026-12-31T07:09:00", "found": "on"})
    with pytest.raises(ValidationError):
        Look.model_validate({"at": "2026-12-31T07:09:00-08:00", "found": "probably on"})
