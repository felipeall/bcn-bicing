"""Stations, and the bikes at them."""

from ...._core.model import SourceModel


class DockCount(SourceModel):
    """Docks that accept any of these bike types."""

    vehicle_type_ids: list[str]
    count: int


class VehicleCount(SourceModel):
    vehicle_type_id: str
    count: int
