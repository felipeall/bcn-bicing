"""Bicing's own account routes, run by PBSC. They need the official app's API key."""

from .._core.credentials import Needs
from .._core.request import Request
from ._inputs import (
    BikeType,
    ReservationBody,
    TripPath,
    TripPeriod,
    TripsQuery,
    UnlockBody,
    UnlockPath,
)
from .models import Key, Profile, Reservation, Subscription, Trip, UnlockResult

_URL = "https://barcelona.publicbikesystem.net/customer/v3"


def profile() -> Request[Profile]:
    return Request(_URL + "/profile", Profile, Needs.API_KEY)


def keys() -> Request[list[Key]]:
    return Request(_URL + "/profile/keys", list[Key], Needs.API_KEY)


def subscriptions() -> Request[list[Subscription]]:
    return Request(_URL + "/profile/subscriptions", list[Subscription], Needs.API_KEY)


def trips(*, period: TripPeriod, page: int) -> Request[list[Trip]]:
    query = TripsQuery(period=period, page=page)
    return _trips(query.model_dump())


def open_trips() -> Request[list[Trip]]:
    # The official app sends exactly this.
    return _trips({"open": "True", "period": "thismonth"})


def trip(trip_id: int) -> Request[Trip]:
    path = TripPath(trip_id=trip_id)
    return Request(_URL + "/profile/trips/{trip_id}", Trip, Needs.API_KEY, path=path.model_dump())


def reservations() -> Request[list[Reservation]]:
    return Request(_URL + "/profile/reservations", list[Reservation], Needs.API_KEY)


def reserve(station_id: str, bike_type: BikeType) -> Request[Reservation]:
    body = ReservationBody(station_id=station_id, vehicle_category=bike_type)
    return Request(
        _URL + "/profile/reservations",
        Reservation,
        Needs.API_KEY,
        "POST",
        json=body.model_dump(mode="json", by_alias=True),
    )


def unlock(qr_code: str, *, lat: float, lon: float) -> Request[UnlockResult]:
    path = UnlockPath(qr_code=qr_code)
    body = UnlockBody(latitude=lat, longitude=lon)
    return Request(
        _URL + "/bikes/{qr_code}/geofence-unlock",
        UnlockResult,
        Needs.API_KEY,
        "POST",
        path=path.model_dump(),
        json=body.model_dump(mode="json", by_alias=True),
    )


def _trips(params: dict[str, object]) -> Request[list[Trip]]:
    return Request(
        _URL + "/profile/trips", list[Trip], Needs.API_KEY, params=params, inside=("trips",)
    )
