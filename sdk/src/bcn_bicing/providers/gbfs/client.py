from ...core.http import SyncHttp
from .v1.client import GbfsV1Client
from .v2.client import GbfsV2Client
from .v3.client import GbfsV3Client


class GbfsClient:
    """Bicing's feeds in the open GBFS standard, in every version it offers."""

    def __init__(self, http: SyncHttp) -> None:
        self.v3 = GbfsV3Client(http)
        self.v2 = GbfsV2Client(http)
        self.v1 = GbfsV1Client(http)
