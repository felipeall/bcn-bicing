"""Stations, and the bikes at them."""

from ...._core.model import ProviderModel


class DockCount(ProviderModel):
    """Docks that accept any of these bike types."""

    vehicle_type_ids: list[str]
    count: int


class VehicleCount(ProviderModel):
    vehicle_type_id: str
    count: int
