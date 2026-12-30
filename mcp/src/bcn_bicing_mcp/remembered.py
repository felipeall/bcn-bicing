"""Remembers people in the browser where they signed in, so the pages do not ask each time."""

import secrets
import time
from datetime import timedelta
from hashlib import sha256

from redis.asyncio import Redis
from starlette.requests import Request
from starlette.responses import Response

REMEMBER_FOR = timedelta(days=30)
# With this prefix, browsers only take the cookie over HTTPS, and only from this very server.
COOKIE = "__Host-remembered"


class RememberedBrowsers:
    """The browser keeps a secret in a cookie, and the database keeps only the secret's hash."""

    def __init__(self, redis: Redis) -> None:
        self._redis = redis

    async def remember(self, person: str, response: Response) -> None:
        secret = secrets.token_urlsafe(32)
        now = time.time()
        async with self._redis.pipeline() as work:
            work.zremrangebyscore(_key(person), 0, now)
            work.zadd(_key(person), {_hash(secret): now + REMEMBER_FOR.total_seconds()})
            work.expire(_key(person), REMEMBER_FOR)
            await work.execute()
        response.set_cookie(
            COOKIE,
            f"{person}.{secret}",
            max_age=int(REMEMBER_FOR.total_seconds()),
            path="/",
            secure=True,
            # The page's script cannot read it, and other websites cannot make a browser send it.
            httponly=True,
            samesite="strict",
        )

    async def person(self, request: Request) -> str | None:
        person, _, secret = request.cookies.get(COOKIE, "").rpartition(".")
        if not person:
            return None
        until = await self._redis.zscore(_key(person), _hash(secret))
        return person if until is not None and until > time.time() else None

    async def forget(self, person: str) -> None:
        """Forgets every browser of this person."""
        await self._redis.delete(_key(person))


def _key(person: str) -> str:
    return f"remembered:{person}"


def _hash(secret: str) -> str:
    return sha256(secret.encode()).hexdigest()
