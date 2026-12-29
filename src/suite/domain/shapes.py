"""What every record shape has in common."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from pydantic import BaseModel, ConfigDict, ValidationError


class Record(BaseModel):
    """A record: it cannot be changed once made, and a field it does not know is an error, not ignored."""

    model_config = ConfigDict(frozen=True, extra="forbid")


class Broken(Exception):
    """A record's text cannot be read as its shape. The message names the file and the place in it."""


def read_as[Shape: Record](shape: type[Shape], text: str, name: str) -> Shape:
    """The record written in `text` (JSON), or `Broken` saying what in the file called `name` is wrong."""
    try:
        return shape.model_validate_json(text)
    except ValidationError as wrong:
        places = []
        for error in wrong.errors():
            where = ".".join(str(part) for part in error["loc"])
            places.append(f"{where}: {error['msg']}" if where else error["msg"])
        raise Broken(f"{name}: " + "; ".join(places)) from None


def written(record: Record) -> str:
    """A record as the text of its file: fields left at their defaults are not written out."""
    return record.model_dump_json(indent=2, exclude_defaults=True) + "\n"


def line(record: Record) -> str:
    """A record as one line of a file that is only ever added to."""
    return record.model_dump_json(exclude_defaults=True) + "\n"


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
