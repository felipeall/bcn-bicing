import asyncio
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from app.core.cache import CachedFeed
from app.core.config import settings
from bcn_bicing import AsyncBicingClient, Station, build_stations


def utc_now() -> datetime:
    return datetime.now(UTC)


@dataclass(frozen=True)
class Snapshot:
    """Every listed station, with the time and age of its status data."""

    stations: list[Station]
    fetched_at: datetime
    age: timedelta


class StationService:
    """Joins Bicing's three feeds, caching each one separately."""

    def __init__(self, client: AsyncBicingClient, now: Callable[[], datetime] = utc_now) -> None:
        self._now = now
        self._information = CachedFeed(
            client.gbfs.v3.station_information, fresh_for=settings.INFORMATION_FRESH_FOR, now=now
        )
        self._status = CachedFeed(
            client.gbfs.v3.station_status, fresh_for=settings.STATUS_FRESH_FOR, now=now
        )
        self._vehicle_types = CachedFeed(
            client.gbfs.v3.vehicle_types, fresh_for=settings.INFORMATION_FRESH_FOR, now=now
        )

    async def get_snapshot(self) -> Snapshot:
        information, status, vehicle_types = await asyncio.gather(
            self._information.get(), self._status.get(), self._vehicle_types.get()
        )
        return Snapshot(
            stations=build_stations(information.value, status.value, vehicle_types.value),
            fetched_at=status.at,
            age=self._now() - status.at,
        )
