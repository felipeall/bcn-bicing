"""Stands in for Bicing, SMOU and the assistant's app. Account answers are invented."""

import asyncio
import json
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import httpx
from fastmcp import Client
from mcp.types import TextContent

from bcn_bicing import Session
from bcn_bicing_mcp.accounts import Accounts
from bcn_bicing_mcp.server import create_server
from bcn_bicing_mcp.sessions import MemorySessionStore

# The SDK's saved responses.
FIXTURES = Path(__file__).parents[2] / "sdk" / "tests" / "fixtures"
FEEDS = {"station_information", "station_status", "vehicle_types"}
KEY = "test-api-key"
ME = "person-1"
HERE = {"lat": 41.3979779, "lon": 2.1801069}

PROFILE: dict[str, Any] = {
    "id": 7,
    "username": "private-username",
    "email": "private@example.com",
    "phoneNumber": "private-phone",
    "virtualKey": "private-virtual-key",
    "keys": [{"msnbc": "private-code", "msnemb": "private-code"}],
    "plan": {"id": 8, "planId": 1, "planName": "Tarifa Plana", "status": "Active"},
    "suspended": False,
    "canReserve": True,
    "canRent": True,
    "canRentElectrical": True,
}
TRIP: dict[str, Any] = {
    "tripId": 100,
    "open": False,
    "startTime": "2026-12-05T10:00:00Z",
    "startStationId": 42,
    "endTime": "2026-12-05T10:15:00Z",
    "endStationId": 1,
    "duration": 900,
    "finalPrice": 1.5,
    "bike": {"id": 5, "obcn": "1234", "qrCode": "00aa11bb22", "batteryRsoc": 75.0},
}
RESERVATION = {"reservationId": 9, "stationId": 42, "reservationTtl": 300, "strikes": 0}
TOKEN = {"access_token": "new", "refresh_token": "new-refresh", "expires_in": 86399, "userId": 7}


def make_session(
    expires_in: timedelta = timedelta(hours=5), access_token: str = "access-secret"
) -> Session:
    return Session(
        user_id=7,
        access_token=access_token,
        refresh_token="refresh-secret",
        expires_at=datetime.now(UTC) + expires_in,
    )


class Upstream:
    """Stands in for Bicing and SMOU."""

    def __init__(self) -> None:
        self.requests: list[httpx.Request] = []
        self.answers: dict[str, tuple[int, Any]] = {
            "stats": (200, {"totalTrips": 12, "tripDuration": 3600}),
            "profile": (200, PROFILE),
            "trips": (200, {"tripCount": 1, "trips": [TRIP]}),
            "reservations": (200, [RESERVATION]),
            "token": (200, TOKEN),
        }
        # What reserving answers, or an error that loses the answer. None accepts what was asked.
        self.reserve: tuple[int, Any] | Exception | None = None

    async def handle(self, request: httpx.Request) -> httpx.Response:
        await asyncio.sleep(0)
        self.requests.append(request)
        name = request.url.path.rsplit("/", 1)[-1]
        if request.method == "POST" and name == "reservations":
            if self.reserve is None:
                return httpx.Response(200, json=RESERVATION | json.loads(request.content))
            if isinstance(self.reserve, Exception):
                raise self.reserve
            return httpx.Response(self.reserve[0], json=self.reserve[1])
        if name in self.answers:
            status, answer = self.answers[name]
            return httpx.Response(status, json=answer)
        assert name in FEEDS
        return httpx.Response(200, content=(FIXTURES / f"{name}.json").read_bytes())

    def sent(self, name: str) -> list[httpx.Request]:
        return [r for r in self.requests if r.url.path.endswith(f"/{name}")]


def connect(
    accounts: Accounts, *, person: Callable[[], str] = lambda: ME, **options: Any
) -> Client[Any]:
    return Client(create_server(accounts, person=person), **options)


def call(
    tool: str,
    arguments: dict[str, Any] | None = None,
    *,
    store: MemorySessionStore | None = None,
    api_key: str | None = KEY,
    **options: Any,
) -> tuple[bool, str]:
    """Whether the tool failed, and everything the assistant would read."""

    async def run() -> tuple[bool, str]:
        accounts = Accounts(store or MemorySessionStore({ME: make_session()}), api_key=api_key)
        async with connect(accounts, **options) as client:
            result = await client.call_tool(tool, arguments or {}, raise_on_error=False)
        text = "\n".join(c.text for c in result.content if isinstance(c, TextContent))
        return bool(result.is_error), text

    return asyncio.run(run())
