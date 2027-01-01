"""Starting the program that serves the pages. It listens on this computer only."""

from __future__ import annotations

import uvicorn
from starlette.applications import Starlette

HOST = "127.0.0.1"


def origins(port: int) -> tuple[str, str]:
    """The addresses the pages are opened under: this computer, by name and by number."""
    return f"http://localhost:{port}", f"http://{HOST}:{port}"


def serve(app: Starlette, port: int) -> None:
    """Serve until stopped. Nothing outside this computer can reach it: it listens on the loopback only."""
    uvicorn.run(app, host=HOST, port=port, log_level="warning", access_log=False)
