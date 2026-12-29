"""SMOU's predictions, in a shape of ours: one per station and time."""

from pydantic import AwareDatetime, BaseModel, ConfigDict


class Prediction(BaseModel):
    """What SMOU predicts for one station at one time.

    ``station_id`` can be a station that the live feeds do not list.
    """

    model_config = ConfigDict(frozen=True)

    station_id: str
    at: AwareDatetime
    value: float
