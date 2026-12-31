"""What the tools return.

An assistant's provider sees all of it, so account models list only the fields that are needed.
Contact details, card codes and the QR codes that unlock bikes are left out.
"""

from typing import Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict

from bcn_bicing import NearestStation


class _Answer(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class NearestStations(_Answer):
    fetched_at: AwareDatetime
    stations: list[NearestStation]


class Plan(_Answer):
    plan_name: str | None
    status: str | None
    start_time: AwareDatetime | None
    end_time: AwareDatetime | None
    auto_renew: bool | None
    max_bikes: int | None


class AccountStatus(_Answer):
    plan: Plan | None
    suspended: bool | None
    can_reserve: bool | None
    can_rent: bool | None
    can_rent_ebike: bool | None
    must_update_credit_card: bool | None
    has_pending_checkout: bool | None


class RideStats(_Answer):
    """Durations are in seconds."""

    total_trips: int
    trip_duration: int | None
    average_trip_duration: float | None
    total_trips_this_year: int | None
    trip_duration_this_year: int | None
    average_trip_duration_this_year: float | None


class TripBike(_Answer):
    city_bike_number: str | None
    model: str | None
    propulsion_type: str | None
    battery_percent: float | None


class Trip(_Answer):
    """A ride. Its duration is in seconds and its prices are in euros."""

    id: int
    open: bool
    start_time: AwareDatetime
    start_station_id: str | None
    start_station_name: str | None
    end_time: AwareDatetime | None
    end_station_id: str | None
    end_station_name: str | None
    duration: int | None
    price: float | None
    discount: float | None
    final_price: float | None
    co2_savings: float | None
    bike: TripBike | None


class Trips(_Answer):
    """The list has a name, because FastMCP sends no text at all for a bare empty list."""

    trips: list[Trip]


class Reservation(_Answer):
    """``accepted`` is null when Bicing's answer is not one we know."""

    id: int | None
    accepted: bool | None
    station_id: str | None
    reserved_at: AwareDatetime | None
    seconds_left: int | None
    strikes: int | None
    status: str | None
    bike_type: str | None


class Reservations(_Answer):
    reservations: list[Reservation]


class ReservationResult(_Answer):
    """What happened when reserving a bike.

    ``declined`` and ``closed`` say how the person left the confirmation, and that nothing was
    sent. ``unclear`` means that a bike may be held: ``current`` then has the reservations that
    Bicing listed afterwards, or null if it could not be asked. ``needs_confirmation`` means that
    nothing was sent yet, and that the person can confirm at ``confirm_at``. ``page_id`` is for
    ``wait_for_page``.
    """

    outcome: Literal["reserved", "refused", "unclear", "declined", "closed", "needs_confirmation"]
    what_to_do: str
    confirm_at: str | None = None
    page_id: str | None = None
    reservation: Reservation | None = None
    current: list[Reservation] | None = None


class PageResult(_Answer):
    """What the person did on a page of this server.

    ``waiting`` means that they have not finished. With ``closed`` they left the page, with
    ``expired`` they took too long, and with ``failed`` they confirmed but nothing was sent to
    Bicing. The rest mean the same as when reserving, or that SMOU was connected or disconnected.
    """

    outcome: Literal[
        "waiting",
        "closed",
        "expired",
        "declined",
        "failed",
        "reserved",
        "refused",
        "unclear",
        "connected",
        "disconnected",
    ]
    what_to_do: str
    reservation: Reservation | None = None
    current: list[Reservation] | None = None
