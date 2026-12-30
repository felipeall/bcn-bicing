"""Signs people in on the hosted pages.

The login service does not let a browser read its answers, so the server asks for the token. The
browser keeps the secret that belongs to the code, so a stolen code is useless on its own.
"""

from datetime import timedelta
from typing import Any, Literal, get_args

import httpx2
from redis.asyncio import Redis

_KEEP_CLIENT = timedelta(days=30)

Page = Literal["connect", "reserve"]
PAGES: tuple[Page, ...] = get_args(Page)


class LoginError(Exception):
    """The login service refused, or did not answer properly."""


class PageLogin:
    def __init__(self, redis: Redis, *, authkit: str, public: str) -> None:
        self._redis = redis
        self._authkit = authkit
        self._public = public
        # The app is registered for this address, so another address needs another one.
        self._client = f"pages:client:{public}"
        self._resource = f"{public}/mcp"

    async def settings(self, page: Page) -> dict[str, str]:
        """What the page needs to send a person to the login service."""
        return {
            "page": page,
            "address": f"{self._authkit}/oauth2/authorize",
            "issuer": self._authkit,
            "client_id": await self._client_id(),
            "redirect_uri": f"{self._public}/{page}",
            "resource": self._resource,
        }

    async def is_pages(self, app: str | None) -> bool:
        """Whether a token issued to this app comes from the pages, and not from an assistant."""
        return app is not None and app == await self._saved_client()

    async def token(self, page: Page, code: str, verifier: str) -> str:
        form = {
            "grant_type": "authorization_code",
            "code": code,
            "code_verifier": verifier,
            "client_id": await self._client_id(),
            "redirect_uri": f"{self._public}/{page}",
            "resource": self._resource,
        }
        return await self._ask("token", "access_token", data=form)

    async def _client_id(self) -> str:
        """The pages are one app for the login service, registered when first needed."""
        if saved := await self._saved_client():
            return saved
        app = {
            "client_name": "Bicing pages",
            "redirect_uris": [f"{self._public}/{page}" for page in PAGES],
            "token_endpoint_auth_method": "none",
            "grant_types": ["authorization_code"],
            "response_types": ["code"],
        }
        client_id = await self._ask("register", "client_id", json=app)
        await self._redis.set(self._client, client_id, ex=_KEEP_CLIENT)
        return client_id

    async def _saved_client(self) -> str | None:
        saved = await self._redis.get(self._client)
        return saved.decode() if isinstance(saved, bytes) else None

    async def _ask(self, route: str, wanted: str, **body: Any) -> str:
        try:
            async with httpx2.AsyncClient(timeout=15) as client:
                answer = await client.post(f"{self._authkit}/oauth2/{route}", **body)
            found = answer.json()[wanted] if answer.is_success else None
        except (httpx2.HTTPError, ValueError, KeyError, TypeError) as error:
            raise LoginError from error
        if not isinstance(found, str):
            raise LoginError
        return found
