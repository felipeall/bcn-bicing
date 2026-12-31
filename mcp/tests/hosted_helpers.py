"""The hosted server, with a made-up login service and database. Nothing leaves this computer."""

import asyncio
import base64
import json
import re
import time
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from typing import Any
from urllib.parse import parse_qs

import httpx2
import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from fakeredis import FakeAsyncRedis, FakeServer
from fastmcp import Client
from fastmcp.client.transports import StreamableHttpTransport
from fastmcp.utilities.asgi_transport import run_asgi_lifespan
from mcp_helpers import make_session
from pydantic import AnyHttpUrl, SecretStr
from starlette.applications import Starlette

from bcn_bicing import Session
from bcn_bicing_mcp.config import HostedSettings
from bcn_bicing_mcp.hosted import create_app

PUBLIC = "https://mcp.example.com"
AUTHKIT = "https://login.example.com"
SIGNING_KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
KEY_ID = "key-1"


def make_token(person: str = "alice", *, key: Any = SIGNING_KEY, **changes: Any) -> str:
    """A token like the login service's. A claim changed to None is left out."""
    now = int(time.time())
    claims = {
        "iss": AUTHKIT,
        "aud": f"{PUBLIC}/mcp",
        "sub": person,
        # Everyone who uses the same app has the same one.
        "client_id": "https://app.example.com/client.json",
        "iat": now,
        "exp": now + 300,
    } | changes
    claims = {name: value for name, value in claims.items() if value is not None}
    return jwt.encode(claims, key, algorithm="RS256", headers={"kid": KEY_ID})


def page_token(person: str = "alice", **changes: Any) -> str:
    """A token that the server's own page got. The login service gives its app this ID."""
    return make_token(person, client_id="c1", **changes)


class LoginService:
    """Stands in for WorkOS AuthKit. Whoever opens its page is signed in as ``person``."""

    def __init__(self) -> None:
        self.person = "alice"
        self.resources: list[str] = []
        self.registered: list[dict[str, Any]] = []

    async def handle(self, request: httpx2.Request) -> httpx2.Response:
        path = request.url.path
        if path == "/.well-known/oauth-authorization-server":
            return httpx2.Response(
                200,
                json={
                    "issuer": AUTHKIT,
                    "authorization_endpoint": f"{AUTHKIT}/oauth2/authorize",
                    "token_endpoint": f"{AUTHKIT}/oauth2/token",
                    "registration_endpoint": f"{AUTHKIT}/oauth2/register",
                    "response_types_supported": ["code"],
                    "grant_types_supported": ["authorization_code", "refresh_token"],
                    "code_challenge_methods_supported": ["S256"],
                    "token_endpoint_auth_methods_supported": ["none"],
                    "authorization_response_iss_parameter_supported": True,
                },
            )
        if path == "/oauth2/jwks":
            public = json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(SIGNING_KEY.public_key()))
            return httpx2.Response(200, json={"keys": [public | {"kid": KEY_ID, "alg": "RS256"}]})
        if path == "/oauth2/register":
            app = json.loads(request.content)
            self.registered.append(app)
            return httpx2.Response(201, json=app | {"client_id": "c1"})
        if path == "/oauth2/token":
            form = {k: v[0] for k, v in parse_qs(request.content.decode()).items()}
            token = make_token(form["code"], aud=form["resource"], client_id="c1")
            self.resources.append(form["resource"])
            return httpx2.Response(
                200, json={"access_token": token, "token_type": "Bearer", "expires_in": 300}
            )
        return httpx2.Response(404)


def page_config(page: httpx2.Response) -> dict[str, Any]:
    """What the page's script reads."""
    found = re.search(r'<script id="config" type="application/json">(.*?)</script>', page.text)
    assert found
    config: dict[str, Any] = json.loads(found[1])
    return config


class Hosted:
    def __init__(self, monkeypatch: pytest.MonkeyPatch) -> None:
        self.login = LoginService()
        self.database = FakeServer()
        self.settings: dict[str, Any] = {"ALLOWED_USERS": "alice, bob"}
        self.app: Starlette | None = None
        original = httpx2.AsyncHTTPTransport.handle_async_request

        async def handle(transport: Any, request: httpx2.Request) -> httpx2.Response:
            if request.url.host == "login.example.com":
                await request.aread()
                return await self.login.handle(request)
            if request.url.host == "mcp.example.com":
                assert self.app
                return await httpx2.ASGITransport(self.app).handle_async_request(request)
            assert request.url.host == "127.0.0.1", request.url
            return await original(transport, request)

        monkeypatch.setattr(httpx2.AsyncHTTPTransport, "handle_async_request", handle)

    def redis(self) -> FakeAsyncRedis:
        return FakeAsyncRedis(server=self.database)

    @asynccontextmanager
    async def running(self, **changes: Any) -> AsyncIterator[None]:
        """Starts a fresh copy of the server. The database stays as it was."""
        settings: dict[str, Any] = {
            "PUBLIC_URL": AnyHttpUrl(PUBLIC),
            "AUTHKIT_URL": AnyHttpUrl(AUTHKIT),
            "REDIS_URL": SecretStr("redis://unused"),
            "ENCRYPTION_KEY": SecretStr(base64.b64encode(b"k" * 32).decode()),
            "BICING_API_KEY": SecretStr("test-api-key"),
        }
        app = create_app(HostedSettings(**(settings | self.settings | changes)), redis=self.redis())
        async with run_asgi_lifespan(app):
            before, self.app = self.app, app
            try:
                yield
            finally:
                self.app = before

    def run(self, work: Callable[[], Awaitable[Any]], **changes: Any) -> Any:
        async def run() -> Any:
            async with self.running(**changes):
                return await work()

        return asyncio.run(run())


def client(token: str, **options: Any) -> Client[Any]:
    headers = {"Authorization": f"Bearer {token}"}
    return Client(StreamableHttpTransport(f"{PUBLIC}/mcp", headers=headers), **options)


async def use(token: str, tool: str, arguments: Any = None, **options: Any) -> tuple[bool, str]:
    async with client(token, **options) as app:
        result = await app.call_tool(tool, arguments or {}, raise_on_error=False)
    return bool(result.is_error), "\n".join(getattr(c, "text", "") for c in result.content)


async def connect(token: str | None, session: Session | None = None) -> httpx2.Response:
    """What the page does once the person has signed in to SMOU."""
    # Opening a page registers the pages with the login service.
    await send("GET", None, "/connect")
    return await send("PUT", token, content=(session or make_session()).model_dump_json())


async def send(
    method: str, token: str | None, path: str = "/session", **options: Any
) -> httpx2.Response:
    headers = options.pop("headers", {}) | ({"Authorization": f"Bearer {token}"} if token else {})
    async with httpx2.AsyncClient() as http:
        return await http.request(method, f"{PUBLIC}{path}", headers=headers, **options)
