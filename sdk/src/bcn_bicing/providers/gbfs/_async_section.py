from ..._core.http import AsyncHttp
from .v1._async_section import AsyncGbfsV1
from .v2._async_section import AsyncGbfsV2
from .v3._async_section import AsyncGbfsV3


class AsyncGbfs:
    """Bicing's feeds in the open GBFS standard, in every version it offers."""

    def __init__(self, http: AsyncHttp) -> None:
        self.v3 = AsyncGbfsV3(http)
        self.v2 = AsyncGbfsV2(http)
        self.v1 = AsyncGbfsV1(http)
