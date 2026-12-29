"""Answers whose shape we change before returning them."""

from datetime import UTC, datetime, timedelta

from pydantic import AwareDatetime, BaseModel, Field

from ..._core.types import Secret
from ...session import Session
from .models import Prediction


class Token(BaseModel):
    access_token: Secret
    refresh_token: Secret | None = None
    expires_in: int = Field(ge=0, le=10 * 365 * 24 * 3600)
    user_id: int = Field(validation_alias="userId")

    def session(self, old_refresh_token: str | None = None) -> Session:
        return Session(
            user_id=self.user_id,
            access_token=self.access_token,
            # An answer without a refresh token means that the old one still works.
            refresh_token=self.refresh_token or old_refresh_token,
            expires_at=datetime.now(UTC) + timedelta(seconds=self.expires_in),
        )


class PredictedValue(BaseModel):
    value: float
    timestamp: AwareDatetime


class StationPredictions(BaseModel):
    station_id: str
    values: list[PredictedValue]


def one_per_value(stations: list[StationPredictions]) -> list[Prediction]:
    return [
        Prediction(station_id=station.station_id, at=predicted.timestamp, value=predicted.value)
        for station in stations
        for predicted in station.values
    ]
