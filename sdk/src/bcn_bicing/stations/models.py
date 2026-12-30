"""The parts of the three feeds that the join needs, so a change elsewhere cannot break it."""

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field


class _Upstream(BaseModel):
    model_config = ConfigDict(frozen=True)


class _Text(_Upstream):
    text: str
    language: str


class StationInformation(_Upstream):
    station_id: str
    name: list[_Text] = Field(min_length=1)
    short_name: list[_Text] = []
    lat: float
    lon: float
    address: str | None = None
    post_code: str | None = None
    cross_street: str | None = None
    capacity: int | None = None


class _VehicleCount(_Upstream):
    vehicle_type_id: str
    count: int


class StationStatus(_Upstream):
    station_id: str
    num_vehicles_available: int
    num_vehicles_disabled: int | None = None
    vehicle_types_available: list[_VehicleCount]
    num_docks_available: int
    num_docks_disabled: int | None = None
    is_installed: bool
    is_renting: bool
    is_returning: bool
    last_reported: AwareDatetime


class VehicleType(_Upstream):
    vehicle_type_id: str
    form_factor: str
    propulsion_type: str
