"""What is the same in more than one version of GBFS."""

from .._core.model import SourceModel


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


class VehicleCount(SourceModel):
    vehicle_type_id: str
    count: int


class MinutePrice(SourceModel):
    """The price of each ``interval`` minutes, from minute ``start`` to minute ``end``."""

    start: int
    rate: float
    interval: int
    end: int | None = None
