"""What Bicing's account routes returns. Field names are ours; the aliases are Bicing's.

A field is required only if the record would mean nothing without it. The rest may be None,
because these routes are undocumented and accounts differ.
"""

from enum import StrEnum
from typing import Literal

from pydantic import AliasChoices, Field

from .._model import AppModel, StationId, UTCDatetime

TripPeriod = Literal["today", "thisweek", "thismonth", "lastmonth", "thisyear", "lastyear", "all"]


class BikeType(StrEnum):
    """The bike to reserve. The values are Bicing's."""

    MECHANICAL = "MECHANICAL_BIKE"
    EBIKE = "ELECTRICAL_BIKE"


class Key(AppModel):
    """A Bicing card or virtual key.

    ``msnbc`` and ``msnemb`` are Bicing's names for its two codes. We do not know their meaning.
    """

    msnbc: str | None = None
    msnemb: str | None = None
    type: str | None = None
    activation_status: str | None = None


class Subscription(AppModel):
    id: int = Field(validation_alias=AliasChoices("id", "subscriptionId"))
    plan_id: int
    plan_name: str | None = None
    type: str | None = None
    status: str | None = None
    start_time: UTCDatetime | None = None
    end_time: UTCDatetime | None = None
    auto_renew: bool | None = None
    max_bikes: int | None = None


class Profile(AppModel):
    """A Bicing account, and what it may do right now."""

    id: int
    username: str | None = None
    email: str | None = None
    phone_number: str | None = None
    plan: Subscription | None = None
    keys: list[Key] = []
    virtual_key: str | None = None
    suspended: bool | None = None
    can_reserve: bool | None = None
    can_rent: bool | None = None
    can_rent_ebike: bool | None = Field(default=None, validation_alias="canRentElectrical")
    must_update_credit_card: bool | None = None
    has_pending_checkout: bool | None = None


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


class Reservation(AppModel):
    """Bicing's answer to a reservation. **A refused reservation is not an error**: check
    ``accepted``.
    """

    id: int | None = Field(default=None, validation_alias="reservationId")
    station_id: StationId | None = None
    reserved_at: UTCDatetime | None = Field(default=None, validation_alias="reservationTimeStamp")
    seconds_left: int | None = Field(default=None, validation_alias="reservationTtl")
    strikes: int | None = None
    status: str | None = None
    trip_id: int | None = None
    bike_type: str | None = Field(default=None, validation_alias="vehicleCategory")

    @property
    def accepted(self) -> bool | None:
        """Whether Bicing holds a bike. None means that the answer is not one we know.

        Accepted reservations have a time limit and no status. Refused ones say "ABORTED".
        """
        if self.status == "ABORTED":
            return False
        return True if self.status is None and self.seconds_left is not None else None


class UnlockResult(AppModel):
    """Says that the request reached the bike's system, not that the bike unlocked."""

    code: str
    message: str | None = None
