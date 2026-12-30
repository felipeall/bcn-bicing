from ...core.http import AsyncHttp
from .v1.async_client import AsyncGbfsV1Client
from .v2.async_client import AsyncGbfsV2Client
from .v3.async_client import AsyncGbfsV3Client


class AsyncGbfsClient:
    """Bicing's feeds in the open GBFS standard, in every version it offers."""

    def __init__(self, http: AsyncHttp) -> None:
        self.v3 = AsyncGbfsV3Client(http)
        self.v2 = AsyncGbfsV2Client(http)
        self.v1 = AsyncGbfsV1Client(http)
