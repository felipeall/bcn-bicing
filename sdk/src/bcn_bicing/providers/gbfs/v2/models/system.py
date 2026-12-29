"""The feeds, and facts about Bicing itself."""

from pydantic import Field

from ....._core.model import ProviderModel
from ...models import MinutePrice


class VehicleTotals(ProviderModel):
    mechanical: int | None = Field(default=None, validation_alias="_mechanical_count")
    ebike: int | None = Field(default=None, validation_alias="_ebike_count")


class SystemInformation(ProviderModel):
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


class PricingPlan(ProviderModel):
    plan_id: str
    name: str | None = None
    currency: str
    price: float
    description: str | None = None
    is_taxable: bool | None = None
    per_min_pricing: list[MinutePrice] = []
