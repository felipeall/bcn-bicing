"""What an assistant learns about the pages it sent the person to."""

import asyncio
import json
from collections.abc import Callable
from types import SimpleNamespace
from typing import Any

import pytest
from hosted_helpers import PUBLIC, Hosted, make_token, page_token, send, use
from mcp_helpers import RESERVATION, Upstream, make_session
from redis.exceptions import RedisError

from bcn_bicing_mcp import visits

PAGE = make_token(client_id="c1")
EBIKE = {"station_id": "1", "bike_type": "ebike"}


class Clock(SimpleNamespace):
    """Time that passes only when somebody sleeps."""

    now = 1_000_000.0

    def time(self) -> float:
        return self.now

    monotonic = time

    async def sleep(self, seconds: float) -> None:
        self.now += seconds
        await asyncio.sleep(0)


@pytest.fixture
def clock(monkeypatch: pytest.MonkeyPatch) -> Clock:
    clock = Clock()
    monkeypatch.setattr(visits, "time", clock)
    monkeypatch.setattr(visits, "asyncio", clock)
    return clock


@pytest.fixture(autouse=True)
def nothing_reserved(upstream: Upstream) -> None:
    upstream.answers["reservations"] = (200, [])


async def link(person: str = "alice") -> str:
    """The ID of a page that waits for this person to confirm a reservation."""
    assert (await send("GET", None, "/reserve")).is_success
    session = make_session().model_dump_json()
    assert (await send("PUT", page_token(person), content=session)).is_success
    result = json.loads((await use(make_token(person), "reserve_bike", EBIKE))[1])
    page = result["page_id"]
    assert result["confirm_at"] == f"{PUBLIC}/reserve?id={page}"
    assert f'wait_for_page with page_id "{page}"' in result["what_to_do"]
    return str(page)


async def wait(page: str, person: str = "alice") -> dict[str, Any]:
    failed, text = await use(make_token(person), "wait_for_page", {"page_id": page})
    assert not failed, text
    found: dict[str, Any] = json.loads(text)
    return found


async def still_open(page: str, token: str | None = PAGE) -> int:
    return (await send("POST", token, f"/pages/open?id={page}")).status_code


def test_waits_while_the_person_decides(hosted: Hosted, clock: Clock) -> None:
    async def work() -> None:
        page = await link()
        started = clock.now
        found = await wait(page)
        assert (found["outcome"], clock.now - started) == ("waiting", visits.WAIT_SECONDS)
        assert "not opened the page yet" in found["what_to_do"]

    hosted.run(work)


def test_an_open_page_is_not_a_closed_one(
    hosted: Hosted, clock: Clock, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def work() -> None:
        page = await link()

        async def sleep(seconds: float) -> None:
            clock.now += seconds
            await visits.Visits(hosted.redis()).still_open("alice", page)

        monkeypatch.setattr(visits, "asyncio", SimpleNamespace(sleep=sleep))
        assert await still_open(page) == 204
        found = await wait(page)
        assert found["outcome"] == "waiting"
        assert "has the page open" in found["what_to_do"]

    hosted.run(work)


def test_closing_the_window(hosted: Hosted, upstream: Upstream, clock: Clock) -> None:
    async def work() -> None:
        page = await link()
        await still_open(page)
        started = clock.now
        found = await wait(page)
        assert found["outcome"] == "closed"
        assert "Nothing was reserved" in found["what_to_do"]
        assert clock.now - started < 15
        # They open it again, and confirm.
        await still_open(page)
        assert (await send("POST", PAGE, f"/reservation?id={page}")).is_success
        assert (await wait(page))["outcome"] == "reserved"

    hosted.run(work)
    assert len([r for r in upstream.sent("reservations") if r.method == "POST"]) == 1


@pytest.mark.parametrize("opened", [True, False])
def test_taking_too_long(hosted: Hosted, clock: Clock, opened: bool) -> None:
    async def work() -> None:
        page = await link()
        clock.now += 299
        if opened:
            await still_open(page)
        assert (await wait(page))["outcome"] == "expired"

    hosted.run(work)


def test_declining(hosted: Hosted) -> None:
    async def work() -> None:
        page = await link()
        await send("DELETE", PAGE, f"/reservation?id={page}")
        assert (await wait(page))["outcome"] == "declined"

    hosted.run(work)


@pytest.mark.parametrize(
    ("answer", "outcome"),
    [
        (None, "reserved"),
        ((200, {"stationId": 1, "status": "ABORTED"}), "refused"),
        ((500, {}), "unclear"),
    ],
)
def test_confirming(
    hosted: Hosted, upstream: Upstream, clock: Clock, answer: Any, outcome: str
) -> None:
    upstream.reserve = answer

    async def work() -> dict[str, Any]:
        page = await link()
        await send("POST", PAGE, f"/reservation?id={page}")
        # Closing the page, or declining on another copy of it, changes nothing.
        await still_open(page)
        await send("DELETE", PAGE, f"/reservation?id={page}")
        clock.now += 60
        return await wait(page)

    found = hosted.run(work)
    assert found["outcome"] == outcome
    if outcome == "reserved":
        assert found["reservation"]["seconds_left"] == 240


def in_the_way(upstream: Upstream) -> None:
    upstream.answers["reservations"] = (200, [RESERVATION])


def down(upstream: Upstream) -> None:
    upstream.answers["profile"] = (500, {})


@pytest.mark.parametrize(
    ("happens", "reason"), [(in_the_way, "a reservation already"), (down, "not answering")]
)
def test_confirming_when_nothing_can_be_sent(
    hosted: Hosted, upstream: Upstream, happens: Callable[[Upstream], None], reason: str
) -> None:
    async def work() -> dict[str, Any]:
        page = await link()
        happens(upstream)
        assert (await send("POST", PAGE, f"/reservation?id={page}")).status_code == 409
        return await wait(page)

    found = hosted.run(work)
    assert found["outcome"] == "failed"
    assert reason in found["what_to_do"]
    assert not [r for r in upstream.sent("reservations") if r.method == "POST"]


def test_a_lost_result(hosted: Hosted, clock: Clock) -> None:
    async def work() -> None:
        page = await link()
        await visits.Visits(hosted.redis()).reserving("alice", page)
        assert "has not answered yet" in (await wait(page))["what_to_do"]
        clock.now += 60
        assert (await wait(page))["outcome"] == "unclear"

    hosted.run(work)


def test_connecting(hosted: Hosted, clock: Clock) -> None:
    async def work() -> None:
        await send("GET", None, "/connect")
        failed, text = await use(make_token(), "ride_stats")
        assert failed
        assert f"{PUBLIC}/connect" in text
        assert 'wait_for_page with page_id "connect"' in text
        await still_open("connect")
        left = await wait("connect")
        assert left["outcome"] == "closed"
        assert "SMOU was not connected" in left["what_to_do"]

        assert (
            await send("PUT", PAGE, content=make_session().model_dump_json())
        ).status_code == 204
        assert (await wait("connect"))["outcome"] == "connected"
        assert (await send("DELETE", PAGE)).status_code == 204
        assert (await wait("connect"))["outcome"] == "disconnected"

        # Being asked again starts over.
        await use(make_token(), "ride_stats")
        assert (await wait("connect"))["outcome"] == "waiting"

    hosted.run(work)


def test_only_for_the_same_person_and_from_the_page(hosted: Hosted, clock: Clock) -> None:
    async def work() -> None:
        page = await link()
        await link("bob")
        failed, text = await use(make_token("bob"), "wait_for_page", {"page_id": page})
        assert failed
        assert "no page with this ID" in text
        # An assistant cannot say that the page is open, and nobody can for somebody else.
        assert await still_open(page, make_token()) == 403
        assert await still_open(page, None) == 401
        assert await still_open(page, make_token("bob", client_id="c1")) == 204
        assert "not opened" in (await wait(page))["what_to_do"]

    hosted.run(work)


def test_a_result_that_cannot_be_kept_does_not_hide_the_reservation(
    hosted: Hosted, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def work() -> None:
        page = await link()
        original = visits.Visits._note

        async def note(self: Any, person: str, page: str, **fields: str) -> None:
            if "result" in fields:
                raise RedisError
            await original(self, person, page, **fields)

        monkeypatch.setattr(visits.Visits, "_note", note)
        answer = await send("POST", PAGE, f"/reservation?id={page}")
        assert answer.json()["message"].startswith("Reserved.")

    hosted.run(work)
