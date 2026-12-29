"""What the account client returns. Field names are ours; the aliases are Bicing's and SMOU's.

Only what identifies a record is required. The rest may be None, because these routes are
undocumented and accounts differ.
"""

from datetime import UTC, datetime
from enum import StrEnum
from typing import Annotated, Literal

from pydantic import (
    AfterValidator,
    AliasChoices,
    AwareDatetime,
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
)
from pydantic.alias_generators import to_camel

# Bicing sends some dates in UTC without saying so.
_UTCDatetime = Annotated[
    datetime, AfterValidator(lambda value: value if value.tzinfo else value.replace(tzinfo=UTC))
]
# Account routes send station IDs as numbers, but ours are always text.
_StationId = Annotated[str, BeforeValidator(lambda v: str(v) if isinstance(v, int) else v)]

TripPeriod = Literal["today", "thisweek", "thismonth", "lastmonth", "thisyear", "lastyear", "all"]


class VehicleCategory(StrEnum):
    MECHANICAL = "MECHANICAL_BIKE"
    ELECTRIC = "ELECTRICAL_BIKE"


class _Account(BaseModel):
    model_config = ConfigDict(
        frozen=True, alias_generator=to_camel, populate_by_name=True, hide_input_in_errors=True
    )


class Session(BaseModel):
    """A signed-in SMOU account. Whoever has it can use the account, so store it like a password.

    The tokens are hidden when it is printed, but included by ``model_dump`` so it can be saved.
    """

    model_config = ConfigDict(frozen=True, hide_input_in_errors=True)

    user_id: int
    access_token: str = Field(repr=False)
    refresh_token: str | None = Field(default=None, repr=False)
    expires_at: AwareDatetime


# Bicing


class Key(_Account):
    """A Bicing card or virtual key."""

    msnbc: str | None = None
    msnemb: str | None = None
    type: str | None = None
    activation_status: str | None = None


class Subscription(_Account):
    id: int = Field(validation_alias=AliasChoices("id", "subscriptionId"))
    plan_id: int
    plan_name: str | None = None
    type: str | None = None
    status: str | None = None
    start_time: _UTCDatetime | None = None
    end_time: _UTCDatetime | None = None
    auto_renew: bool | None = None
    max_bikes: int | None = None


class Profile(_Account):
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
    can_rent_electrical: bool | None = None
    must_update_credit_card: bool | None = None
    has_pending_checkout: bool | None = None


class TripBike(_Account):
    id: int | None = None
    city_bike_number: str | None = Field(default=None, validation_alias="obcn")
    qr_code: str | None = None
    model: str | None = None
    propulsion_type: str | None = None
    battery_percent: float | None = Field(default=None, validation_alias="batteryRsoc")


class Trip(_Account):
    """A ride. Its end is None while it is open, and its ``duration`` then stays 0."""

    id: int = Field(validation_alias="tripId")
    open: bool
    start_time: _UTCDatetime
    start_station_id: _StationId | None = None
    start_station_name: str | None = None
    end_time: _UTCDatetime | None = None
    end_station_id: _StationId | None = None
    end_station_name: str | None = None
    duration: int | None = None
    price: float | None = None
    discount: float | None = None
    final_price: float | None = None
    co2_savings: float | None = Field(default=None, validation_alias="co2Savings")
    product_name: str | None = None
    can_end_ride_now: bool | None = None
    bike: TripBike | None = None


class RideStats(_Account):
    """Totals for an account. Durations are in seconds."""

    total_trips: int
    trip_duration: int
    average_trip_duration: float | None = None
    total_trips_this_year: int | None = None
    trip_duration_this_year: int | None = None
    average_trip_duration_this_year: float | None = None


class Reservation(_Account):
    """Bicing's answer to a reservation. **A refused reservation is not an error**: check
    ``accepted``.
    """

    id: int = Field(validation_alias="reservationId")
    station_id: _StationId
    reserved_at: _UTCDatetime | None = Field(default=None, validation_alias="reservationTimeStamp")
    seconds_left: int | None = Field(default=None, validation_alias="reservationTtl")
    strikes: int | None = None
    status: str | None = None
    trip_id: int | None = None
    vehicle_category: str | None = None

    @property
    def accepted(self) -> bool:
        """Accepted reservations have a time limit and no status; refused ones say "ABORTED"."""
        return self.status is None and self.seconds_left is not None


class UnlockResult(_Account):
    """Says that the request reached the bike's system, not that the bike unlocked."""

    code: str
    message: str | None = None


# SMOU


class User(_Account):
    """A SMOU account."""

    user_id: int
    full_name: str | None = None
    first_name: str | None = None
    last_name: str | None = None
    email: str | None = None
    locale: str | None = None
    mobile_prefix: str | None = None
    mobile_phone: str | None = None
    birth_date: datetime | None = None
    registration_date: _UTCDatetime | None = None


class ServiceStatus(_Account):
    active: bool
    active_ticket_id: int | None = None
    active_tickets_ids: list[int] = []


class BicingStatus(_Account):
    active: bool
    status: str | None = None
    suspended: bool | None = None
    suspension_reason: str | None = None
    plan_id: int | None = None
    virtual_key: str | None = None


class ServicesStatus(_Account):
    """What is in use now in each SMOU service."""

    bicing: BicingStatus | None = Field(default=None, validation_alias="Bicing")
    apparkb: ServiceStatus | None = None
    agilpark: ServiceStatus | None = None
    endolla: ServiceStatus | None = None
    residents: ServiceStatus | None = None
    taxi: ServiceStatus | None = None


class Unpaid(_Account):
    """What is owed to one service. SMOU uses -1 when nothing is owed."""

    amount: float
    ticket_id: int | None = None
    ticket_list: list[int] = []
    reason: str | None = None


class PaymentStatus(_Account):
    unpaids: bool
    apparkb: Unpaid | None = Field(default=None, validation_alias="apparkB")
    agilpark: Unpaid | None = Field(default=None, validation_alias="agilPark")
    endolla: Unpaid | None = None
    residents: Unpaid | None = None
    taxi: Unpaid | None = None


class TicketService(_Account):
    service_id: int
    name: str | None = None


class TicketKind(_Account):
    id: int = Field(validation_alias=AliasChoices("ticketTypeId", "ticketStatusId"))
    description: str | None = None


class Ticket(_Account):
    """A charge from any SMOU service. For Bicing, ``ref_code`` is the trip's ID."""

    id: int = Field(validation_alias="ticketId")
    ref_code: str | None = None
    service: TicketService | None = None
    type: TicketKind | None = Field(default=None, validation_alias="ticketType")
    status: TicketKind | None = Field(default=None, validation_alias="ticketStatus")
    amount: float | None = None
    start_date: _UTCDatetime | None = None
    stop_date: _UTCDatetime | None = None
    location: str | None = None
    plate_number: str | None = None


class Vehicle(_Account):
    id: int = Field(validation_alias="vehicleId")
    plate_number: str
    alias: str | None = None
    ecological_tag: str | None = None
    international: bool | None = None
    registration_date: _UTCDatetime | None = None


class PaymentCard(_Account):
    """A saved payment card. SMOU hides most of its number."""

    id: int = Field(validation_alias="creditCardId")
    number: str | None = Field(default=None, validation_alias="creditNumber")
    expiration_date: _UTCDatetime | None = None
    provider: str | None = None
    default: bool | None = None


class Bookmark(_Account):
    id: int = Field(validation_alias="bookmarkID")
    type_id: int | None = Field(default=None, validation_alias="bookmarkTypeID")
    section_id: int | None = Field(default=None, validation_alias="bookmarkSectionID")
    place_id: str | None = Field(default=None, validation_alias="PoiID")
    description: str | None = None
    address: str | None = None
    lat: float | None = Field(default=None, validation_alias="latitude")
    lon: float | None = Field(default=None, validation_alias="longitude")
