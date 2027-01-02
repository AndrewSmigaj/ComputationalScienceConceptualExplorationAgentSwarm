"""What the tests of starting the pages share: a port of this computer that another program already has."""

from __future__ import annotations

import socket
from collections.abc import Iterator
from contextlib import contextmanager


@contextmanager
def a_port_in_use() -> Iterator[int]:
    """A port some other program listens on, for as long as the block lasts."""
    with socket.socket() as other:
        other.bind(("127.0.0.1", 0))
        other.listen()
        yield int(other.getsockname()[1])
