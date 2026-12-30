"""Shows the connect page from this computer, for the connect command."""

import asyncio
import secrets
import socket
import webbrowser
from collections.abc import Awaitable, Callable

import uvicorn
from pydantic import ValidationError
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse, Response
from starlette.routing import Route

from bcn_bicing import Session

from . import pages

OPEN_FOR = 5 * 60


class Refused(Exception):
    """The session was not taken. The page shows why, and the person can try again."""


async def ask_in_browser(
    server: str, deliver: Callable[[Session], Awaitable[None]], say: Callable[[str], None]
) -> bool:
    """Returns whether a session was delivered before the page closed."""
    # Other programs and websites cannot guess the address.
    path = f"/{secrets.token_urlsafe(32)}"
    done = asyncio.Event()

    async def show(_: Request) -> Response:
        return pages.connect(server=server, scripts=path, session=f"{path}/session")

    async def script(request: Request) -> Response:
        return pages.script(request.path_params["name"]) or Response(status_code=404)

    async def take(request: Request) -> Response:
        try:
            await deliver(Session.model_validate_json(await request.body()))
        except ValidationError:
            return JSONResponse({"error": "SMOU's answer was not a session."}, status_code=422)
        except Refused as error:
            return JSONResponse({"error": str(error)}, status_code=400)
        done.set()
        return Response(status_code=204)

    app = Starlette(
        routes=[
            Route(path, show),
            Route(f"{path}/session", take, methods=["PUT"]),
            Route(f"{path}/{{name}}", script),
        ]
    )
    with socket.create_server(("127.0.0.1", 0)) as listener:
        config = uvicorn.Config(app, log_config=None, access_log=False, timeout_graceful_shutdown=3)
        running = uvicorn.Server(config)
        serving = asyncio.create_task(running.serve(sockets=[listener]))
        address = f"http://127.0.0.1:{listener.getsockname()[1]}{path}"
        say(f"Now sign in to SMOU in your browser. If no page opened, go to {address}")
        waiting = asyncio.create_task(done.wait())
        try:
            await asyncio.to_thread(webbrowser.open, address)
            # Serving ends early when the person presses Ctrl-C.
            await asyncio.wait(
                {waiting, serving}, timeout=OPEN_FOR, return_when=asyncio.FIRST_COMPLETED
            )
        finally:
            waiting.cancel()
            running.should_exit = True
            await serving
    return done.is_set()
