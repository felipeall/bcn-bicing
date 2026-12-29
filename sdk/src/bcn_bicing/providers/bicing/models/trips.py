"""Rides, and unlocking a bike to start one."""

from pydantic import Field

from ...._core.model import AppModel
from ...._core.types import StationId, UTCDatetime


class TripBike(AppModel):
    id: int | None = None
    city_bike_number: str | None = Field(default=None, validation_alias="obcn")
    qr_code: str | None = None
    model: str | None = None
    propulsion_type: str | None = None
    battery_percent: float | None = Field(default=None, validation_alias="batteryRsoc")


class Trip(AppModel):
    """A ride. Its end is None while it is open, and its ``duration`` then stays 0."""

    id: int = Field(validation_alias="tripId")
    open: bool
    start_time: UTCDatetime
    start_station_id: StationId | None = None
    start_station_name: str | None = None
    end_time: UTCDatetime | None = None
    end_station_id: StationId | None = None
    end_station_name: str | None = None
    duration: int | None = None
    price: float | None = None
    discount: float | None = None
    final_price: float | None = None
    co2_savings: float | None = Field(default=None, validation_alias="co2Savings")
    product_name: str | None = None
    can_end_ride_now: bool | None = None
    bike: TripBike | None = None


class UnlockResult(AppModel):
    """Says that the request reached the bike's system, not that the bike unlocked."""

    code: str
    message: str | None = None
