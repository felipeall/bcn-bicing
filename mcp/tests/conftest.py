from collections.abc import Iterator

import httpx
import pytest
from hosted_helpers import Hosted
from mcp_helpers import Upstream


@pytest.fixture
def upstream(monkeypatch: pytest.MonkeyPatch) -> Iterator[Upstream]:
    fake = Upstream()

    async def handle(_: object, request: httpx.Request) -> httpx.Response:
        return await fake.handle(request)

    monkeypatch.setattr(httpx.AsyncHTTPTransport, "handle_async_request", handle)
    yield fake


@pytest.fixture
def hosted(monkeypatch: pytest.MonkeyPatch, upstream: Upstream) -> Hosted:
    return Hosted(monkeypatch)
