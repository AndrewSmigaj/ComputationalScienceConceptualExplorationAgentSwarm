"""Guards: a forecast. Our numbers are worked out from formulas; a model's agree only within the band."""

from __future__ import annotations

from typing import Any

import pytest
from pydantic import ValidationError

from suite.domain.forecasts import Forecast, Quantity, differences

GEARS = Quantity(name="gears", ours="2^3 + 1", within=0.0)
RATIO = Quantity(name="ratio", ours="ln(5)/ln(1.5)", within=0.0005)
ASKED = Forecast(question="How many gears, and at what ratio?", quantities=(GEARS, RATIO))


def test_our_value_is_worked_out_from_its_formula() -> None:
    assert GEARS.value == 9
    assert RATIO.value == pytest.approx(3.96936, abs=1e-5)


def test_numbers_within_the_band_agree_and_the_others_are_named() -> None:
    assert differences(ASKED, (9, 3.9694)) == ()
    assert differences(ASKED, (9, 3.9690)) == ()
    assert differences(ASKED, (9.001, 3.9694)) == ("gears: it gave 9.001, and ours is 9 (2^3 + 1)",)
    assert differences(ASKED, (8, 3.97)) == (
        "gears: it gave 8, and ours is 9 (2^3 + 1)",
        "ratio: it gave 3.97, and ours is 3.96936 (ln(5)/ln(1.5))",
    )


def test_too_few_or_too_many_numbers_are_a_difference_not_a_guess_at_which_is_which() -> None:
    assert differences(ASKED, (9,)) == ("it gave 1 number(s) where 2 were asked for",)
    assert differences(ASKED, (9, 3.9694, 1)) == ("it gave 3 number(s) where 2 were asked for",)


@pytest.mark.parametrize(
    ("changes", "why"),
    [
        ({"ours": "nine"}, "our value for 'gears' cannot be worked out"),
        ({"ours": "1/0"}, "our value for 'gears' cannot be worked out"),
        ({"within": -0.1}, "is not negative"),
        ({"name": ""}, "a quantity has a name"),
    ],
)
def test_a_quantity_that_cannot_be_compared_is_refused(changes: dict[str, Any], why: str) -> None:
    with pytest.raises(ValidationError, match=why):
        Quantity(**({"name": "gears", "ours": "9", "within": 0.0} | changes))


@pytest.mark.parametrize(
    "fields",
    [
        {"question": "", "quantities": (GEARS,)},
        {"question": "How many?", "quantities": ()},
        {"question": "How many?", "quantities": (GEARS, GEARS)},
    ],
)
def test_a_forecast_without_a_question_or_with_nothing_or_one_thing_twice_to_ask_is_refused(
    fields: dict[str, Any],
) -> None:
    with pytest.raises(ValidationError, match="asks for at least one number, each by its own name"):
        Forecast(**fields)
