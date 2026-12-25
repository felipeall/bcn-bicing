import asyncio
from types import TracebackType
from typing import Self

import httpx

from . import _gbfs
from .errors import BicingUnavailableError
from .models import Station

_DEFAULT_TIMEOUT = 10.0


class BicingClient:
    """Fetches live station data. Every call goes to Bicing: nothing is cached or retried."""

    def __init__(self, *, timeout: float = _DEFAULT_TIMEOUT) -> None:
        self._http = httpx.Client(timeout=timeout)

    def get_stations(self) -> list[Station]:
        """Return every listed station, using three requests."""
        return _gbfs.build_stations(
            self.get_station_information(), self.get_station_status(), self.get_vehicle_types()
        )

    def get_station_information(self) -> list[_gbfs.StationInformation]:
        return _gbfs.parse_station_information(self._get(_gbfs.STATION_INFORMATION_URL))

    def get_station_status(self) -> list[_gbfs.StationStatus]:
        return _gbfs.parse_station_status(self._get(_gbfs.STATION_STATUS_URL))

    def get_vehicle_types(self) -> list[_gbfs.VehicleType]:
        return _gbfs.parse_vehicle_types(self._get(_gbfs.VEHICLE_TYPES_URL))

    def close(self) -> None:
        self._http.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self.close()

    def _get(self, url: str) -> bytes:
        try:
            return self._http.get(url).raise_for_status().content
        except httpx.HTTPError as error:
            raise _unavailable(url, error) from error


class AsyncBicingClient:
    """The asyncio version of :class:`BicingClient`, with the same methods."""

    def __init__(self, *, timeout: float = _DEFAULT_TIMEOUT) -> None:
        self._http = httpx.AsyncClient(timeout=timeout)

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
        return _gbfs.parse_station_information(await self._get(_gbfs.STATION_INFORMATION_URL))

    async def get_station_status(self) -> list[_gbfs.StationStatus]:
        return _gbfs.parse_station_status(await self._get(_gbfs.STATION_STATUS_URL))

    async def get_vehicle_types(self) -> list[_gbfs.VehicleType]:
        return _gbfs.parse_vehicle_types(await self._get(_gbfs.VEHICLE_TYPES_URL))

    async def aclose(self) -> None:
        await self._http.aclose()

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        await self.aclose()

    async def _get(self, url: str) -> bytes:
        try:
            return (await self._http.get(url)).raise_for_status().content
        except httpx.HTTPError as error:
            raise _unavailable(url, error) from error


def _unavailable(url: str, error: httpx.HTTPError) -> BicingUnavailableError:
    # Timeouts often have an empty message, so name the error type too.
    return BicingUnavailableError(f"Could not fetch {url}: {type(error).__name__}: {error}")
