"""Response bodies. The stations themselves are defined by the SDK."""

from enum import StrEnum

from pydantic import AwareDatetime, BaseModel

from bcn_bicing import NearestStation, Station


class StationsPublic(BaseModel):
    fetched_at: AwareDatetime
    stations: list[Station]


class StationPublic(BaseModel):
    fetched_at: AwareDatetime
    station: Station


class StatusFilter(StrEnum):
    ALL = "all"
    IN_SERVICE = "in_service"


class NearestStationsPublic(BaseModel):
    fetched_at: AwareDatetime
    stations: list[NearestStation]


class Health(BaseModel):
    status: str


class Message(BaseModel):
    detail: str
