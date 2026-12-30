"""The base of every provider's client."""

from .http import AsyncHttp, SyncHttp


class ProviderClient:
    def __init__(self, http: SyncHttp) -> None:
        self._http = http


class AsyncProviderClient:
    def __init__(self, http: AsyncHttp) -> None:
        self._http = http
