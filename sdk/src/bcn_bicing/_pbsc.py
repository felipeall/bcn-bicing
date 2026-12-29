"""Bicing's own account routes, run by PBSC. They need the official app's API key."""

from pydantic import BaseModel, ConfigDict, Field, PositiveInt, field_serializer
from pydantic.alias_generators import to_camel

from ._http import Request, parser
from .account import (
    BikeType,
    Profile,
    Reservation,
    Session,
    Trip,
    TripPeriod,
    UnlockResult,
)
from .errors import BicingAuthError

_BASE_URL = "https://barcelona.publicbikesystem.net/customer/v3"


class _Input(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


class _TripsQuery(_Input):
    period: TripPeriod
    page: PositiveInt


class _TripPath(_Input):
    trip_id: PositiveInt


class _ReservationBody(_Input):
    station_id: str = Field(pattern=r"^[0-9]+$")
    vehicle_category: BikeType

    @field_serializer("station_id")
    def _as_number(self, station_id: str) -> int:
        # Bicing wants a number here, although a station ID is text everywhere else.
        return int(station_id)


class _UnlockPath(_Input):
    # Written in the bike's QR code. Checked because it becomes part of the address.
    qr_code: str = Field(pattern=r"^[0-9a-f]{10}$")


class _UnlockBody(_Input):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    bluetooth_mac_list: list[str] = []


class _Trips(BaseModel):
    trips: list[Trip]


_parse_profile = parser(Profile, "the Bicing profile")
_parse_trips = parser(_Trips, "the Bicing trips")
_parse_trip = parser(Trip, "the Bicing trip")
_parse_reservations = parser(list[Reservation], "the Bicing reservations")
_parse_reservation = parser(Reservation, "the Bicing reservation")
_parse_unlock = parser(UnlockResult, "the Bicing unlock")


def _read_trips(body: bytes) -> list[Trip]:
    return _parse_trips(body).trips


def _headers(session: Session, api_key: str | None) -> dict[str, str]:
    if not api_key:
        raise BicingAuthError("This needs Bicing's API key: pass api_key to the client")
    return {"Authorization": f"Bearer {session.access_token}", "x-api-key": api_key}


def profile(session: Session, api_key: str | None) -> Request[Profile]:
    return Request(f"{_BASE_URL}/profile", _parse_profile, headers=_headers(session, api_key))


def trips(
    session: Session, api_key: str | None, *, period: TripPeriod, page: int
) -> Request[list[Trip]]:
    return Request(
        f"{_BASE_URL}/profile/trips",
        _read_trips,
        params=_TripsQuery(period=period, page=page).model_dump(),
        headers=_headers(session, api_key),
    )


def open_trips(session: Session, api_key: str | None) -> Request[list[Trip]]:
    return Request(
        f"{_BASE_URL}/profile/trips",
        _read_trips,
        # The official app sends exactly this.
        params={"open": "True", "period": "thismonth"},
        headers=_headers(session, api_key),
    )


def trip(session: Session, api_key: str | None, trip_id: int) -> Request[Trip]:
    path = _TripPath(trip_id=trip_id)
    url = f"{_BASE_URL}/profile/trips/{path.trip_id}"
    return Request(
        url,
        _parse_trip,
        headers=_headers(session, api_key),
        label=f"{_BASE_URL}/profile/trips/{{id}}",
    )


def reservations(session: Session, api_key: str | None) -> Request[list[Reservation]]:
    url = f"{_BASE_URL}/profile/reservations"
    return Request(url, _parse_reservations, headers=_headers(session, api_key))


def reserve(
    session: Session, api_key: str | None, station_id: str, bike_type: BikeType
) -> Request[Reservation]:
    body = _ReservationBody(station_id=station_id, vehicle_category=bike_type)
    return Request(
        f"{_BASE_URL}/profile/reservations",
        _parse_reservation,
        method="POST",
        headers=_headers(session, api_key),
        json=body.model_dump(mode="json", by_alias=True),
    )


def unlock(
    session: Session, api_key: str | None, qr_code: str, *, lat: float, lon: float
) -> Request[UnlockResult]:
    path = _UnlockPath(qr_code=qr_code)
    body = _UnlockBody(latitude=lat, longitude=lon)
    return Request(
        f"{_BASE_URL}/bikes/{path.qr_code}/geofence-unlock",
        _parse_unlock,
        label=f"{_BASE_URL}/bikes/{{qrCode}}/geofence-unlock",
        method="POST",
        headers=_headers(session, api_key),
        json=body.model_dump(mode="json", by_alias=True),
    )
