import asyncio
from types import TracebackType
from typing import Self

from ._core.credentials import Credentials
from ._core.http import DEFAULT_TIMEOUT, AsyncHttp, SyncHttp
from ._stations import routes as _feeds
from ._stations.join import build_stations
from ._stations.models import StationInformation, StationStatus, VehicleType
from .models import Station
from .providers.bicing import AsyncBicing, Bicing
from .providers.gbfs import AsyncGbfs, Gbfs
from .providers.maps import AsyncMaps, Maps
from .providers.smou import AsyncSmou, Smou
from .providers.smou._routes import sign_in as _sign_in
from .providers.website import AsyncWebsite, Website
from .session import Session


class BicingClient:
    """Reads Bicing and SMOU, with one section for each provider.

    ``get_stations`` is all that most people need, and needs no account. To choose the provider
    yourself, use ``gbfs``, ``website``, ``maps``, ``smou`` or ``bicing``: each returns its own
    shape. Every method says what it needs, and raises BicingAuthError without it.

    Every call goes to the provider: nothing is cached, retried or refreshed on its own.
    """

    def __init__(
        self,
        *,
        api_key: str | None = None,
        session: Session | None = None,
        timeout: float = DEFAULT_TIMEOUT,
    ) -> None:
        self._http = SyncHttp(Credentials(api_key, session), timeout=timeout)
        self.gbfs = Gbfs(self._http)
        self.website = Website(self._http)
        self.maps = Maps(self._http)
        self.smou = Smou(self._http)
        self.bicing = Bicing(self._http)

    @property
    def session(self) -> Session | None:
        """The session in use, which can be saved and passed to another client."""
        return self._http.credentials.session

    def sign_in(self, email: str, password: str) -> Session:
        """Sign in to SMOU, and use the new session from now on, for ``smou`` and ``bicing``.

        The email and password are not kept.

        **Needs:** nothing but the email and password.
        """
        session = self._http.send(_sign_in.sign_in(email, password))
        self._http.credentials.session = session
        return session

    def refresh_session(self) -> Session:
        """Replace the session with a new one, without the password.

        **Needs:** a session from an earlier sign-in.
        """
        token = self._http.credentials.refresh_token()
        session = self._http.send(_sign_in.refresh(token))
        self._http.credentials.session = session
        return session

    def get_stations(self) -> list[Station]:
        """Return every listed station, using three requests.

        **Needs:** nothing.
        """
        return build_stations(
            self.get_station_information(), self.get_station_status(), self.get_vehicle_types()
        )

    def get_station_information(self) -> list[StationInformation]:
        """Return one of the three feeds behind ``get_stations``, for ``build_stations``.

        **Needs:** nothing.
        """
        return self._http.send(_feeds.station_information())

    def get_station_status(self) -> list[StationStatus]:
        """Return one of the three feeds behind ``get_stations``, for ``build_stations``.

        **Needs:** nothing.
        """
        return self._http.send(_feeds.station_status())

    def get_vehicle_types(self) -> list[VehicleType]:
        """Return one of the three feeds behind ``get_stations``, for ``build_stations``.

        **Needs:** nothing.
        """
        return self._http.send(_feeds.vehicle_types())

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


class AsyncBicingClient:
    """The asyncio version of :class:`BicingClient`, with the same sections and methods."""

    def __init__(
        self,
        *,
        api_key: str | None = None,
        session: Session | None = None,
        timeout: float = DEFAULT_TIMEOUT,
    ) -> None:
        self._http = AsyncHttp(Credentials(api_key, session), timeout=timeout)
        self.gbfs = AsyncGbfs(self._http)
        self.website = AsyncWebsite(self._http)
        self.maps = AsyncMaps(self._http)
        self.smou = AsyncSmou(self._http)
        self.bicing = AsyncBicing(self._http)

    @property
    def session(self) -> Session | None:
        """The session in use, which can be saved and passed to another client."""
        return self._http.credentials.session

    async def sign_in(self, email: str, password: str) -> Session:
        """Sign in to SMOU, and use the new session from now on, for ``smou`` and ``bicing``.

        The email and password are not kept.

        **Needs:** nothing but the email and password.
        """
        session = await self._http.send(_sign_in.sign_in(email, password))
        self._http.credentials.session = session
        return session

    async def refresh_session(self) -> Session:
        """Replace the session with a new one, without the password.

        **Needs:** a session from an earlier sign-in.
        """
        token = self._http.credentials.refresh_token()
        session = await self._http.send(_sign_in.refresh(token))
        self._http.credentials.session = session
        return session

    async def get_stations(self) -> list[Station]:
        """Return every listed station, using three requests made at the same time.

        **Needs:** nothing.
        """
        try:
            async with asyncio.TaskGroup() as group:
                information = group.create_task(self.get_station_information())
                status = group.create_task(self.get_station_status())
                vehicle_types = group.create_task(self.get_vehicle_types())
        except ExceptionGroup as errors:
            # Callers should see the same errors as with the sync client, not a group.
            raise errors.exceptions[0]  # noqa: B904
        return build_stations(information.result(), status.result(), vehicle_types.result())

    async def get_station_information(self) -> list[StationInformation]:
        """Return one of the three feeds behind ``get_stations``, for ``build_stations``.

        **Needs:** nothing.
        """
        return await self._http.send(_feeds.station_information())

    async def get_station_status(self) -> list[StationStatus]:
        """Return one of the three feeds behind ``get_stations``, for ``build_stations``.

        **Needs:** nothing.
        """
        return await self._http.send(_feeds.station_status())

    async def get_vehicle_types(self) -> list[VehicleType]:
        """Return one of the three feeds behind ``get_stations``, for ``build_stations``.

        **Needs:** nothing.
        """
        return await self._http.send(_feeds.vehicle_types())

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
