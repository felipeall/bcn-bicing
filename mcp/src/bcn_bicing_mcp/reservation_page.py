"""Where a person confirms a reservation when the assistant's app cannot ask them."""

import secrets

from pydantic import BaseModel
from redis.asyncio import Redis

from .accounts import Accounts
from .models import ReservationResult
from .reserving import CONFIRMATION_SECONDS, BikeType, question_for, send_once


class Asked(BaseModel):
    station_id: str
    bike_type: BikeType
    question: str


class ReservationLinks:
    def __init__(self, redis: Redis, accounts: Accounts, *, public: str) -> None:
        self._redis = redis
        self._accounts = accounts
        self._public = public

    async def make(self, person: str, station_id: str, bike_type: BikeType, question: str) -> str:
        link = secrets.token_urlsafe(16)
        asked = Asked(station_id=station_id, bike_type=bike_type, question=question)
        await self._redis.set(_key(person, link), asked.model_dump_json(), ex=CONFIRMATION_SECONDS)
        return f"{self._public}/reserve?id={link}"

    async def question(self, person: str, link: str) -> str | None:
        """What this person was asked, or None if the link is used, too old or someone else's."""
        found = await self._redis.get(_key(person, link))
        return Asked.model_validate_json(found).question if found else None

    async def decline(self, person: str, link: str) -> None:
        await self._redis.delete(_key(person, link))

    async def confirm(self, person: str, link: str) -> str | None:
        """Reserves, and says what happened. None if the link does not work any more."""
        # Read and deleted in one step, so pressing twice cannot reserve twice.
        found = await self._redis.getdel(_key(person, link))
        if not found:
            return None
        asked = Asked.model_validate_json(found)
        async with self._accounts.client(person) as client:
            if await question_for(client, asked.station_id, asked.bike_type) != asked.question:
                return "The station changed, so nothing was reserved. Ask your assistant again."
            result = await send_once(client, asked.station_id, asked.bike_type)
        return _in_words(result, asked.station_id)


def _in_words(result: ReservationResult, station_id: str) -> str:
    """The result for the person. What the tool returns is written for the assistant."""
    reservation = result.reservation
    if result.outcome == "refused":
        return "Bicing refused, so nothing is reserved."
    if result.outcome != "reserved" or reservation is None:
        return "Bicing's answer was not clear. A bike may be reserved: check the SMOU app."
    if reservation.station_id not in (station_id, None):
        return (
            f"Warning: Bicing answered with station {reservation.station_id}, and not with "
            f"station {station_id}. Check the SMOU app now."
        )
    words = "Reserved."
    if (left := reservation.seconds_left) is not None:
        words += f" You have {left // 60} min {left % 60} s."
    if (strikes := reservation.strikes) is not None:
        words += f" Bicing reports {strikes} strike{'' if strikes == 1 else 's'}."
    return words


def _key(person: str, link: str) -> str:
    # With the person in it, a link does nothing for anybody else.
    return f"reservation:{person}:{link}"
