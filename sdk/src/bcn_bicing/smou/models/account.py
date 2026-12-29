"""What SMOU returns about an account. Field names are ours; the aliases are SMOU's.

A field is required only if the record would mean nothing without it. The rest may be None,
because these routes are undocumented and accounts differ.
"""

from datetime import UTC, date, datetime, timedelta
from typing import Any

from pydantic import AliasChoices, AwareDatetime, Field, field_validator

from ..._model import AppModel, UTCDatetime


def _nearest_date(value: datetime) -> date:
    """SMOU sends a date as midnight, which in UTC can fall on the day before."""
    moment = value if value.tzinfo else value.replace(tzinfo=UTC)
    return (moment.astimezone(UTC) + timedelta(hours=12)).date()


class User(AppModel):
    """A SMOU account."""

    user_id: int
    full_name: str | None = None
    first_name: str | None = None
    last_name: str | None = None
    email: str | None = None
    locale: str | None = None
    mobile_prefix: str | None = None
    mobile_phone: str | None = None
    birth_date: date | None = None
    registration_date: UTCDatetime | None = None

    @field_validator("birth_date", mode="before")
    @classmethod
    def _read_birth_date(cls, value: object) -> object:
        if isinstance(value, str) and "T" in value:
            try:
                return _nearest_date(datetime.fromisoformat(value))
            except (ValueError, OverflowError):
                # Python's own message would repeat the date.
                raise ValueError("not a date") from None
        return value


class RideStats(AppModel):
    """Totals for an account. Durations are in seconds."""

    total_trips: int
    trip_duration: int | None = None
    average_trip_duration: float | None = None
    total_trips_this_year: int | None = None
    trip_duration_this_year: int | None = None
    average_trip_duration_this_year: float | None = None


class BicingLink(AppModel):
    """How a SMOU account is linked to its Bicing account, whose ID is ``comet_id``."""

    user_id: int
    comet_id: int | None = None
    username: str | None = None
    comet_email: str | None = None
    vinculation_status: int | None = None
    status: str | None = None
    suspended: bool | None = None
    suspension_reason: str | None = None
    subscription_id: int | None = None
    plan_id: int | None = None
    plan_name: str | None = None
    start_time: AwareDatetime | None = None
    end_time: AwareDatetime | None = None
    auto_renew: bool | None = None
    virtual_key: str | None = None


class ServiceStatus(AppModel):
    active: bool
    active_ticket_id: int | None = None
    active_tickets_ids: list[int] = []


class BicingStatus(AppModel):
    active: bool
    status: str | None = None
    suspended: bool | None = None
    suspension_reason: str | None = None
    plan_id: int | None = None
    virtual_key: str | None = None


class ServicesStatus(AppModel):
    """What is in use now in each SMOU service."""

    bicing: BicingStatus | None = Field(default=None, validation_alias="Bicing")
    apparkb: ServiceStatus | None = None
    agilpark: ServiceStatus | None = None
    endolla: ServiceStatus | None = None
    residents: ServiceStatus | None = None
    taxi: ServiceStatus | None = None


class Unpaid(AppModel):
    """What is owed to one service. SMOU uses -1 when nothing is owed."""

    amount: float | None = None
    ticket_id: int | None = None
    ticket_list: list[int] = []
    reason: str | None = None


class PaymentStatus(AppModel):
    unpaids: bool
    apparkb: Unpaid | None = Field(default=None, validation_alias="apparkB")
    agilpark: Unpaid | None = Field(default=None, validation_alias="agilPark")
    endolla: Unpaid | None = None
    residents: Unpaid | None = None
    taxi: Unpaid | None = None


class SubscribedPlan(AppModel):
    subscription_id: int
    subscription_name: str | None = None
    plan_id: int | None = None


class PaidSubscription(AppModel):
    """A subscription to any SMOU service, with what it cost."""

    service_id: int
    start_date: AwareDatetime | None = None
    end_date: AwareDatetime | None = None
    amount: float | None = None
    bicing: SubscribedPlan | None = None
    endolla: Any = None


class ChargingPlan(AppModel):
    """A plan of Endolla, the city's car chargers."""

    item_no: str
    item_name: str | None = None
    item_description: str | None = None
    unit_price: float | None = None
    prices: list[Any] = []
    discount_percentage: float | None = None
    discount_description: str | None = None
    id_group_customer_price: str | None = None


class TicketService(AppModel):
    service_id: int
    name: str | None = None


class TicketKind(AppModel):
    id: int = Field(validation_alias=AliasChoices("ticketTypeId", "ticketStatusId"))
    description: str | None = None


class Ticket(AppModel):
    """A charge from any SMOU service. For Bicing, ``ref_code`` is the trip's ID."""

    id: int = Field(validation_alias="ticketId")
    ref_code: str | None = None
    service: TicketService | None = None
    type: TicketKind | None = Field(default=None, validation_alias="ticketType")
    status: TicketKind | None = Field(default=None, validation_alias="ticketStatus")
    amount: float | None = None
    start_date: UTCDatetime | None = None
    stop_date: UTCDatetime | None = None
    location: str | None = None
    plate_number: str | None = None


class PrivateVehicle(AppModel):
    """A person's own vehicle, such as a car. Not a Bicing bike."""

    id: int = Field(validation_alias="vehicleId")
    plate_number: str | None = None
    alias: str | None = None
    ecological_tag: str | None = None
    international: bool | None = None
    registration_date: UTCDatetime | None = None


class PaymentCard(AppModel):
    """A saved payment card. SMOU hides most of its number."""

    id: int = Field(validation_alias="creditCardId")
    number: str | None = Field(default=None, validation_alias="creditNumber")
    expiration_date: UTCDatetime | None = None
    provider: str | None = None
    default: bool | None = None


class Bookmark(AppModel):
    id: int = Field(validation_alias="bookmarkID")
    type_id: int | None = Field(default=None, validation_alias="bookmarkTypeID")
    section_id: int | None = Field(default=None, validation_alias="bookmarkSectionID")
    place_id: str | None = Field(default=None, validation_alias="PoiID")
    description: str | None = None
    address: str | None = None
    lat: float | None = Field(default=None, validation_alias="latitude")
    lon: float | None = Field(default=None, validation_alias="longitude")
