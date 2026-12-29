"""Rides, and unlocking a bike to start one."""

from ...._core.credentials import Needs
from ...._core.request import Request
from .._inputs import TripPath, TripPeriod, TripsQuery, UnlockBody, UnlockPath
from ..models import Trip, UnlockResult
from ._base import URL


def trips(*, period: TripPeriod, page: int) -> Request[list[Trip]]:
    query = TripsQuery(period=period, page=page)
    return _trips(query.model_dump())


def open_trips() -> Request[list[Trip]]:
    # The official app sends exactly this.
    return _trips({"open": "True", "period": "thismonth"})


def trip(trip_id: int) -> Request[Trip]:
    path = TripPath(trip_id=trip_id)
    return Request(URL + "/profile/trips/{trip_id}", Trip, Needs.API_KEY, path=path.model_dump())


def unlock(qr_code: str, *, lat: float, lon: float) -> Request[UnlockResult]:
    path = UnlockPath(qr_code=qr_code)
    body = UnlockBody(latitude=lat, longitude=lon)
    return Request(
        URL + "/bikes/{qr_code}/geofence-unlock",
        UnlockResult,
        Needs.API_KEY,
        "POST",
        path=path.model_dump(),
        json=body.model_dump(mode="json", by_alias=True),
    )


def _trips(params: dict[str, object]) -> Request[list[Trip]]:
    return Request(
        URL + "/profile/trips", list[Trip], Needs.API_KEY, params=params, inside=("trips",)
    )
