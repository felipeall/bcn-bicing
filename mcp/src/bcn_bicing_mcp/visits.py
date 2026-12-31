"""Lets an assistant know what a person did on the page it sent them to.

An app such as Muse gives the person a link, and hears nothing when they come back. So the pages
say what happens on them, and the assistant waits here for it. It only learns: nothing here can
confirm or connect anything.
"""

import asyncio
import contextlib
import time

from fastmcp.exceptions import ToolError
from redis.asyncio import Redis
from redis.exceptions import RedisError

from .models import PageResult

# How the assistant refers to the page that connects SMOU. A reservation's page has its link's ID.
CONNECT = "connect"
CONNECT_SECONDS = 600
# Shorter than the time that apps give a tool, so the assistant asks again instead.
WAIT_SECONDS = 25.0
# An open page says so every 3 seconds. After this long without it, the person has left.
_LEFT_AFTER = 10
# Reserving takes a few seconds. After this long, its result was lost.
_LOST_AFTER = 60
_KEEP_SECONDS = 1800


class Visits:
    def __init__(self, redis: Redis) -> None:
        self._redis = redis

    async def expect(self, person: str, page: str, seconds: int) -> None:
        """The person is about to get a link to this page."""
        async with self._redis.pipeline() as work:
            work.delete(_key(person, page))
            work.hset(_key(person, page), "until", str(time.time() + seconds))
            work.expire(_key(person, page), _KEEP_SECONDS)
            await work.execute()

    async def still_open(self, person: str, page: str) -> None:
        await self._note(person, page, seen=str(time.time()))

    async def reserving(self, person: str, page: str) -> None:
        """The person confirmed. The result follows."""
        await self._note(person, page, reserving=str(time.time()))

    async def finish(self, person: str, page: str, result: PageResult) -> None:
        # What the person did is done, even if the assistant cannot be told.
        with contextlib.suppress(RedisError):
            await self._note(
                person, page, result=result.model_dump_json(), finished=str(time.time())
            )

    async def wait(self, person: str, page: str) -> PageResult:
        """Returns once something happens, or says ``waiting`` after a while."""
        until = time.monotonic() + WAIT_SECONDS
        while True:
            found = await self._now(person, page)
            if found.outcome != "waiting" or time.monotonic() >= until:
                return found
            await asyncio.sleep(1)

    async def _note(self, person: str, page: str, **fields: str) -> None:
        # People can also open a page that no assistant is waiting for.
        if await self._redis.exists(_key(person, page)):
            async with self._redis.pipeline() as work:
                work.hset(_key(person, page), mapping=dict(fields.items()))
                work.expire(_key(person, page), _KEEP_SECONDS)
                await work.execute()

    async def _now(self, person: str, page: str) -> PageResult:
        found = await self._redis.hgetall(_key(person, page))
        visit = {_text(name): _text(value) for name, value in found.items()}
        if not visit:
            raise ToolError("There is no page with this ID for this user, or it is too old.")
        now = time.time()
        if "result" in visit:
            result = PageResult.model_validate_json(visit["result"])
            if result.reservation and result.reservation.seconds_left is not None:
                # It was right when Bicing answered.
                passed = int(now - float(visit["finished"]))
                left = max(0, result.reservation.seconds_left - passed)
                result.reservation.seconds_left = left
            return result
        if "reserving" in visit:
            if now - float(visit["reserving"]) > _LOST_AFTER:
                return PageResult(
                    outcome="unclear",
                    what_to_do="The user confirmed, but the result was lost. A bike may be "
                    "reserved: check with the reservations tool. Do not reserve again.",
                )
            return _waiting("The user confirmed, and Bicing has not answered yet.")
        connecting = page == CONNECT
        nothing = "SMOU was not connected." if connecting else "Nothing was reserved."
        if now >= float(visit["until"]):
            return PageResult(
                outcome="expired",
                what_to_do=f"The user did not finish in time. {nothing} "
                "Ask whether they still want to.",
            )
        if "seen" not in visit:
            return _waiting("The user has not opened the page yet, or not signed in on it.")
        if now - float(visit["seen"]) > _LEFT_AFTER:
            return PageResult(
                outcome="closed",
                what_to_do=f"The user left the page without finishing. {nothing} Tell them, and "
                "ask whether they still want to. The same link works for "
                f"{int(float(visit['until']) - now)} more seconds: if they open it again, call "
                "wait_for_page again.",
            )
        return _waiting("The user has the page open, and has not finished.")


def _text(value: bytes | str) -> str:
    return value.decode() if isinstance(value, bytes) else value


def _waiting(what: str) -> PageResult:
    return PageResult(
        outcome="waiting",
        what_to_do=f"{what} Call wait_for_page again now, without writing to the user.",
    )


def _key(person: str, page: str) -> str:
    # With the person in it, nobody can ask about somebody else's page.
    return f"visit:{person}:{page}"
