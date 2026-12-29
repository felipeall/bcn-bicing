from ..._core.http import SyncHttp
from .v1._section import GbfsV1
from .v2._section import GbfsV2
from .v3._section import GbfsV3


class Gbfs:
    """Bicing's feeds in the open GBFS standard, in every version it offers."""

    def __init__(self, http: SyncHttp) -> None:
        self.v3 = GbfsV3(http)
        self.v2 = GbfsV2(http)
        self.v1 = GbfsV1(http)
