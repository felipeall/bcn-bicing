"""What GBFS 3.0 returns, in its own shape. Text comes in every language at once."""

from pydantic import AwareDatetime, Field

from ._model import SourceModel


class Text(SourceModel):
    text: str
    language: str


class FeedLink(SourceModel):
    name: str
    url: str


class Version(SourceModel):
    version: str
    url: str


class DockCount(SourceModel):
    """Docks that accept any of these bike types."""

    vehicle_type_ids: list[str]
    count: int


class StationInformation(SourceModel):
    station_id: str
    name: list[Text] = Field(min_length=1)
    short_name: list[Text] = []
    lat: float
    lon: float
    address: str | None = None
    post_code: str | None = None
    cross_street: str | None = None
    capacity: int | None = None
    external_id: str | None = None
    is_charging_station: bool | None = None
    is_virtual_station: bool | None = None
    rental_methods: list[str] = []
    rental_uris: dict[str, str] = {}
    vehicle_docks_capacity: list[DockCount] = []


class VehicleCount(SourceModel):
    vehicle_type_id: str
    count: int


class StationStatus(SourceModel):
    station_id: str
    num_vehicles_available: int
    num_vehicles_disabled: int | None = None
    vehicle_types_available: list[VehicleCount]
    num_docks_available: int
    num_docks_disabled: int | None = None
    vehicle_docks_available: list[DockCount] = []
    is_installed: bool
    is_renting: bool
    is_returning: bool
    last_reported: AwareDatetime


class VehicleType(SourceModel):
    vehicle_type_id: str
    form_factor: str
    propulsion_type: str
    name: list[Text] = []
    max_range_meters: float | None = None
    default_pricing_plan_id: str | None = None
    pricing_plan_ids: list[str] = []


class SystemInformation(SourceModel):
    system_id: str
    timezone: str
    languages: list[str] = []
    name: list[Text] = []
    opening_hours: str | None = None
    feed_contact_email: str | None = None


class MinutePrice(SourceModel):
    """The price of each ``interval`` minutes, from minute ``start`` to minute ``end``."""

    start: int
    rate: float
    interval: int
    end: int | None = None


class PricingPlan(SourceModel):
    plan_id: str
    name: list[Text] = []
    currency: str
    price: float
    description: list[Text] = []
    is_taxable: bool | None = None
    per_min_pricing: list[MinutePrice] = []
