"""The tools that read, called through MCP."""

import asyncio
import json
import logging
from datetime import datetime, timedelta
from functools import partial
from typing import Any
from urllib.parse import parse_qs

import pytest
from mcp_helpers import FEEDS, HERE, KEY, ME, Upstream, call, connect, make_session

from bcn_bicing_mcp.accounts import Accounts
from bcn_bicing_mcp.sessions import MemorySessionStore


def test_says_which_tools_only_read() -> None:
    async def list_tools() -> dict[str, bool | None]:
        async with connect(Accounts(MemorySessionStore())) as client:
            tools = await client.list_tools()
        return {t.name: t.annotations.read_only_hint if t.annotations else None for t in tools}

    assert asyncio.run(list_tools()) == {
        "nearest_stations": True,
        "ride_stats": True,
        "account_status": True,
        "trips": True,
        "open_trips": True,
        "reservations": True,
        "reserve_bike": False,
    }


def test_nearest_stations(upstream: Upstream) -> None:
    failed, text = call("nearest_stations", HERE | {"k": 2}, store=MemorySessionStore())
    assert not failed
    answer = json.loads(text)
    first = answer["stations"][0]
    assert len(answer["stations"]) == 2
    assert (first["distance_m"], first["station"]["id"]) == (0, "1")
    assert first["station"]["bikes"]["ebike"] == 9
    assert datetime.fromisoformat(answer["fetched_at"]).tzinfo


def test_nearest_stations_in_service(upstream: Upstream) -> None:
    _, text = call("nearest_stations", HERE | {"k": 50, "status": "in_service"})
    found = {s["station"]["id"] for s in json.loads(text)["stations"]}
    assert len(found) == 6
    assert found.isdisjoint({"56", "246"})


def test_the_location_is_not_sent_to_bicing(upstream: Upstream) -> None:
    call("nearest_stations", HERE)
    assert {r.url.path.rsplit("/", 1)[-1] for r in upstream.requests} == FEEDS
    assert all(not r.url.query and not r.content for r in upstream.requests)


@pytest.mark.parametrize(
    "arguments", [{}, {"lat": 91, "lon": 2}, HERE | {"k": 0}, HERE | {"status": "working"}]
)
def test_rejects_invalid_arguments(upstream: Upstream, arguments: dict[str, Any]) -> None:
    failed, _ = call("nearest_stations", arguments)
    assert failed
    assert not upstream.requests


@pytest.mark.parametrize(
    ("tool", "expected"),
    [
        ("ride_stats", '"total_trips":12'),
        ("account_status", '"can_reserve":true'),
        ("trips", '"start_station_id":"42"'),
        ("open_trips", '"city_bike_number":"1234"'),
        ("reservations", '"accepted":true'),
    ],
)
def test_account_tools(upstream: Upstream, tool: str, expected: str) -> None:
    failed, text = call(tool)
    assert not failed, text
    assert expected in text
    [request] = upstream.requests
    assert request.method == "GET"
    assert request.headers["authorization"] == "Bearer access-secret"
    assert ("x-api-key" in request.headers) == (tool != "ride_stats")


@pytest.mark.parametrize("tool", ["account_status", "trips", "open_trips"])
def test_leaves_out_private_details(upstream: Upstream, tool: str) -> None:
    _, text = call(tool)
    assert "private" not in text
    assert "00aa11bb22" not in text


@pytest.mark.parametrize(
    ("tool", "name"),
    [("trips", "trips"), ("open_trips", "trips"), ("reservations", "reservations")],
)
def test_says_when_there_is_nothing_to_list(upstream: Upstream, tool: str, name: str) -> None:
    upstream.answers["trips"] = (200, {"tripCount": 0, "trips": []})
    upstream.answers["reservations"] = (200, [])
    failed, text = call(tool)
    assert not failed
    assert json.loads(text) == {name: []}


def test_trips_passes_on_the_period_and_page(upstream: Upstream) -> None:
    call("trips", {"period": "lastmonth", "page": 2})
    assert dict(upstream.requests[0].url.params) == {"period": "lastmonth", "page": "2"}


def test_without_a_session(upstream: Upstream) -> None:
    failed, text = call("trips", store=MemorySessionStore())
    assert failed
    assert "not connected" in text
    assert not upstream.requests


def test_without_the_api_key(upstream: Upstream) -> None:
    failed, text = call("trips", api_key=None)
    assert failed
    assert "API key" in text
    assert not upstream.requests
    assert not call("ride_stats", api_key=None)[0]


@pytest.mark.parametrize(
    ("status", "expected"),
    [(401, "connect it again"), (403, "must replace it"), (500, "not answering")],
)
def test_explains_a_failure(upstream: Upstream, status: int, expected: str) -> None:
    upstream.answers["profile"] = (status, {"message": "secret detail"})
    failed, text = call("account_status")
    assert failed
    assert expected in text
    assert "secret" not in text


def test_refreshes_an_expired_session_and_keeps_it(upstream: Upstream) -> None:
    store = MemorySessionStore({ME: make_session(timedelta(seconds=-1))})
    assert not call("trips", store=store)[0]
    [refresh] = upstream.sent("token")
    assert parse_qs(refresh.content.decode())["refresh_token"] == ["refresh-secret"]
    assert upstream.sent("trips")[0].headers["authorization"] == "Bearer new"

    assert not call("trips", store=store)[0]
    assert len(upstream.sent("token")) == 1


def test_simultaneous_calls_refresh_once(upstream: Upstream) -> None:
    async def run() -> None:
        accounts = Accounts(
            MemorySessionStore({ME: make_session(timedelta(seconds=-1))}), api_key=KEY
        )
        async with connect(accounts) as client:
            await asyncio.gather(*(client.call_tool("trips", {}) for _ in range(5)))

    asyncio.run(run())
    assert len(upstream.sent("token")) == 1
    assert len(upstream.sent("trips")) == 5


def test_a_session_that_cannot_be_refreshed(upstream: Upstream) -> None:
    upstream.answers["token"] = (500, {"errorCode": "error_501"})
    store = MemorySessionStore({ME: make_session(timedelta(seconds=-1))})
    failed, text = call("trips", store=store)
    assert failed
    assert "connect it again" in text
    assert not upstream.sent("trips")


def test_does_not_log_addresses(upstream: Upstream, caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.INFO):
        call("trips", {"period": "lastmonth"})
    assert "lastmonth" not in caplog.text
    assert "publicbikesystem" not in caplog.text


def test_each_person_uses_their_own_session(upstream: Upstream) -> None:
    async def run() -> None:
        store = MemorySessionStore({name: make_session(access_token=name) for name in ("a", "b")})
        accounts = Accounts(store, api_key=KEY)
        for name in ("a", "b", "stranger"):
            async with connect(accounts, person=partial(str, name)) as client:
                result = await client.call_tool("trips", {}, raise_on_error=False)
                assert result.is_error == (name == "stranger")

    asyncio.run(run())
    assert [r.headers["authorization"] for r in upstream.requests] == ["Bearer a", "Bearer b"]
