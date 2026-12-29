"""What the maps in the SMOU app return. Map layers are flattened into one object per station."""

from typing import Any

from pydantic import (
    AliasChoices,
    AwareDatetime,
    ConfigDict,
    Field,
    model_validator,
)
from pydantic.alias_generators import to_camel

from ._model import SourceModel


class StationAvailability(SourceModel):
    """``last_update`` is when SMOU updated the whole list, not when the station reported."""

    model_config = ConfigDict(alias_generator=to_camel)

    station_id: str
    obcn: str | None = None
    status: str | None = None
    bikes_available: int
    mechanical_bikes_available: int | None = None
    electric_bikes_available: int | None = None
    bikes_disabled: int | None = None
    docks_available: int
    docks_disabled: int | None = None
    last_update: AwareDatetime | None = None


class _Layer(SourceModel):
    station_id: str = Field(validation_alias=AliasChoices("station_id", "STATION_ID"))
    lat: float
    lon: float
    capacity: int | None = Field(default=None, validation_alias="CAPACITY")
    bikes_available: int = Field(validation_alias="NUM_AV")
    docks_available: int = Field(validation_alias="DOCKS_AV")
    is_installed: bool = Field(validation_alias="IS_INSTALLED")
    is_renting: bool = Field(validation_alias="IS_RENTING")
    is_returning: bool = Field(validation_alias="IS_RETURNING")
    last_reported: AwareDatetime | None = Field(default=None, validation_alias="LR")

    @model_validator(mode="before")
    @classmethod
    def _flatten(cls, value: Any) -> Any:
        """Move GeoJSON's properties and [longitude, latitude] to the top."""
        if not isinstance(value, dict) or "properties" not in value:
            return value
        place = (value.get("geometry") or {}).get("coordinates")
        lon, lat = place if isinstance(place, list) and len(place) == 2 else (None, None)
        return {**(value["properties"] or {}), "lat": lat, "lon": lon}


class BicingStation(_Layer):
    """The meaning of the four ``pr_`` times is not documented."""

    obcn: str | None = Field(default=None, validation_alias="OBCN")
    address: str | None = Field(default=None, validation_alias="ADDRESS")
    altitude: float | None = Field(default=None, validation_alias="ALTITUDE")
    status: str | None = Field(default=None, validation_alias="STATUS")
    mechanical_bikes_available: int | None = Field(default=None, validation_alias="NUM_AV_M")
    electric_bikes_available: int | None = Field(default=None, validation_alias="NUM_AV_E")
    bikes_disabled: int | None = Field(default=None, validation_alias="NUM_DIS")
    docks_disabled: int | None = Field(default=None, validation_alias="DOCKS_DIS")
    pr_dock_start: str | None = Field(default=None, validation_alias="PR_DOCK_START")
    pr_dock_end: str | None = Field(default=None, validation_alias="PR_DOCK_END")
    pr_undo_start: str | None = Field(default=None, validation_alias="PR_UNDO_START")
    pr_undo_end: str | None = Field(default=None, validation_alias="PR_UNDO_END")


class AmbiciStation(_Layer):
    """A station of AMBici, the bikes of Barcelona's metropolitan area. Not Bicing."""

    name: str | None = Field(default=None, validation_alias="NAME")
    short_name: str | None = Field(default=None, validation_alias="SHORT_NAME")
    rental_uri_android: str | None = Field(default=None, validation_alias="RENTAL_URI_ANDROID")
    rental_uri_ios: str | None = Field(default=None, validation_alias="RENTAL_URI_IOS")
