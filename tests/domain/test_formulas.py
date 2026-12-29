"""Guards: the formula reader. It works out arithmetic and a few named functions, and refuses all else."""

from __future__ import annotations

import math

import pytest

from suite.domain.formulas import DEEPEST, LONGEST, Unreadable, value_of


@pytest.mark.parametrize(
    ("formula", "value"),
    [
        ("7", 7.0),
        (" 3/2 ", 1.5),
        ("1 + 3/5", 1.6),
        ("2 - 3 - 4", -5.0),  # from the left
        ("8/4/2", 1.0),
        ("(1 + 2)*3", 9.0),
        ("3^9", 19683.0),
        ("2^3^2", 512.0),  # a power of a power is read from the right
        ("-2^2", -4.0),  # the power binds before the sign
        ("2^-1", 0.5),
        ("ln(5)/ln(1.5)", math.log(5) / math.log(1.5)),
        ("1/log2(sqrt(5) - 1)", 1 / math.log2(math.sqrt(5) - 1)),
    ],
)
def test_a_formula_comes_to_its_value(formula: str, value: float) -> None:
    assert value_of(formula) == pytest.approx(value, rel=1e-12)


@pytest.mark.parametrize(
    ("formula", "why"),
    [
        ("", "stops too early"),
        ("1 +", "stops too early"),
        ("(1", "')' is missing"),
        ("1)", "should have ended"),
        ("1 2", "should have ended"),
        ("2**3", "where a number should be"),
        ("ln 5", "'(' is missing"),
        ("1,5", "not part of a formula"),
        ("1e5", "should have ended"),
        ("x", "not a function the reader knows"),
        ("exp(1)", "not a function the reader knows"),
        ("__import__('os').system('true')", "not part of a formula"),
        ("open(1)", "not a function the reader knows"),
        ("[1][0]", "not part of a formula"),
        ("1/0", "cannot be worked out"),
        ("ln(0)", "cannot be worked out"),
        ("(0 - 8)^(1/3)", "cannot be worked out"),
        ("9^9^9^9", "cannot be worked out"),
        ("(" * (DEEPEST + 1) + "1" + ")" * (DEEPEST + 1), "brackets inside each other"),
        ("1+" * LONGEST + "1", "longer than"),
    ],
)
def test_what_is_not_a_short_formula_is_refused(formula: str, why: str) -> None:
    with pytest.raises(Unreadable, match=why.replace("(", r"\(").replace(")", r"\)")):
        value_of(formula)


def test_brackets_may_be_as_deep_as_the_limit() -> None:
    assert value_of("(" * DEEPEST + "1" + ")" * DEEPEST) == 1.0
