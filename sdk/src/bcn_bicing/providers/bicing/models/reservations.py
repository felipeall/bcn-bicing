"""Reserving a bike."""

from pydantic import Field

from ...._core.model import AppModel
from ...._core.types import StationId, UTCDatetime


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
