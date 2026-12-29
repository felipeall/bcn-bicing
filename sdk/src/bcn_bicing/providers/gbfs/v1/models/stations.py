"""Stations, and the bikes at them."""

from typing import Any

from pydantic import AwareDatetime, Field

from ....._core.model import ProviderModel


class StationInformation(ProviderModel):
    station_id: str
    name: str
    lat: float
    lon: float
    altitude: float | None = None
    address: str | None = None
    post_code: str | None = None
    cross_street: str | None = None
    capacity: int | None = None
    external_id: str | None = None
    short_name: str | None = None
    obcn: str | None = None
    physical_configuration: str | None = None
    is_charging_station: bool | None = None
    rental_methods: list[str] = []
    rental_uris: dict[str, str] | None = None
    groups: list[str] = []
    nearby_distance: float | None = None
    ride_code_support: bool | None = Field(default=None, validation_alias="_ride_code_support")


class BikeTypeCounts(ProviderModel):
    mechanical: int | None = None
    ebike: int | None = None


class StationStatus(ProviderModel):
    station_id: str
    status: str | None = None
    num_bikes_available: int
    num_bikes_available_types: BikeTypeCounts | None = None
    num_bikes_disabled: int | None = None
    num_docks_available: int
    num_docks_disabled: int | None = None
    is_charging_station: bool | None = None
    is_installed: bool
    is_renting: bool
    is_returning: bool
    last_reported: AwareDatetime
    # Always null when we looked.
    traffic: Any = None
