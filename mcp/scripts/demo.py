"""Runs the server with a made-up Bicing, to try reserving without a real account.

Nothing here can reach Bicing or SMOU: every request is answered by the tests' stand-in.
"""

import sys
from pathlib import Path
from time import monotonic
from typing import Any

import httpx

sys.path.insert(0, str(Path(__file__).parents[1] / "tests"))

from mcp_helpers import KEY, ME, Upstream, make_session  # noqa: E402

from bcn_bicing_mcp.accounts import Accounts  # noqa: E402
from bcn_bicing_mcp.server import create_server  # noqa: E402
from bcn_bicing_mcp.sessions import MemorySessionStore  # noqa: E402

upstream = Upstream()
upstream.answers["reservations"] = (200, [])
held: dict[str, Any] = {}


async def handle(_: object, request: httpx.Request) -> httpx.Response:
    if held:
        left = int(held["until"] - monotonic())
        found = [held["reservation"] | {"reservationTtl": left}] if left > 0 else []
        upstream.answers["reservations"] = (200, found)
    answer = await upstream.handle(request)
    if request.method == "POST" and request.url.path.endswith("/reservations"):
        reservation = answer.json()
        held.update(reservation=reservation, until=monotonic() + reservation["reservationTtl"])
    return answer


if __name__ == "__main__":
    httpx.AsyncHTTPTransport.handle_async_request = handle  # type: ignore[method-assign, assignment]
    accounts = Accounts(MemorySessionStore({ME: make_session()}), api_key=KEY)
    create_server(accounts, person=lambda: ME).run(show_banner=False)
