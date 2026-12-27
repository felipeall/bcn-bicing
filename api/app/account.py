from collections.abc import Awaitable, Callable
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from hmac import digest
from secrets import token_bytes

from app.core.config import settings
from app.upstream import Upstream, UpstreamError


def utc_now() -> datetime:
    return datetime.now(UTC)


class AccessTokens:
    """SMOU's access tokens, kept in memory so that each request need not sign in again.

    They are found by a keyed hash of the email and password. A wrong password therefore finds
    nothing, and the password itself is not kept.
    """

    def __init__(self, now: Callable[[], datetime] = utc_now) -> None:
        self._now = now
        self._secret = token_bytes(32)
        self._tokens: dict[bytes, tuple[str, datetime]] = {}

    def get(self, email: str, password: str) -> str | None:
        token, expires_at = self._tokens.get(self._key(email, password), (None, self._now()))
        return token if self._now() < expires_at else None

    def keep(self, email: str, password: str, token: str, lifetime: timedelta) -> None:
        now = self._now()
        self._tokens = {key: kept for key, kept in self._tokens.items() if now < kept[1]}
        # Stops a little early, so a token does not expire on its way to Bicing.
        lifetime = min(lifetime - timedelta(minutes=1), settings.REUSE_SIGN_IN_FOR)
        if lifetime > timedelta(0):
            self._tokens[self._key(email, password)] = (token, now + lifetime)

    def forget(self, email: str, password: str) -> None:
        self._tokens.pop(self._key(email, password), None)

    def _key(self, email: str, password: str) -> bytes:
        return digest(self._secret, f"{email}\0{password}".encode(), sha256)


class Account:
    """One person's account, for the length of one request."""

    def __init__(self, upstream: Upstream, tokens: AccessTokens, email: str, password: str) -> None:
        self._upstream = upstream
        self._tokens = tokens
        self._login = (email, password)

    async def call[T](self, action: Callable[[str], Awaitable[T]]) -> T:
        """Run an action with an access token, signing in only if there is none to reuse."""
        token = self._tokens.get(*self._login)
        if token:
            try:
                return await action(token)
            except UpstreamError as error:
                if error.status != 401:
                    raise
            # The token ended early. Bicing refused the request, so nothing was carried out and
            # it is safe to send again.
            self._tokens.forget(*self._login)
        token, lifetime = await self._upstream.sign_in(*self._login)
        self._tokens.keep(*self._login, token, lifetime)
        return await action(token)
