"""What every map layer has."""

from typing import Any

from pydantic import AliasChoices, AwareDatetime, Field, model_validator

from ...._core.model import ProviderModel


class _Layer(ProviderModel):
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
