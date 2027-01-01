"""Guards: what an opening is called. A title is needed; the short form falls back to it."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from suite.domain.openings import Opening


def test_the_short_form_is_the_title_where_none_is_given() -> None:
    assert Opening(version=1, title="How many gears has a widget?").brief == "How many gears has a widget?"
    assert Opening(version=1, title="How many gears has a widget?", short="Gears").brief == "Gears"


@pytest.mark.parametrize(
    "held", [{"version": 1}, {"version": 1, "title": ""}, {"version": 2, "title": "Gears"}]
)
def test_an_opening_without_a_title_or_of_another_version_is_refused(held: dict[str, object]) -> None:
    with pytest.raises(ValidationError):
        Opening.model_validate(held)
