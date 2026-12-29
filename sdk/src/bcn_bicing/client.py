import asyncio
from datetime import datetime

from . import _gbfs, _smou
from ._http import AsyncHttp, SyncHttp
from .models import Prediction, Station


class BicingClient(SyncHttp):
    """Fetches station data. Needs nothing: no sign-in and no API key.

    Every call goes to Bicing: nothing is cached or retried.
    """

    def get_stations(self) -> list[Station]:
        """Return every listed station, using three requests."""
        return _gbfs.build_stations(
            self.get_station_information(), self.get_station_status(), self.get_vehicle_types()
        )

    def get_station_information(self) -> list[_gbfs.StationInformation]:
        return self._send(_gbfs.STATION_INFORMATION)

    def get_station_status(self) -> list[_gbfs.StationStatus]:
        return self._send(_gbfs.STATION_STATUS)

    def get_vehicle_types(self) -> list[_gbfs.VehicleType]:
        return self._send(_gbfs.VEHICLE_TYPES)

    def get_bike_probabilities(self, at: datetime) -> list[Prediction]:
        """Return SMOU's predicted chance, from 0 to 1, of finding a bike at each station."""
        return self._send(_smou.bike_probabilities(at))

    def get_predicted_bikes(self, at: datetime) -> list[Prediction]:
        """Return SMOU's predicted number of bikes at each station."""
        return self._send(_smou.predicted_bikes(at))


class AsyncBicingClient(AsyncHttp):
    """The asyncio version of :class:`BicingClient`, with the same methods."""

    async def get_stations(self) -> list[Station]:
        """Return every listed station, using three requests made at the same time."""
        try:
            async with asyncio.TaskGroup() as group:
                information = group.create_task(self.get_station_information())
                status = group.create_task(self.get_station_status())
                vehicle_types = group.create_task(self.get_vehicle_types())
        except ExceptionGroup as errors:
            # Callers should see the same errors as with the sync client, not a group.
            raise errors.exceptions[0]  # noqa: B904
        return _gbfs.build_stations(information.result(), status.result(), vehicle_types.result())

    async def get_station_information(self) -> list[_gbfs.StationInformation]:
        return await self._send(_gbfs.STATION_INFORMATION)

    async def get_station_status(self) -> list[_gbfs.StationStatus]:
        return await self._send(_gbfs.STATION_STATUS)

    async def get_vehicle_types(self) -> list[_gbfs.VehicleType]:
        return await self._send(_gbfs.VEHICLE_TYPES)

    async def get_bike_probabilities(self, at: datetime) -> list[Prediction]:
        """Return SMOU's predicted chance, from 0 to 1, of finding a bike at each station."""
        return await self._send(_smou.bike_probabilities(at))

    async def get_predicted_bikes(self, at: datetime) -> list[Prediction]:
        """Return SMOU's predicted number of bikes at each station."""
        return await self._send(_smou.predicted_bikes(at))
