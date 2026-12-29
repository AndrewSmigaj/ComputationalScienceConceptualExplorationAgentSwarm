"""What every record shape has in common."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from pydantic import BaseModel, ConfigDict


class Record(BaseModel):
    """A record: it cannot be changed once made, and a field it does not know is an error, not ignored."""

    model_config = ConfigDict(frozen=True, extra="forbid")


def map_strings(value: Any, change: Callable[[str], str]) -> Any:
    """`value` with `change` applied to every string in it, however deep in lists and tables."""
    if isinstance(value, str):
        return change(value)
    if isinstance(value, dict):
        return {
            change(key) if isinstance(key, str) else key: map_strings(item, change)
            for key, item in value.items()
        }
    if isinstance(value, list | tuple):
        return [map_strings(item, change) for item in value]
    return value
