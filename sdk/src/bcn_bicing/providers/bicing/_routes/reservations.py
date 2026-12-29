"""Reserving a bike."""

from ...._core.credentials import Needs
from ...._core.request import Request
from .._inputs import BikeType, ReservationBody
from ..models import Reservation
from ._base import URL


def reservations() -> Request[list[Reservation]]:
    return Request(URL + "/profile/reservations", list[Reservation], Needs.API_KEY)


def reserve(station_id: str, bike_type: BikeType) -> Request[Reservation]:
    body = ReservationBody(station_id=station_id, vehicle_category=bike_type)
    return Request(
        URL + "/profile/reservations",
        Reservation,
        Needs.API_KEY,
        "POST",
        json=body.model_dump(mode="json", by_alias=True),
    )
