"""A small reader of arithmetic: what a short formula such as ln(5)/ln(1.5) comes to.

It reads numbers, + - * / ^, brackets and the few functions named below, and nothing else. The text is never
run as code: a name that is not in the table is refused."""

from __future__ import annotations

import math
import re
from collections.abc import Callable

# A new function is one line here.
FUNCTIONS: dict[str, Callable[[float], float]] = {"ln": math.log, "log2": math.log2, "sqrt": math.sqrt}
LONGEST = 120  # characters: a formula is short enough to be read at a glance
DEEPEST = 12  # brackets inside brackets

_TOKEN = re.compile(r"\s*(?:(?P<number>\d+(?:\.\d+)?)|(?P<name>[A-Za-z_][A-Za-z0-9_]*)|(?P<sign>[-+*/^()]))")
_END = ""


class Unreadable(ValueError):
    """A formula cannot be read, or cannot be worked out. The message says why."""


def _tokens(formula: str) -> list[str]:
    tokens, at = [], 0
    text = formula.rstrip()
    while at < len(text):
        found = _TOKEN.match(text, at)
        if found is None:
            raise Unreadable(f"'{text[at:].lstrip()[0]}' is not part of a formula")
        tokens.append(found.group(found.lastgroup or "sign"))
        at = found.end()
    return tokens


class _Reader:
    """Reads a formula from left to right, working it out as it goes.

    sum     = product, then any number of: + product, - product
    product = signed, then any number of: * signed, / signed
    signed  = - signed, or power
    power   = atom, or atom ^ signed          so -2^2 is -4, and 2^3^2 is 2^9
    atom    = a number, ( sum ), or name ( sum )
    """

    def __init__(self, formula: str) -> None:
        self.tokens = _tokens(formula)
        self.at = 0
        self.depth = 0

    @property
    def next(self) -> str:
        return self.tokens[self.at] if self.at < len(self.tokens) else _END

    def take(self) -> str:
        token = self.next
        self.at += 1
        return token

    def expect(self, wanted: str) -> None:
        if self.take() != wanted:
            raise Unreadable(f"a '{wanted}' is missing")

    def whole(self) -> float:
        value = self.sum()
        if self.next != _END:
            raise Unreadable(f"'{self.next}' is where the formula should have ended")
        return value

    def sum(self) -> float:
        total = self.product()
        while self.next in ("+", "-"):
            sign = self.take()
            term = self.product()
            total = total + term if sign == "+" else total - term
        return total

    def product(self) -> float:
        total = self.signed()
        while self.next in ("*", "/"):
            sign = self.take()
            factor = self.signed()
            total = total * factor if sign == "*" else total / factor
        return total

    def signed(self) -> float:
        if self.next == "-":
            self.take()
            return -self.signed()
        return self.power()

    def power(self) -> float:
        base = self.atom()
        if self.next != "^":
            return base
        self.take()
        return math.pow(base, self.signed())

    def atom(self) -> float:
        token = self.take()
        if token == "(":
            return self.bracketed()
        if token in FUNCTIONS:
            self.expect("(")
            return FUNCTIONS[token](self.bracketed())
        if token[:1].isdigit():
            return float(token)
        if token == _END:
            raise Unreadable("the formula stops too early")
        if token[:1].isalpha() or token[:1] == "_":
            raise Unreadable(f"'{token}' is not a function the reader knows ({', '.join(sorted(FUNCTIONS))})")
        raise Unreadable(f"'{token}' is where a number should be")

    def bracketed(self) -> float:
        """What stands between a '(' already read and its ')'."""
        self.depth += 1
        if self.depth > DEEPEST:
            raise Unreadable(f"more than {DEEPEST} brackets inside each other")
        value = self.sum()
        self.expect(")")
        self.depth -= 1
        return value


def value_of(formula: str) -> float:
    """What a formula comes to, or `Unreadable`."""
    if len(formula) > LONGEST:
        raise Unreadable(f"longer than {LONGEST} characters")
    try:
        value = _Reader(formula).whole()
    except (ArithmeticError, ValueError) as wrong:
        if isinstance(wrong, Unreadable):
            raise
        raise Unreadable(f"it cannot be worked out ({wrong})") from None
    if not math.isfinite(value):
        raise Unreadable("it does not come to a number")
    return value
