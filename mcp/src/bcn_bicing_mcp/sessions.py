"""Where each person's SMOU session is kept between requests."""

import asyncio
from collections import defaultdict
from contextlib import AbstractAsyncContextManager
from typing import Protocol

from bcn_bicing import Session


class SessionStore(Protocol):
    """Every method takes the ID that the person has here, which is not their SMOU user ID."""

    async def load(self, person: str) -> Session | None: ...

    async def save(self, person: str, session: Session) -> None: ...

    async def delete(self, person: str) -> None: ...

    def lock(self, person: str) -> AbstractAsyncContextManager[object]:
        """Held around every change, so a refresh cannot bring back a deleted session."""
        ...


class MemorySessionStore:
    """Forgets the sessions when the program ends."""

    def __init__(self, sessions: dict[str, Session] | None = None) -> None:
        self._sessions = dict(sessions or {})
        self._locks: defaultdict[str, asyncio.Lock] = defaultdict(asyncio.Lock)

    async def load(self, person: str) -> Session | None:
        return self._sessions.get(person)

    async def save(self, person: str, session: Session) -> None:
        self._sessions[person] = session

    async def delete(self, person: str) -> None:
        self._sessions.pop(person, None)

    def lock(self, person: str) -> AbstractAsyncContextManager[object]:
        return self._locks[person]
