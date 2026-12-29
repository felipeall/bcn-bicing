"""What GBFS 2.3 returns, in its own shape. Each request is for one language."""

from typing import Any

from pydantic import AwareDatetime, Field

from ._model import SourceModel
from .gbfs_v3 import DockCount, FeedLink, MinutePrice, VehicleCount, Version

__all__ = [
    "DockCount",
    "FeedLink",
    "MinutePrice",
    "PricingPlan",
    "StationInformation",
    "StationStatus",
    "SystemInformation",
    "VehicleCount",
    "VehicleTotals",
    "VehicleType",
    "Version",
]


class StationInformation(SourceModel):
    station_id: str
    name: str
    lat: float
    lon: float
    altitude: float | None = None
    address: str | None = None
    post_code: str | None = None
    cross_street: str | None = None
    capacity: int | None = None
    geofenced_capacity: int | None = None
    external_id: str | None = None
    short_name: str | None = None
    obcn: str | None = None
    physical_configuration: str | None = None
    is_charging_station: bool | None = None
    is_virtual_station: bool | None = None
    rental_methods: list[str] = []
    rental_uris: dict[str, str] | None = None
    groups: list[str] = []
    nearby_distance: float | None = None
    bluetooth_id: str | None = Field(default=None, validation_alias="_bluetooth_id")
    ride_code_support: bool | None = Field(default=None, validation_alias="_ride_code_support")


class StationStatus(SourceModel):
    station_id: str
    status: str | None = None
    num_bikes_available: int
    num_bikes_disabled: int | None = None
    vehicle_types_available: list[VehicleCount] = []
    num_docks_available: int
    num_docks_disabled: int | None = None
    vehicle_docks_available: list[DockCount] = []
    is_charging_station: bool | None = None
    is_installed: bool
    is_renting: bool
    is_returning: bool
    last_reported: AwareDatetime
    # Always null when we looked.
    traffic: Any = None


class VehicleType(SourceModel):
    vehicle_type_id: str
    form_factor: str
    propulsion_type: str
    name: str | None = None
    max_range_meters: float | None = None
    default_pricing_plan_id: str | None = None
    pricing_plan_ids: list[str] = []


class VehicleTotals(SourceModel):
    mechanical: int | None = Field(default=None, validation_alias="_mechanical_count")
    ebike: int | None = Field(default=None, validation_alias="_ebike_count")


class SystemInformation(SourceModel):
    system_id: str
    timezone: str
    language: str | None = None
    name: str | None = None
    station_count: int | None = Field(default=None, validation_alias="_station_count")
    vehicle_count: VehicleTotals | None = Field(default=None, validation_alias="_vehicle_count")
    build_version: str | None = None
    build_label: str | None = None
    build_hash: str | None = None
    build_number: str | None = None
    mobile_head_version: str | None = None
    mobile_minimum_supported_version: str | None = None


class PricingPlan(SourceModel):
    plan_id: str
    name: str | None = None
    currency: str
    price: float
    description: str | None = None
    is_taxable: bool | None = None
    per_min_pricing: list[MinutePrice] = []
