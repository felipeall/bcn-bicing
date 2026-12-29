"""The SMOU account, and what is in use now.

A field is required only if the record would mean nothing without it. The rest may be None,
because these routes are undocumented and accounts differ. The other topics follow this too.
"""

from datetime import UTC, date, datetime, timedelta

from pydantic import Field, field_validator

from ...._core.model import AppModel
from ...._core.types import UTCDatetime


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


class PrivateVehicle(AppModel):
    """A person's own vehicle, such as a car. Not a Bicing bike."""

    id: int = Field(validation_alias="vehicleId")
    plate_number: str | None = None
    alias: str | None = None
    ecological_tag: str | None = None
    international: bool | None = None
    registration_date: UTCDatetime | None = None


class Bookmark(AppModel):
    id: int = Field(validation_alias="bookmarkID")
    type_id: int | None = Field(default=None, validation_alias="bookmarkTypeID")
    section_id: int | None = Field(default=None, validation_alias="bookmarkSectionID")
    place_id: str | None = Field(default=None, validation_alias="PoiID")
    description: str | None = None
    address: str | None = None
    lat: float | None = Field(default=None, validation_alias="latitude")
    lon: float | None = Field(default=None, validation_alias="longitude")
