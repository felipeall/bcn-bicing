from ...core.client import AsyncProviderClient
from .inputs import BikeType, TripPeriod
from .models import (
    Key,
    Profile,
    Reservation,
    Subscription,
    Trip,
    UnlockResult,
)
from .routes import account, reservations, trips


class AsyncBicingAccountClient(AsyncProviderClient):
    """Bicing's own account routes."""

    async def profile(self) -> Profile:
        """Return the Bicing account, and what it may do right now.

        **Needs:** sign-in and the API key.
        """
        return await self._http.send(account.profile())

    async def trips(self, *, period: TripPeriod = "all", page: int = 1) -> list[Trip]:
        """Return one page of up to 50 trips.

        Page 1 has the newest trips, but each page lists its own trips oldest first. A page past
        the end is empty.

        **Needs:** sign-in and the API key.
        """
        return await self._http.send(trips.trips(period=period, page=page))

    async def open_trips(self) -> list[Trip]:
        """Return the rides in progress.

        A ride that began before this month may be missing: we send what the official app
        sends, which asks for this month's trips.

        **Needs:** sign-in and the API key.
        """
        return await self._http.send(trips.open_trips())

    async def trip(self, trip_id: int) -> Trip:
        """Return one trip.

        Bicing answers an unknown ID with a server error, so it raises BicingUnavailableError.

        **Needs:** sign-in and the API key.
        """
        return await self._http.send(trips.trip(trip_id))

    async def keys(self) -> list[Key]:
        """Return the account's cards and virtual keys. SMOU has them too, without the API key.

        **Needs:** sign-in and the API key.
        """
        return await self._http.send(account.keys())

    async def subscriptions(self) -> list[Subscription]:
        """Return current and past plans. SMOU has them too, without the API key.

        **Needs:** sign-in and the API key.
        """
        return await self._http.send(account.subscriptions())

    async def reservations(self) -> list[Reservation]:
        """Return the current reservations.

        **Needs:** sign-in and the API key.
        """
        return await self._http.send(reservations.reservations())

    async def reserve(self, station_id: str, bike_type: BikeType) -> Reservation:
        """Reserve a bike.

        It cannot be cancelled, and Bicing counts a strike if it is not used in time. Check
        ``accepted`` in the result: a refusal is not raised as an error.

        After **any** error, the bike may still be reserved. Check ``reservations`` before
        trying again.

        **Needs:** sign-in and the API key.
        """
        return await self._http.send(reservations.reserve(station_id, bike_type))

    async def unlock(self, qr_code: str, *, lat: float, lon: float) -> UnlockResult:
        """Ask Bicing to unlock the bike with this QR code, which starts a ride.

        ``lat`` and ``lon`` are where the rider is. To learn whether the bike really unlocked,
        call ``open_trips``, also after any error. Around the end of a month, check ``trips`` too.

        **Needs:** sign-in and the API key.
        """
        return await self._http.send(trips.unlock(qr_code, lat=lat, lon=lon))
