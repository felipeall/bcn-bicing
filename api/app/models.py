"""Response bodies. The station itself is defined by the SDK."""

from pydantic import AwareDatetime, BaseModel

from bcn_bicing import Station


class StationsPublic(BaseModel):
    fetched_at: AwareDatetime
    stations: list[Station]


class StationPublic(BaseModel):
    fetched_at: AwareDatetime
    station: Station


class Health(BaseModel):
    status: str


class Message(BaseModel):
    detail: str
