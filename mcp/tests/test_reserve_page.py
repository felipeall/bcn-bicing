"""Confirming on the server's page, for apps such as Muse that cannot ask the person."""

import asyncio
import json
from typing import Any
from urllib.parse import urlsplit

import httpx2
import pytest
from hosted_helpers import AUTHKIT, PUBLIC, Hosted, make_token, page_config, send, use
from mcp_helpers import RESERVATION, Upstream, make_session

EBIKE = {"station_id": "1", "bike_type": "ebike"}
# The login service gives the pages' app this ID.
PAGE = {"client_id": "c1"}


@pytest.fixture(autouse=True)
def nothing_reserved(upstream: Upstream) -> None:
    upstream.answers["reservations"] = (200, [])


def reserving(upstream: Upstream) -> list[Any]:
    return [json.loads(r.content) for r in upstream.sent("reservations") if r.method == "POST"]


async def ask_for_link(person: str = "alice", **options: Any) -> str:
    """What Muse does. Returns the part of the link that the page sends back."""
    session = make_session().model_dump_json()
    assert (await send("PUT", make_token(person), content=session)).status_code == 204
    failed, text = await use(make_token(person), "reserve_bike", EBIKE, **options)
    assert not failed, text
    result = json.loads(text)
    assert result["outcome"] == "needs_confirmation"
    assert "never open it for them" in result["what_to_do"]
    link = urlsplit(result["confirm_at"])
    assert f"{link.scheme}://{link.netloc}{link.path}" == f"{PUBLIC}/reserve"
    return f"/reservation?{link.query}"


@pytest.mark.parametrize("options", [{}, {"mode": "legacy"}])
def test_reserves_once_the_person_confirms(
    hosted: Hosted, upstream: Upstream, options: Any
) -> None:
    async def work() -> None:
        link = await ask_for_link(**options)
        token = make_token(**PAGE)
        shown = await send("GET", token, link)
        assert "an electric bike at GRAN VIA CORTS CATALANES, 760" in shown.json()["question"]
        assert "strike" in shown.json()["question"]
        assert not reserving(upstream)

        done = await send("POST", token, link)
        assert done.json() == {"message": "Reserved. You have 5 min 0 s."}
        assert reserving(upstream) == [{"stationId": 1, "vehicleCategory": "ELECTRICAL_BIKE"}]
        assert (await send("POST", token, link)).status_code == 404
        assert (await send("GET", token, link)).status_code == 404

    hosted.run(work)
    assert len(reserving(upstream)) == 1


def test_an_assistant_cannot_confirm_with_its_own_token(hosted: Hosted, upstream: Upstream) -> None:
    async def work() -> None:
        link = await ask_for_link()
        for token in (make_token(), make_token(client_id=None), make_token(client_id="c2")):
            for method in ("GET", "POST", "DELETE"):
                assert (await send(method, token, link)).status_code == 403
        assert (await send("POST", None, link)).status_code == 401
        assert not reserving(upstream)
        # The link still works for the person.
        assert (await send("GET", make_token(**PAGE), link)).is_success

    hosted.run(work)


def test_a_link_is_for_one_person(hosted: Hosted, upstream: Upstream) -> None:
    async def work() -> None:
        link = await ask_for_link()
        await ask_for_link("bob")
        for method in ("GET", "POST"):
            assert (await send(method, make_token("bob", **PAGE), link)).status_code == 404
        stranger = await send("POST", make_token("stranger", **PAGE), link)
        assert stranger.status_code == 403
        await send("DELETE", make_token("bob", **PAGE), link)
        assert (await send("GET", make_token(**PAGE), link)).is_success

    hosted.run(work)
    assert not reserving(upstream)


def test_pressing_twice_reserves_once(hosted: Hosted, upstream: Upstream) -> None:
    async def work() -> list[int]:
        link = await ask_for_link()
        token = make_token(**PAGE)
        answers = await asyncio.gather(*(send("POST", token, link) for _ in range(5)))
        return sorted(answer.status_code for answer in answers)

    assert hosted.run(work) == [200, 404, 404, 404, 404]
    assert len(reserving(upstream)) == 1


def test_declining_uses_up_the_link(hosted: Hosted, upstream: Upstream) -> None:
    async def work() -> None:
        link = await ask_for_link()
        token = make_token(**PAGE)
        assert (await send("DELETE", token, link)).status_code == 204
        assert (await send("POST", token, link)).status_code == 404
        assert (await send("POST", token, "/reservation")).status_code == 404

    hosted.run(work)
    assert not reserving(upstream)


def test_a_link_lasts_as_long_as_a_confirmation(hosted: Hosted) -> None:
    async def work() -> None:
        await ask_for_link()
        [key] = await hosted.redis().keys("reservation:*")
        assert 290 < await hosted.redis().ttl(key) <= 300

    hosted.run(work)


def test_checks_again_when_the_person_confirms(hosted: Hosted, upstream: Upstream) -> None:
    async def work() -> httpx2.Response:
        link = await ask_for_link()
        upstream.answers["reservations"] = (200, [RESERVATION])
        return await send("POST", make_token(**PAGE), link)

    refused = hosted.run(work)
    assert refused.status_code == 409
    assert "already" in refused.json()["error"]
    assert not reserving(upstream)


@pytest.mark.parametrize(
    ("answer", "expected"),
    [
        ((200, {"stationId": 1, "status": "ABORTED"}), "nothing is reserved"),
        ((500, {}), "may be reserved"),
        ((200, RESERVATION | {"stationId": 42}), "Warning: Bicing answered with station 42"),
    ],
)
def test_says_what_happened(hosted: Hosted, upstream: Upstream, answer: Any, expected: str) -> None:
    upstream.reserve = answer

    async def work() -> httpx2.Response:
        return await send("POST", make_token(**PAGE), await ask_for_link())

    assert expected in hosted.run(work).json()["message"]
    assert len(reserving(upstream)) == 1


def test_account_tools_turned_off_later(hosted: Hosted, upstream: Upstream) -> None:
    async def work() -> int:
        link = await ask_for_link()
        async with hosted.running(ACCOUNT_TOOLS=False):
            return (await send("POST", make_token(**PAGE), link)).status_code

    assert hosted.run(work) == 403
    assert not reserving(upstream)


def test_the_page(hosted: Hosted) -> None:
    async def work() -> httpx2.Response:
        async with httpx2.AsyncClient() as http:
            return await http.get(f"{PUBLIC}/reserve?id=x")

    page = hosted.run(work)
    login = page_config(page)["login"]
    assert login["redirect_uri"] == f"{PUBLIC}/reserve"
    assert login["address"] == f"{AUTHKIT}/oauth2/authorize"
    # It has no reason to reach SMOU.
    assert "connect-src 'self';" in page.headers["content-security-policy"]
