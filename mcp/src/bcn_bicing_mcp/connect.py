"""The commands that connect a person's SMOU account to a hosted server, and disconnect it."""

import sys
from getpass import getpass
from urllib.parse import urlsplit

import httpx2
from mcp.client.oauth import BrowserAuth, OAuthError, UserAuth

from bcn_bicing import AsyncBicingClient, BicingAuthError, BicingError, Session

from .local_page import Refused, ask_in_browser


class ConnectError(Refused):
    """Says what went wrong, in words for the person at the keyboard."""


async def connect(server: str, *, terminal: bool = False) -> None:
    """Asks for the SMOU password in the browser, or in the terminal."""
    auth = await _sign_in(server)
    # Someone who may not use the server learns it before typing a password.
    await _send("GET", server, auth)

    async def deliver(session: Session) -> None:
        await _send("PUT", server, auth, session.model_dump_json())

    if terminal:
        _say("Now sign in to SMOU. Your password goes only to SMOU, and is not saved.")
        email, password = input("SMOU email: ").strip(), getpass("SMOU password (hidden): ")
        await deliver(await _smou_session(email, password))
    elif not await ask_in_browser(urlsplit(server).netloc, deliver, _say):
        raise ConnectError("Nobody signed in to SMOU, so nothing was connected.")
    _say("Connected. To undo it, run the same command with disconnect.")


async def disconnect(server: str) -> None:
    await _send("DELETE", server, await _sign_in(server))
    _say("Disconnected. The server no longer has your SMOU session.")


def checked_address(address: str) -> str:
    """The server's address without /mcp. A session must never travel unencrypted."""
    url = urlsplit(address)
    local = url.hostname in ("localhost", "127.0.0.1")
    if not url.hostname or not (url.scheme == "https" or (url.scheme == "http" and local)):
        raise ConnectError("Give the server's address, such as https://example.com/mcp")
    return f"{url.scheme}://{url.netloc}{url.path.rstrip('/').removesuffix('/mcp')}"


async def _sign_in(server: str) -> UserAuth:
    """Signs in as an assistant's app does, so the token is meant for this server only."""
    _say(f"Opening your browser to sign in to {server}")
    auth = BrowserAuth("Bicing connect").for_server(f"{server}/mcp")
    try:
        await auth.authorize()
    except OAuthError as error:
        raise ConnectError(f"Could not sign in to the server: {error}") from error
    return auth


async def _smou_session(email: str, password: str) -> Session:
    async with AsyncBicingClient() as client:
        try:
            return await client.sign_in(email, password)
        except BicingAuthError as error:
            raise ConnectError("SMOU did not accept this email and password.") from error
        except BicingError as error:
            raise ConnectError("SMOU is not answering properly. Try again later.") from error


async def _send(method: str, server: str, auth: UserAuth, body: str | None = None) -> None:
    try:
        # Asked for now, because the token lasts only minutes and the person may have been slow.
        headers = {"Authorization": f"Bearer {await auth.get_access_token()}"}
    except OAuthError as error:
        raise ConnectError("Your sign-in to the server ran out. Run the command again.") from error
    try:
        async with httpx2.AsyncClient(timeout=60) as client:
            answer = await client.request(
                method, f"{server}/session", content=body, headers=headers
            )
    except httpx2.HTTPError as error:
        raise ConnectError("The server is not answering. Try again later.") from error
    if not answer.is_success:
        try:
            reason = str(answer.json()["error"])
        except (ValueError, KeyError, TypeError):
            reason = f"it answered with status {answer.status_code}"
        raise ConnectError(f"The server refused: {reason}")


def _say(message: str) -> None:
    print(message, file=sys.stderr)
