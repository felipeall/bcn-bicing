"""Keeps the sessions encrypted in Redis, for the hosted server."""

import os
from contextlib import AbstractAsyncContextManager
from datetime import timedelta

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from redis.asyncio import Redis

from bcn_bicing import Session

# Sessions that nobody uses are deleted after this.
UNUSED_FOR = timedelta(days=30)

# Longer than a refresh can take. After it, a server that stopped halfway blocks nobody.
_LOCK_SECONDS = 60
_WAIT_SECONDS = 30
_NONCE_BYTES = 12


class RedisSessionStore:
    def __init__(self, redis: Redis, encryption_key: bytes) -> None:
        self._redis = redis
        self._cipher = AESGCM(encryption_key)

    async def load(self, person: str) -> Session | None:
        record = await self._redis.getex(_key(person), ex=UNUSED_FOR)
        if not isinstance(record, bytes):
            return None
        try:
            # The person is part of the seal, so a record copied to someone else does not open.
            opened = self._cipher.decrypt(
                record[:_NONCE_BYTES], record[_NONCE_BYTES:], person.encode()
            )
        except InvalidTag:
            # The encryption key has changed, so the person must connect again.
            return None
        return Session.model_validate_json(opened)

    async def save(self, person: str, session: Session) -> None:
        nonce = os.urandom(_NONCE_BYTES)
        sealed = self._cipher.encrypt(nonce, session.model_dump_json().encode(), person.encode())
        await self._redis.set(_key(person), nonce + sealed, ex=UNUSED_FOR)

    async def delete(self, person: str) -> None:
        await self._redis.delete(_key(person))

    def lock(self, person: str) -> AbstractAsyncContextManager[object]:
        return self._redis.lock(
            f"lock:{person}",
            timeout=_LOCK_SECONDS,
            blocking_timeout=_WAIT_SECONDS,
            # The work is done by then, so a lock that ran out must not make it look failed.
            raise_on_release_error=False,
        )


def _key(person: str) -> str:
    return f"session:{person}"
