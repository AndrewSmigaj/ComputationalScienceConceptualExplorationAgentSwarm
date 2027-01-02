"""Starting the program that serves the pages. It listens on this computer only."""

from __future__ import annotations

import contextlib
import errno
import socket

import uvicorn
from starlette.applications import Starlette

HOST = "127.0.0.1"


class PortTaken(Exception):
    """Another program on this computer already has the port asked for."""

    def __init__(self, port: int) -> None:
        super().__init__(
            f"port {port} is in use by another program on this computer; name a free one with --port"
        )
        self.port = port


def origins(port: int) -> tuple[str, str]:
    """The addresses the pages are opened under: this computer, by name and by number."""
    return f"http://localhost:{port}", f"http://{HOST}:{port}"


def listen(port: int) -> socket.socket:
    """The port, held for the pages from this moment; PortTaken when another program has it.

    It is held before anything is said about where the pages are, so that no address is ever given which
    some other program answers."""
    held = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        # As every server asks: the port can be had again at once after a stop.
        held.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        held.bind((HOST, port))
        held.listen()
    except OSError as error:
        held.close()
        if error.errno == errno.EADDRINUSE:
            raise PortTaken(port) from error
        raise
    return held


def serve(app: Starlette, held: socket.socket) -> None:
    """Serve on the held port until stopped. Nothing outside this computer can reach it: the port is held
    on the loopback only."""
    config = uvicorn.Config(app, log_level="warning", access_log=False)
    # Ctrl-C is how it is stopped: once it has shut down in order, the signal is handed back, and ends here.
    with contextlib.suppress(KeyboardInterrupt):
        uvicorn.Server(config).run(sockets=[held])
