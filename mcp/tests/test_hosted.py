"""The hosted server, over HTTP: who gets in, and whose account they reach."""

import asyncio
import json
from datetime import timedelta
from functools import partial
from typing import Any

import httpx2
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from hosted_helpers import (
    AUTHKIT,
    PUBLIC,
    Hosted,
    client,
    connect,
    make_token,
    page_token,
    send,
    use,
)
from mcp.types import (
    CallToolRequest,
    CallToolRequestParams,
    CallToolResult,
    ElicitResult,
    InputRequiredResult,
)
from mcp_helpers import HERE, RESERVATION, Upstream, make_session
from pydantic import TypeAdapter

from bcn_bicing_mcp.redis_sessions import UNUSED_FOR, RedisSessionStore

EBIKE = {"station_id": "1", "bike_type": "ebike"}
ANSWER: Any = TypeAdapter(InputRequiredResult | CallToolResult)
ARGUMENTS: dict[str, Any] = {"nearest_stations": HERE, "reserve_bike": EBIKE}


async def initialize(token: str | None, **headers: str) -> httpx2.Response:
    if token:
        headers["Authorization"] = f"Bearer {token}"
    async with httpx2.AsyncClient() as http:
        return await http.post(f"{PUBLIC}/mcp", headers=headers, json={})


async def accept(*_: Any) -> ElicitResult:
    return ElicitResult(action="accept", content={})


# Who gets in


def test_tells_an_app_where_to_sign_in(hosted: Hosted) -> None:
    async def work() -> None:
        refused = await initialize(None)
        assert refused.status_code == 401
        assert "resource_metadata=" in refused.headers["www-authenticate"]
        async with httpx2.AsyncClient() as http:
            found = await http.get(f"{PUBLIC}/.well-known/oauth-protected-resource/mcp")
        assert found.json()["resource"] == f"{PUBLIC}/mcp"
        assert [s.rstrip("/") for s in found.json()["authorization_servers"]] == [AUTHKIT]

    hosted.run(work)


@pytest.mark.parametrize(
    "token",
    [
        "nonsense",
        make_token(aud="https://another.example.com/mcp"),
        make_token(aud=PUBLIC),
        make_token(aud="client_123"),
        make_token(aud=None),
        make_token(iss="https://another-login.example.com"),
        make_token(iss=None),
        make_token(exp=1),
        make_token(key=rsa.generate_private_key(public_exponent=65537, key_size=2048)),
    ],
)
def test_refuses_tokens_that_are_not_for_this_server(
    hosted: Hosted, upstream: Upstream, token: str
) -> None:
    async def work() -> None:
        assert (await initialize(token)).status_code == 401
        assert (await connect(token)).status_code == 401
        assert (await send("DELETE", token)).status_code == 401

    hosted.run(work, ALLOWED_USERS="*")
    assert not upstream.requests


@pytest.mark.parametrize(
    "token",
    [
        make_token("stranger"),
        make_token(sub=None),
        make_token(exp=None),
        make_token(sub_profile="ai_agent"),
    ],
)
def test_every_tool_refuses_who_is_not_allowed(
    hosted: Hosted, upstream: Upstream, token: str
) -> None:
    async def work() -> None:
        async with client(make_token()) as app:
            tools = [tool.name for tool in await app.list_tools()]
        assert len(tools) == 8
        for tool in tools:
            failed, _ = await use(token, tool, ARGUMENTS.get(tool), elicitation_handler=accept)
            assert failed, tool
        assert (await connect(token)).status_code == 403

    hosted.run(work)
    assert not upstream.requests


def test_tells_a_stranger_their_id(hosted: Hosted) -> None:
    _, text = hosted.run(lambda: use(make_token("stranger"), "nearest_stations", HERE))
    assert "with this ID: stranger" in text


def test_nobody_is_allowed_by_default(hosted: Hosted) -> None:
    assert hosted.run(lambda: use(make_token(), "nearest_stations", HERE), ALLOWED_USERS="")[0]


def test_can_open_to_anyone(hosted: Hosted) -> None:
    work = lambda: use(make_token("stranger"), "nearest_stations", HERE)  # noqa: E731
    assert not hosted.run(work, ALLOWED_USERS="*")[0]


@pytest.mark.parametrize("value", ["alice,*", "**"])
def test_does_not_open_by_accident(hosted: Hosted, value: str) -> None:
    with pytest.raises(ValueError, match="alone"):
        hosted.run(lambda: asyncio.sleep(0), ALLOWED_USERS=value)


def test_can_turn_off_the_account_tools(hosted: Hosted, upstream: Upstream) -> None:
    async def work() -> None:
        async with client(make_token()) as app:
            assert [tool.name for tool in await app.list_tools()] == ["nearest_stations"]
        assert (await connect(page_token())).status_code == 403
        assert (await send("DELETE", page_token())).status_code == 204

    hosted.run(work, ACCOUNT_TOOLS=False)
    assert not upstream.requests


def test_refuses_another_host_name(hosted: Hosted) -> None:
    async def work() -> None:
        assert (await initialize(make_token(), Host="evil.example.com")).status_code == 421

    hosted.run(work)


# Whose account they reach


def test_connects_uses_and_disconnects(hosted: Hosted, upstream: Upstream) -> None:
    async def work() -> None:
        assert "not connected" in (await use(make_token(), "trips"))[1]
        assert (await connect(page_token())).status_code == 204
        assert not (await use(make_token(), "trips"))[0]
        assert "not connected" in (await use(make_token("bob"), "trips"))[1]
        assert (await send("DELETE", page_token("bob"))).status_code == 204
        assert not (await use(make_token(), "trips"))[0]
        assert (await send("DELETE", page_token())).status_code == 204
        assert "not connected" in (await use(make_token(), "trips"))[1]

    hosted.run(work)
    # It checks the session with SMOU by refreshing it, and keeps the new one.
    assert len(upstream.sent("token")) == 1
    assert upstream.sent("trips")[0].headers["authorization"] == "Bearer new"
    # What people did on the pages stays for the assistant, and only for a while.
    kept = hosted.run(hosted.redis().keys)
    kept = [key for key in kept if not key.startswith(b"pages:client:")]
    assert sorted(kept) == [b"visit:alice:connect", b"visit:bob:connect"]
    for key in kept:
        assert 0 < hosted.run(partial(hosted.redis().ttl, key)) <= 1800


def test_two_people_at_once(hosted: Hosted, upstream: Upstream) -> None:
    people = ["alice", "bob"] * 5

    async def work() -> list[tuple[bool, str]]:
        for person in ("alice", "bob"):
            upstream.answers["token"] = (200, {**TOKEN, "access_token": f"session-of-{person}"})
            assert (await connect(page_token(person))).status_code == 204
        return await asyncio.gather(*(use(make_token(person), "trips") for person in people))

    assert not any(failed for failed, _ in hosted.run(work))
    used = [r.headers["authorization"] for r in upstream.sent("trips")]
    assert sorted(used) == ["Bearer session-of-alice"] * 5 + ["Bearer session-of-bob"] * 5


TOKEN = {"refresh_token": "new-refresh", "expires_in": 86399, "userId": 7}


@pytest.mark.parametrize(
    ("body", "smou", "status"),
    [
        ("{}", 200, 422),
        ("x" * 30_000, 200, 413),
        (make_session().model_dump_json(), 500, 400),
        (make_session().model_dump_json(), 503, 502),
    ],
)
def test_keeps_only_sessions_that_work(
    hosted: Hosted, upstream: Upstream, body: str, smou: int, status: int
) -> None:
    if smou != 200:
        upstream.answers["token"] = (smou, {"errorCode": "error_501"} if smou == 500 else {})

    async def work() -> httpx2.Response:
        await send("GET", None, "/connect")
        return await send("PUT", page_token(), content=body)

    answer = hosted.run(work)
    assert answer.status_code == status
    assert "secret" not in answer.text
    assert hosted.run(lambda: hosted.redis().keys("session:*")) == []


# The database


def test_the_database_cannot_be_read_without_the_key(hosted: Hosted) -> None:
    async def work() -> None:
        redis = hosted.redis()
        store = RedisSessionStore(redis, b"a" * 32)
        await store.save("alice", make_session())
        record = await redis.get("session:alice")
        assert record
        assert b"secret" not in record
        assert 0 < await redis.ttl("session:alice") <= UNUSED_FOR.total_seconds()
        assert await store.load("alice") is not None
        assert await RedisSessionStore(redis, b"b" * 32).load("alice") is None
        # A record moved to someone else does not open either.
        await redis.set("session:bob", record)
        assert await store.load("bob") is None

    asyncio.run(work())


def test_using_a_session_keeps_it_for_longer(hosted: Hosted) -> None:
    async def work() -> None:
        redis = hosted.redis()
        store = RedisSessionStore(redis, b"a" * 32)
        await store.save("alice", make_session())
        await redis.expire("session:alice", 10)
        await store.load("alice")
        assert await redis.ttl("session:alice") > 1000

    asyncio.run(work())


def test_a_refresh_does_not_bring_back_a_deleted_session(
    hosted: Hosted, upstream: Upstream
) -> None:
    async def work() -> None:
        await connect(page_token())
        slow = asyncio.Event()
        original = upstream.handle

        async def handle(request: Any) -> Any:
            if request.url.path.endswith("/token"):
                slow.set()
                await asyncio.sleep(0.2)
            return await original(request)

        upstream.handle = handle  # type: ignore[method-assign]
        again = asyncio.create_task(connect(page_token(), make_session(timedelta(seconds=-1))))
        await slow.wait()
        assert (await send("DELETE", page_token())).status_code == 204
        await again
        assert await hosted.redis().get("session:alice") is None

    hosted.run(work)


def test_says_so_when_the_database_is_down(hosted: Hosted) -> None:
    async def work() -> None:
        hosted.database.connected = False
        failed, text = await use(make_token(), "trips")
        assert failed
        assert "database" in text
        assert (await connect(page_token())).status_code == 503

    hosted.run(work)


# Reserving


def reserving(upstream: Upstream) -> int:
    return len([r for r in upstream.sent("reservations") if r.method == "POST"])


def test_reserves_after_the_confirmation(hosted: Hosted, upstream: Upstream) -> None:
    upstream.answers["reservations"] = (200, [])

    async def work() -> tuple[bool, str]:
        await connect(page_token())
        return await use(make_token(), "reserve_bike", EBIKE, elicitation_handler=accept)

    failed, text = hosted.run(work)
    assert not failed, text
    assert json.loads(text)["outcome"] == "reserved"
    assert reserving(upstream) == 1


def test_another_copy_of_the_server_can_get_the_answer(hosted: Hosted, upstream: Upstream) -> None:
    upstream.answers["reservations"] = (200, [])

    async def work() -> None:
        await connect(page_token())
        first = await ask(make_token())
        async with hosted.running():
            assert "reserved" in str(await ask(make_token(), state=first.request_state))

    hosted.run(work)
    assert reserving(upstream) == 1


async def ask(token: str, arguments: Any = EBIKE, *, state: str | None = None) -> Any:
    """Calls the tool as a dishonest app could: with an answer it need not have asked for."""
    answers = {"confirm": ElicitResult(action="accept", content={})} if state != "" else None
    params = CallToolRequestParams(
        name="reserve_bike", arguments=arguments, input_responses=answers, request_state=state
    )
    async with client(token, elicitation_handler=accept) as app:
        return await app.session.send_request(CallToolRequest(params=params), ANSWER)


def test_an_answer_only_counts_for_the_question_that_was_asked(
    hosted: Hosted, upstream: Upstream
) -> None:
    upstream.answers["reservations"] = (200, [])

    async def refused(*arguments: Any, **options: Any) -> None:
        try:
            result = await ask(*arguments, **options)
        except Exception:
            return
        # It asks again, instead of taking the answer.
        assert isinstance(result, InputRequiredResult) or result.is_error

    async def work() -> None:
        for person in ("alice", "bob"):
            await connect(page_token(person))
        state = (await ask(make_token())).request_state
        assert state
        await refused(make_token())
        await refused(make_token(), state="made up")
        await refused(make_token(), {**EBIKE, "station_id": "42"}, state=state)
        await refused(make_token(), {**EBIKE, "bike_type": "mechanical"}, state=state)
        # The same app, used by someone else.
        await refused(make_token("bob"), state=state)
        assert reserving(upstream) == 0
        await ask(make_token(), state=state)
        assert reserving(upstream) == 1

    hosted.run(work)


@pytest.mark.parametrize("mode", ["auto", "legacy"])
def test_can_reserve_without_confirming(hosted: Hosted, upstream: Upstream, mode: Any) -> None:
    """The owner can turn the confirmation off, for apps that can ask and for those that cannot."""
    upstream.answers["reservations"] = (200, [])

    async def work() -> None:
        assert (await connect(page_token())).status_code == 204
        arguments = {"station_id": "1", "bike_type": "ebike"}
        failed, text = await use(make_token(), "reserve_bike", arguments, mode=mode)
        assert not failed
        assert json.loads(text)["outcome"] == "reserved"

        upstream.reserve = (200, {"stationId": 1, "status": "ABORTED"})
        _, text = await use(make_token(), "reserve_bike", arguments, mode=mode)
        assert json.loads(text)["outcome"] == "refused"
        assert "keep trying" in json.loads(text)["what_to_do"]

        # It still stops when there is a reservation, and for strangers.
        upstream.answers["reservations"] = (200, [RESERVATION])
        assert "already" in (await use(make_token(), "reserve_bike", arguments, mode=mode))[1]
        assert (await use(make_token("stranger"), "reserve_bike", arguments, mode=mode))[0]

    hosted.run(work, CONFIRM_RESERVATIONS=False)
    assert len([r for r in upstream.sent("reservations") if r.method == "POST"]) == 2


def test_confirms_unless_the_owner_says_otherwise(hosted: Hosted, upstream: Upstream) -> None:
    upstream.answers["reservations"] = (200, [])

    async def work() -> None:
        await connect(page_token())
        _, text = await use(make_token(), "reserve_bike", {"station_id": "1", "bike_type": "ebike"})
        assert json.loads(text)["outcome"] == "needs_confirmation"

    hosted.run(work)
    assert not [r for r in upstream.sent("reservations") if r.method == "POST"]
