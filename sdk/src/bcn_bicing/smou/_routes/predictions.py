"""SMOU's predictions."""

from datetime import UTC, datetime

from pydantic import AwareDatetime, BaseModel

from ..._http import Request, parser
from ..models import Prediction
from ._common import BASE_URL

_PREDICTIONS_URL = f"{BASE_URL}/bicing-api/bicing-dispo"


class _PredictionQuery(BaseModel):
    timestamp: AwareDatetime


class _PredictedValue(BaseModel):
    value: float
    timestamp: AwareDatetime


class _StationPredictions(BaseModel):
    station_id: str
    values: list[_PredictedValue]


class _Predictions(BaseModel):
    data: list[_StationPredictions]


_parse_predictions = parser(_Predictions, "SMOU's predictions", personal=False)


def _read_predictions(body: bytes) -> list[Prediction]:
    return [
        Prediction(station_id=station.station_id, at=predicted.timestamp, value=predicted.value)
        for station in _parse_predictions(body).data
        for predicted in station.values
    ]


def _predictions(kind: str, at: datetime) -> Request[list[Prediction]]:
    query = _PredictionQuery(timestamp=at)
    # SMOU answers 500 to any offset, even "+00:00". Only "Z" works.
    timestamp = query.timestamp.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    return Request(
        f"{_PREDICTIONS_URL}/{kind}",
        _read_predictions,
        params={"timestamp": timestamp},
    )


def bike_probabilities(at: datetime) -> Request[list[Prediction]]:
    return _predictions("probability-predictions", at)


def predicted_bikes(at: datetime) -> Request[list[Prediction]]:
    return _predictions("occupation-predictions", at)
