"""What SMOU knows about Bicing. Its keys and subscriptions use the models of ``bicing``."""

from pydantic import AwareDatetime, BaseModel, ConfigDict

from ...._core.model import AppModel


class Prediction(BaseModel):
    """What SMOU predicts for one station at one time.

    ``station_id`` can be a station that the live feeds do not list.
    """

    model_config = ConfigDict(frozen=True)

    station_id: str
    at: AwareDatetime
    value: float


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
