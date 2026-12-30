"""The server that people reach over the internet, where everyone signs in."""

from cryptography.hazmat.primitives.hashes import SHA256
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from fastmcp.exceptions import ToolError
from fastmcp.server.auth.providers.workos import AuthKitProvider
from pydantic import ValidationError
from redis.asyncio import Redis
from redis.exceptions import RedisError
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from bcn_bicing import BicingAuthError, BicingError, Session

from .accounts import Accounts
from .config import HostedSettings
from .login import AllowedPerson
from .redis_sessions import RedisSessionStore
from .server import create_server

_MAX_SESSION_BYTES = 20_000


def create_app(settings: HostedSettings, *, redis: Redis | None = None) -> Starlette:
    redis = redis or Redis.from_url(
        settings.REDIS_URL.get_secret_value(), socket_timeout=5, socket_connect_timeout=5
    )
    store = RedisSessionStore(redis, _derived_key(settings, "sessions"))
    accounts = Accounts(store, api_key=settings.api_key())
    person = AllowedPerson(settings.ALLOWED_USERS)
    server = create_server(
        accounts,
        person=person,
        account_tools=settings.ACCOUNT_TOOLS,
        # It only accepts tokens that were issued for PUBLIC_URL/mcp.
        auth=AuthKitProvider(authkit_domain=settings.AUTHKIT_URL, base_url=settings.PUBLIC_URL),
        confirmation_key=_derived_key(settings, "confirmations"),
    )

    @server.custom_route("/session", methods=["PUT", "DELETE"])
    async def session(request: Request) -> Response:
        """Where the connect and disconnect commands send and delete a person's SMOU session."""
        try:
            who = person()
        except ToolError as error:
            return _problem(403 if request.user.is_authenticated else 401, str(error))
        try:
            if request.method == "DELETE":
                await accounts.disconnect(who)
                return Response(status_code=204)
            if not settings.ACCOUNT_TOOLS:
                return _problem(403, "The account tools are turned off.")
            body = b""
            async for part in request.stream():
                body += part
                if len(body) > _MAX_SESSION_BYTES:
                    return _problem(413, "This is too large to be a session.")
            await accounts.connect(who, Session.model_validate_json(body))
        except ValidationError:
            return _problem(422, "This is not a session.")
        except BicingAuthError:
            return _problem(400, "SMOU did not accept the session.")
        except BicingError:
            return _problem(502, "SMOU is not answering properly. Try again later.")
        except RedisError:
            return _problem(503, "The server's database is not answering. Try again later.")
        return Response(status_code=204)

    return server.http_app(
        # Each request may reach another copy of the server, so none is kept in memory.
        stateless_http=True,
        json_response=True,
        host_origin_protection=True,
        allowed_hosts=[settings.PUBLIC_URL.host or ""],
    )


def _derived_key(settings: HostedSettings, purpose: str) -> bytes:
    """One secret to look after, and a different key for each use of it."""
    kdf = HKDF(algorithm=SHA256(), length=32, salt=None, info=f"bcn-bicing-mcp {purpose}".encode())
    return kdf.derive(settings.encryption_key())


def _problem(status: int, message: str) -> Response:
    return JSONResponse({"error": message}, status_code=status)
