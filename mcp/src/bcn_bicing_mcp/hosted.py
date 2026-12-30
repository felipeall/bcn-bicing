"""The server that people reach over the internet, where everyone signs in."""

from cryptography.hazmat.primitives.hashes import SHA256
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from fastmcp.exceptions import ToolError
from fastmcp.server.auth.providers.workos import AuthKitProvider
from pydantic import BaseModel, Field, ValidationError
from redis.asyncio import Redis
from redis.exceptions import RedisError
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from bcn_bicing import BicingAuthError, BicingError, Session

from . import connect_page
from .accounts import Accounts
from .config import HostedSettings
from .failures import NO_DATABASE
from .login import AllowedPerson
from .page_login import LoginError, PageLogin
from .redis_sessions import RedisSessionStore
from .server import create_server

_MAX_SESSION_BYTES = 20_000

HOW_TO_CONNECT = (
    "They can do it at {}/connect, on any device. Give them this link. "
    "Never ask for their SMOU password."
)


LOGIN_DOWN = "The login service did not accept the sign-in. Please sign in again."


class _LoginAnswer(BaseModel):
    """What the page got from the login service, and its own secret."""

    code: str = Field(min_length=1, max_length=2000)
    verifier: str = Field(min_length=43, max_length=128)


def create_app(settings: HostedSettings, *, redis: Redis | None = None) -> Starlette:
    redis = redis or Redis.from_url(
        settings.REDIS_URL.get_secret_value(), socket_timeout=5, socket_connect_timeout=5
    )
    store = RedisSessionStore(redis, _derived_key(settings, "sessions"))
    public = str(settings.PUBLIC_URL).rstrip("/")
    accounts = Accounts(
        store, api_key=settings.api_key(), how_to_connect=HOW_TO_CONNECT.format(public)
    )
    login = PageLogin(redis, authkit=str(settings.AUTHKIT_URL).rstrip("/"), public=public)
    person = AllowedPerson(settings.ALLOWED_USERS)
    server = create_server(
        accounts,
        person=person,
        account_tools=settings.ACCOUNT_TOOLS,
        # It only accepts tokens that were issued for PUBLIC_URL/mcp.
        auth=AuthKitProvider(authkit_domain=settings.AUTHKIT_URL, base_url=settings.PUBLIC_URL),
        confirmation_key=_derived_key(settings, "confirmations"),
    )

    @server.custom_route("/session", methods=["GET", "PUT", "DELETE"])
    async def session(request: Request) -> Response:
        """Where the page and the commands send and delete a person's SMOU session.

        GET only says whether there is one, so people learn that they may not use the server
        before they type a password.
        """
        try:
            who = person()
        except ToolError as error:
            return _problem(403 if request.user.is_authenticated else 401, str(error))
        try:
            if request.method == "DELETE":
                await accounts.disconnect(who)
                return Response(status_code=204)
            if request.method in ("GET", "HEAD"):
                return JSONResponse({"connected": await accounts.is_connected(who)})
            if not settings.ACCOUNT_TOOLS:
                return _problem(403, "The account tools are turned off.")
            body = await _body(request)
            if body is None:
                return _problem(413, "This is too large to be a session.")
            await accounts.connect(who, Session.model_validate_json(body))
        except ValidationError:
            return _problem(422, "This is not a session.")
        except BicingAuthError:
            return _problem(400, "SMOU did not accept the session.")
        except BicingError:
            return _problem(502, "SMOU is not answering properly. Try again later.")
        except RedisError:
            return _problem(503, NO_DATABASE)
        return Response(status_code=204)

    @server.custom_route("/connect", methods=["GET"])
    async def show_page(_: Request) -> Response:
        try:
            settings_for_login = await login.settings()
        except LoginError:
            return _problem(502, LOGIN_DOWN)
        except RedisError:
            return _problem(503, NO_DATABASE)
        return connect_page.page(
            server=settings.PUBLIC_URL.host or "",
            script="/connect/connect.js",
            session="/session",
            login=settings_for_login,
        )

    @server.custom_route("/connect/connect.js", methods=["GET"])
    async def script(_: Request) -> Response:
        return connect_page.script()

    @server.custom_route("/connect/token", methods=["POST"])
    async def token(request: Request) -> Response:
        """Gives the page its token. The session route checks who it belongs to."""
        try:
            answer = _LoginAnswer.model_validate_json(await _body(request) or b"")
            found = await login.token(answer.code, answer.verifier)
        except ValidationError:
            return _problem(422, "This is not an answer from the login service.")
        except LoginError:
            return _problem(502, LOGIN_DOWN)
        except RedisError:
            return _problem(503, NO_DATABASE)
        return JSONResponse({"access_token": found}, headers={"Cache-Control": "no-store"})

    return server.http_app(
        # Each request may reach another copy of the server, so none is kept in memory.
        stateless_http=True,
        json_response=True,
        host_origin_protection=True,
        allowed_hosts=[settings.PUBLIC_URL.host or ""],
    )


async def _body(request: Request) -> bytes | None:
    """The request's body, or None if it is too large for anything we take."""
    body = b""
    async for part in request.stream():
        body += part
        if len(body) > _MAX_SESSION_BYTES:
            return None
    return body


def _derived_key(settings: HostedSettings, purpose: str) -> bytes:
    """One secret to look after, and a different key for each use of it."""
    kdf = HKDF(algorithm=SHA256(), length=32, salt=None, info=f"bcn-bicing-mcp {purpose}".encode())
    return kdf.derive(settings.encryption_key())


def _problem(status: int, message: str) -> Response:
    return JSONResponse({"error": message}, status_code=status)
