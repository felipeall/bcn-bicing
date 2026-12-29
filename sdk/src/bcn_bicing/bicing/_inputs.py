"""What callers can pass to Bicing's account methods, and the checks on it."""

from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, PositiveInt, field_serializer
from pydantic.alias_generators import to_camel

TripPeriod = Literal["today", "thisweek", "thismonth", "lastmonth", "thisyear", "lastyear", "all"]


class BikeType(StrEnum):
    """The bike to reserve. The values are Bicing's."""

    MECHANICAL = "MECHANICAL_BIKE"
    EBIKE = "ELECTRICAL_BIKE"


class _Input(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


class TripsQuery(_Input):
    period: TripPeriod
    page: PositiveInt


class TripPath(_Input):
    trip_id: PositiveInt


class ReservationBody(_Input):
    station_id: str = Field(pattern=r"^[0-9]+$")
    vehicle_category: BikeType

    @field_serializer("station_id")
    def _as_number(self, station_id: str) -> int:
        # Bicing wants a number here, although a station ID is text everywhere else.
        return int(station_id)


class UnlockPath(_Input):
    # Written in the bike's QR code. Checked because it becomes part of the address.
    qr_code: str = Field(pattern=r"^[0-9a-f]{10}$")


class UnlockBody(_Input):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    bluetooth_mac_list: list[str] = []
