from pydantic import ConfigDict, TypeAdapter

from . import _pbsc, _smou
from ._http import DEFAULT_TIMEOUT, AsyncHttp, SyncHttp
from .account import (
    BikeType,
    Bookmark,
    Key,
    PaymentCard,
    PaymentStatus,
    PrivateVehicle,
    Profile,
    Reservation,
    RideStats,
    Secret,
    ServicesStatus,
    Session,
    Subscription,
    Ticket,
    Trip,
    TripPeriod,
    UnlockResult,
    User,
)
from .errors import BicingAuthError

_api_key = TypeAdapter(Secret, config=ConfigDict(hide_input_in_errors=True))


def _read_api_key(value: str | None) -> str | None:
    # A key read from a file often ends with a line break.
    return _api_key.validate_python(value.strip()) if value else None


class _Signed:
    """The session, which both clients keep in the same way."""

    session: Session | None

    def _signed_in(self) -> Session:
        if self.session is None:
            raise BicingAuthError("Not signed in: call sign_in first")
        return self.session

    def _refresh_token(self) -> str:
        token = self._signed_in().refresh_token
        if not token:
            raise BicingAuthError("This session cannot be refreshed: call sign_in again")
        return token


class BicingAccountClient(_Signed, SyncHttp):
    """Uses one person's SMOU account, and the Bicing account that belongs to it.

    Call ``sign_in`` first, or pass a ``session`` from an earlier one. The email and password are
    not kept. Nothing is cached, retried or refreshed on its own.

    Every method says what it needs. Those that need the API key raise BicingAuthError without it.
    """

    def __init__(
        self,
        *,
        api_key: str | None = None,
        session: Session | None = None,
        timeout: float = DEFAULT_TIMEOUT,
    ) -> None:
        self._api_key = _read_api_key(api_key)
        SyncHttp.__init__(self, timeout=timeout)
        self.session = session

    def sign_in(self, email: str, password: str) -> Session:
        """Sign in to SMOU, and use the new session from now on.

        **Needs:** nothing but the email and password.
        """
        self.session = self._send(_smou.sign_in(email, password))
        return self.session

    def refresh_session(self) -> Session:
        """Replace the session with a new one, without the password.

        **Needs:** a session from an earlier sign-in.
        """
        self.session = self._send(_smou.refresh(self._refresh_token()))
        return self.session

    def get_profile(self) -> Profile:
        """Return the Bicing account, and what it may do right now.

        **Needs:** sign-in and the API key.
        """
        return self._send(_pbsc.profile(self._signed_in(), self._api_key))

    def get_trips(self, *, period: TripPeriod = "all", page: int = 1) -> list[Trip]:
        """Return one page of up to 50 trips.

        Page 1 has the newest trips, but each page lists its own trips oldest first. A page past
        the end is empty.

        **Needs:** sign-in and the API key.
        """
        return self._send(_pbsc.trips(self._signed_in(), self._api_key, period=period, page=page))

    def get_open_trips(self) -> list[Trip]:
        """Return the rides in progress.

        **Needs:** sign-in and the API key.
        """
        return self._send(_pbsc.open_trips(self._signed_in(), self._api_key))

    def get_trip(self, trip_id: int) -> Trip:
        """Return one trip.

        Bicing answers an unknown ID with a server error, so it raises BicingUnavailableError.

        **Needs:** sign-in and the API key.
        """
        return self._send(_pbsc.trip(self._signed_in(), self._api_key, trip_id))

    def get_reservations(self) -> list[Reservation]:
        """Return the current reservations.

        **Needs:** sign-in and the API key.
        """
        return self._send(_pbsc.reservations(self._signed_in(), self._api_key))

    def get_keys(self) -> list[Key]:
        """Return the account's Bicing cards and virtual keys.

        **Needs:** sign-in.
        """
        return self._send(_smou.keys(self._signed_in()))

    def get_subscriptions(self) -> list[Subscription]:
        """Return current and past Bicing plans.

        **Needs:** sign-in.
        """
        return self._send(_smou.subscriptions(self._signed_in()))

    def get_ride_stats(self) -> RideStats:
        """Return the account's Bicing totals.

        **Needs:** sign-in.
        """
        return self._send(_smou.ride_stats(self._signed_in()))

    def get_user(self) -> User:
        """Return the SMOU account.

        **Needs:** sign-in.
        """
        return self._send(_smou.user(self._signed_in()))

    def get_services_status(self) -> ServicesStatus:
        """Return what is in use now in each SMOU service.

        **Needs:** sign-in.
        """
        return self._send(_smou.services_status(self._signed_in()))

    def get_payment_status(self) -> PaymentStatus:
        """Return what is owed to each SMOU service.

        **Needs:** sign-in.
        """
        return self._send(_smou.payment_status(self._signed_in()))

    def get_tickets(self) -> list[Ticket]:
        """Return the charges from every SMOU service.

        SMOU often fails to answer this one completely, which raises BicingUnavailableError.

        **Needs:** sign-in.
        """
        return self._send(_smou.tickets(self._signed_in()))

    def get_vehicles(self) -> list[PrivateVehicle]:
        """Return the vehicles saved in SMOU.

        **Needs:** sign-in.
        """
        return self._send(_smou.vehicles(self._signed_in()))

    def get_payment_cards(self) -> list[PaymentCard]:
        """Return the payment cards saved in SMOU.

        **Needs:** sign-in.
        """
        return self._send(_smou.payment_cards(self._signed_in()))

    def get_bookmarks(self) -> list[Bookmark]:
        """Return the places saved in SMOU.

        **Needs:** sign-in.
        """
        return self._send(_smou.bookmarks(self._signed_in()))

    def reserve(self, station_id: str, bike_type: BikeType) -> Reservation:
        """Reserve a bike.

        It cannot be cancelled, and Bicing counts a strike if it is not used in time. Check
        ``accepted`` in the result: a refusal is not raised as an error.

        After **any** error, the bike may still be reserved. Check ``get_reservations`` before
        trying again.

        **Needs:** sign-in and the API key.
        """
        return self._send(_pbsc.reserve(self._signed_in(), self._api_key, station_id, bike_type))

    def unlock(self, qr_code: str, *, lat: float, lon: float) -> UnlockResult:
        """Ask Bicing to unlock the bike with this QR code, which starts a ride.

        ``lat`` and ``lon`` are where the rider is. To learn whether the bike really unlocked,
        call ``get_open_trips``, also after any error.

        **Needs:** sign-in and the API key.
        """
        return self._send(_pbsc.unlock(self._signed_in(), self._api_key, qr_code, lat=lat, lon=lon))


class AsyncBicingAccountClient(_Signed, AsyncHttp):
    """The asyncio version of :class:`BicingAccountClient`, with the same methods."""

    def __init__(
        self,
        *,
        api_key: str | None = None,
        session: Session | None = None,
        timeout: float = DEFAULT_TIMEOUT,
    ) -> None:
        self._api_key = _read_api_key(api_key)
        AsyncHttp.__init__(self, timeout=timeout)
        self.session = session

    async def sign_in(self, email: str, password: str) -> Session:
        """Sign in to SMOU, and use the new session from now on.

        **Needs:** nothing but the email and password.
        """
        self.session = await self._send(_smou.sign_in(email, password))
        return self.session

    async def refresh_session(self) -> Session:
        """Replace the session with a new one, without the password.

        **Needs:** a session from an earlier sign-in.
        """
        self.session = await self._send(_smou.refresh(self._refresh_token()))
        return self.session

    async def get_profile(self) -> Profile:
        """Return the Bicing account, and what it may do right now.

        **Needs:** sign-in and the API key.
        """
        return await self._send(_pbsc.profile(self._signed_in(), self._api_key))

    async def get_trips(self, *, period: TripPeriod = "all", page: int = 1) -> list[Trip]:
        """Return one page of up to 50 trips.

        Page 1 has the newest trips, but each page lists its own trips oldest first. A page past
        the end is empty.

        **Needs:** sign-in and the API key.
        """
        return await self._send(
            _pbsc.trips(self._signed_in(), self._api_key, period=period, page=page)
        )

    async def get_open_trips(self) -> list[Trip]:
        """Return the rides in progress.

        **Needs:** sign-in and the API key.
        """
        return await self._send(_pbsc.open_trips(self._signed_in(), self._api_key))

    async def get_trip(self, trip_id: int) -> Trip:
        """Return one trip.

        Bicing answers an unknown ID with a server error, so it raises BicingUnavailableError.

        **Needs:** sign-in and the API key.
        """
        return await self._send(_pbsc.trip(self._signed_in(), self._api_key, trip_id))

    async def get_reservations(self) -> list[Reservation]:
        """Return the current reservations.

        **Needs:** sign-in and the API key.
        """
        return await self._send(_pbsc.reservations(self._signed_in(), self._api_key))

    async def get_keys(self) -> list[Key]:
        """Return the account's Bicing cards and virtual keys.

        **Needs:** sign-in.
        """
        return await self._send(_smou.keys(self._signed_in()))

    async def get_subscriptions(self) -> list[Subscription]:
        """Return current and past Bicing plans.

        **Needs:** sign-in.
        """
        return await self._send(_smou.subscriptions(self._signed_in()))

    async def get_ride_stats(self) -> RideStats:
        """Return the account's Bicing totals.

        **Needs:** sign-in.
        """
        return await self._send(_smou.ride_stats(self._signed_in()))

    async def get_user(self) -> User:
        """Return the SMOU account.

        **Needs:** sign-in.
        """
        return await self._send(_smou.user(self._signed_in()))

    async def get_services_status(self) -> ServicesStatus:
        """Return what is in use now in each SMOU service.

        **Needs:** sign-in.
        """
        return await self._send(_smou.services_status(self._signed_in()))

    async def get_payment_status(self) -> PaymentStatus:
        """Return what is owed to each SMOU service.

        **Needs:** sign-in.
        """
        return await self._send(_smou.payment_status(self._signed_in()))

    async def get_tickets(self) -> list[Ticket]:
        """Return the charges from every SMOU service.

        SMOU often fails to answer this one completely, which raises BicingUnavailableError.

        **Needs:** sign-in.
        """
        return await self._send(_smou.tickets(self._signed_in()))

    async def get_vehicles(self) -> list[PrivateVehicle]:
        """Return the vehicles saved in SMOU.

        **Needs:** sign-in.
        """
        return await self._send(_smou.vehicles(self._signed_in()))

    async def get_payment_cards(self) -> list[PaymentCard]:
        """Return the payment cards saved in SMOU.

        **Needs:** sign-in.
        """
        return await self._send(_smou.payment_cards(self._signed_in()))

    async def get_bookmarks(self) -> list[Bookmark]:
        """Return the places saved in SMOU.

        **Needs:** sign-in.
        """
        return await self._send(_smou.bookmarks(self._signed_in()))

    async def reserve(self, station_id: str, bike_type: BikeType) -> Reservation:
        """Reserve a bike.

        It cannot be cancelled, and Bicing counts a strike if it is not used in time. Check
        ``accepted`` in the result: a refusal is not raised as an error.

        After **any** error, the bike may still be reserved. Check ``get_reservations`` before
        trying again.

        **Needs:** sign-in and the API key.
        """
        return await self._send(
            _pbsc.reserve(self._signed_in(), self._api_key, station_id, bike_type)
        )

    async def unlock(self, qr_code: str, *, lat: float, lon: float) -> UnlockResult:
        """Ask Bicing to unlock the bike with this QR code, which starts a ride.

        ``lat`` and ``lon`` are where the rider is. To learn whether the bike really unlocked,
        call ``get_open_trips``, also after any error.

        **Needs:** sign-in and the API key.
        """
        return await self._send(
            _pbsc.unlock(self._signed_in(), self._api_key, qr_code, lat=lat, lon=lon)
        )
