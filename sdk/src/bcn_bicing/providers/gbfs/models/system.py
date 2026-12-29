"""The feeds, and facts about Bicing itself."""

from ...._core.model import ProviderModel


class FeedLink(ProviderModel):
    name: str
    url: str


class Version(ProviderModel):
    version: str
    url: str


class MinutePrice(ProviderModel):
    """The price of each ``interval`` minutes, from minute ``start`` to minute ``end``."""

    start: int
    rate: float
    interval: int
    end: int | None = None
