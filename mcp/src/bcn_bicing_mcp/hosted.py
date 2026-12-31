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

from . import pages
from .accounts import Accounts
from .config import HostedSettings
from .failures import NO_DATABASE
from .login import AllowedPerson, app_of_token
from .models import PageResult
from .page_login import LoginError, Page, PageLogin
from .redis_sessions import RedisSessionStore
from .remembered import RememberedBrowsers
from .reservation_page import ReservationLinks
from .reserving import then_wait
from .server import create_server
from .visits import CONNECT, CONNECT_SECONDS, Visits

_MAX_SESSION_BYTES = 20_000

HOW_TO_CONNECT = (
    "They can do it at {}/connect, on any device. Give them this link. "
    "Never ask for their SMOU password."
)
CONNECTED = PageResult(
    outcome="connected",
    what_to_do="SMOU is connected. Go on with what the user asked for.",
)
DISCONNECTED = PageResult(
    outcome="disconnected",
    what_to_do="The user disconnected SMOU, so the server has no session of theirs. "
    "Do not ask them to connect it again unless they need it.",
)
LOGIN_DOWN = "The login service did not accept the sign-in. Please sign in again."
LINK_GONE = (
    "This link does not work any more, or is for someone else. Nothing was reserved by opening it. "
    "Ask your assistant for a new one."
)


class _LoginAnswer(BaseModel):
    """What the page got from the login service, and its own secret."""

    page: Page
    code: str = Field(min_length=1, max_length=2000)
    verifier: str = Field(min_length=43, max_length=128)


def create_app(settings: HostedSettings, *, redis: Redis | None = None) -> Starlette:
    redis = redis or Redis.from_url(
        settings.REDIS_URL.get_secret_value(), socket_timeout=5, socket_connect_timeout=5
    )
    store = RedisSessionStore(redis, _derived_key(settings, "sessions"))
    public = str(settings.PUBLIC_URL).rstrip("/")
    visits = Visits(redis)

    async def how_to_connect(who: str) -> str:
        await visits.expect(who, CONNECT, CONNECT_SECONDS)
        return f"{HOW_TO_CONNECT.format(public)} {then_wait(CONNECT)}"

    accounts = Accounts(store, api_key=settings.api_key(), how_to_connect=how_to_connect)
    login = PageLogin(redis, authkit=str(settings.AUTHKIT_URL).rstrip("/"), public=public)
    links = ReservationLinks(redis, accounts, visits, public=public)
    browsers = RememberedBrowsers(redis)
    person = AllowedPerson(settings.ALLOWED_USERS)
    server = create_server(
        accounts,
        person=person,
        account_tools=settings.ACCOUNT_TOOLS,
        confirm_reservations=settings.CONFIRM_RESERVATIONS,
        # It only accepts tokens that were issued for PUBLIC_URL/mcp.
        auth=AuthKitProvider(authkit_domain=settings.AUTHKIT_URL, base_url=settings.PUBLIC_URL),
        confirmation_key=_derived_key(settings, "confirmations"),
        make_link=links.make,
        wait=visits.wait,
    )

    async def caller(request: Request, *, only_pages: bool = False) -> tuple[str, bool] | Response:
        """Who is calling, and whether they have just signed in on a page. Or the refusal.

        An assistant's app has a token too. With ``only_pages``, it cannot act for the person.
        """
        try:
            if request.user.is_authenticated:
                on_page = await login.is_pages(app_of_token())
                if only_pages and not on_page:
                    return _problem(403, "Only the person can do this, on the server's own page.")
                return person(), on_page
            remembered = await browsers.person(request)
            if remembered is None:
                return _problem(401, "Nobody is signed in to this server.")
            return person.check(remembered), False
        except ToolError as error:
            return _problem(403, str(error))
        except RedisError:
            return _problem(503, NO_DATABASE)

    @server.custom_route("/session", methods=["GET", "PUT", "DELETE"])
    async def session(request: Request) -> Response:
        """Where the page and the commands send and delete a person's SMOU session.

        GET only says whether there is one, so people learn that they may not use the server
        before they type a password.
        """
        found = await caller(request)
        if isinstance(found, Response):
            return found
        who, new_on_page = found
        try:
            if request.method == "DELETE":
                await accounts.disconnect(who)
                await browsers.forget(who)
                await visits.finish(who, CONNECT, DISCONNECTED)
                return Response(status_code=204)
            if request.method in ("GET", "HEAD"):
                response = JSONResponse({"connected": await accounts.is_connected(who)})
                if new_on_page:
                    await browsers.remember(who, response)
                return response
            if not settings.ACCOUNT_TOOLS:
                return _problem(403, "The account tools are turned off.")
            body = await _body(request)
            if body is None:
                return _problem(413, "This is too large to be a session.")
            await accounts.connect(who, Session.model_validate_json(body))
            await visits.finish(who, CONNECT, CONNECTED)
        except ValidationError:
            return _problem(422, "This is not a session.")
        except BicingAuthError:
            return _problem(400, "SMOU did not accept the session.")
        except BicingError:
            return _problem(502, "SMOU is not answering properly. Try again later.")
        except RedisError:
            return _problem(503, NO_DATABASE)
        return Response(status_code=204)

    @server.custom_route("/reservation", methods=["GET", "POST", "DELETE"])
    async def reservation(request: Request) -> Response:
        """Where the page shows, confirms and declines a reservation."""
        link = request.query_params.get("id", "")
        found = await caller(request, only_pages=True)
        if isinstance(found, Response):
            return found
        who, new_on_page = found
        try:
            if not settings.ACCOUNT_TOOLS:
                return _problem(403, "The account tools are turned off.")
            if request.method == "DELETE":
                await links.decline(who, link)
                return Response(status_code=204)
            if request.method == "POST":
                message = await links.confirm(who, link)
                answer = {"message": message}
            else:
                message = await links.question(who, link)
                answer = {"question": message}
            if message is None:
                return _problem(404, LINK_GONE)
            response = JSONResponse(answer, headers={"Cache-Control": "no-store"})
            if new_on_page and request.method != "POST":
                await browsers.remember(who, response)
            return response
        except ToolError as error:
            return _problem(409, str(error))
        except RedisError:
            return _problem(503, NO_DATABASE)

    @server.custom_route("/pages/open", methods=["POST"])
    async def still_open(request: Request) -> Response:
        """An open page says so here, so that an assistant learns when the person leaves."""
        found = await caller(request, only_pages=True)
        if isinstance(found, Response):
            return found
        try:
            await visits.still_open(found[0], request.query_params.get("id", ""))
        except RedisError:
            return _problem(503, NO_DATABASE)
        return Response(status_code=204)

    async def show(page: Page) -> Response:
        try:
            login_settings = await login.settings(page)
        except LoginError:
            return _problem(502, LOGIN_DOWN)
        except RedisError:
            return _problem(503, NO_DATABASE)
        if page == "reserve":
            return pages.reserve(scripts="/pages", login=login_settings)
        return pages.connect(
            server=settings.PUBLIC_URL.host or "",
            scripts="/pages",
            session="/session",
            login=login_settings,
        )

    @server.custom_route("/connect", methods=["GET"])
    async def connect_page(_: Request) -> Response:
        return await show("connect")

    @server.custom_route("/reserve", methods=["GET"])
    async def reserve_page(_: Request) -> Response:
        return await show("reserve")

    @server.custom_route("/pages/token", methods=["POST"])
    async def token(request: Request) -> Response:
        """Gives a page its token. The other routes check who it belongs to."""
        try:
            answer = _LoginAnswer.model_validate_json(await _body(request) or b"")
            found = await login.token(answer.page, answer.code, answer.verifier)
        except ValidationError:
            return _problem(422, "This is not an answer from the login service.")
        except LoginError:
            return _problem(502, LOGIN_DOWN)
        except RedisError:
            return _problem(503, NO_DATABASE)
        return JSONResponse({"access_token": found}, headers={"Cache-Control": "no-store"})

    @server.custom_route("/pages/{name}", methods=["GET"])
    async def script(request: Request) -> Response:
        return pages.script(request.path_params["name"]) or Response(status_code=404)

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
