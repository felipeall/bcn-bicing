"""Where the owner's SMOU session is kept between requests."""

import asyncio
from contextlib import AbstractAsyncContextManager
from typing import Protocol

from bcn_bicing import Session


class SessionStore(Protocol):
    async def load(self) -> Session | None: ...

    async def save(self, session: Session) -> None: ...

    def lock(self) -> AbstractAsyncContextManager[object]:
        """Held while refreshing, because a refresh may replace the refresh token."""
        ...


class MemorySessionStore:
    """Forgets the session when the program ends."""

    def __init__(self, session: Session | None = None) -> None:
        self._session = session
        self._lock = asyncio.Lock()

    async def load(self) -> Session | None:
        return self._session

    async def save(self, session: Session) -> None:
        self._session = session

    def lock(self) -> AbstractAsyncContextManager[object]:
        return self._lock
