"""The base of every section of a client."""

from .http import AsyncHttp, SyncHttp


class Section:
    def __init__(self, http: SyncHttp) -> None:
        self._http = http


class AsyncSection:
    def __init__(self, http: AsyncHttp) -> None:
        self._http = http
