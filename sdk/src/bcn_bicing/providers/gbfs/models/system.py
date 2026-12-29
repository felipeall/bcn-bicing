"""The feeds, and facts about Bicing itself."""

from ...._core.model import SourceModel


class FeedLink(SourceModel):
    name: str
    url: str


class Version(SourceModel):
    version: str
    url: str


class MinutePrice(SourceModel):
    """The price of each ``interval`` minutes, from minute ``start`` to minute ``end``."""

    start: int
    rate: float
    interval: int
    end: int | None = None
