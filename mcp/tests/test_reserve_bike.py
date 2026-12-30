"""Reserving, with an invented Bicing. The shape of a refusal follows bicing-client's notes."""

import json
from typing import Any

import httpx
import pytest
from mcp_helpers import PROFILE, RESERVATION, Upstream, call
from mcp_types import ElicitRequestFormParams, ElicitResult

from bcn_bicing_mcp.sessions import MemorySessionStore

EBIKE = {"station_id": "1", "bike_type": "ebike"}
# Both ways that an app can be asked: in a new MCP version, and in older ones.
MODES = ["auto", "legacy"]


class App:
    """The assistant's app, where the person answers."""

    def __init__(self, action: str = "accept") -> None:
        self.action = action
        self.questions: list[str] = []

    async def __call__(self, _: Any, params: Any) -> ElicitResult:
        assert isinstance(params, ElicitRequestFormParams)
        self.questions.append(params.message)
        return ElicitResult.model_validate(
            {"action": self.action, "content": {} if self.action == "accept" else None}
        )


def reserve(app: App, arguments: dict[str, Any] = EBIKE, mode: str = "auto") -> tuple[bool, Any]:
    failed, text = call("reserve_bike", arguments, elicitation_callback=app, mode=mode)
    return failed, text if failed else json.loads(text)


def posts(upstream: Upstream) -> list[httpx.Request]:
    return [r for r in upstream.requests if r.method == "POST"]


@pytest.fixture(autouse=True)
def nothing_reserved(upstream: Upstream) -> None:
    upstream.answers["reservations"] = (200, [])


@pytest.mark.parametrize("mode", MODES)
def test_reserves_once_after_the_person_accepts(upstream: Upstream, mode: str) -> None:
    app = App()
    failed, result = reserve(app, mode=mode)
    assert not failed
    assert result["outcome"] == "reserved"
    assert result["reservation"]["seconds_left"] == 300
    assert result["reservation"]["station_id"] == "1"
    assert "Warn" not in result["what_to_do"]
    [request] = posts(upstream)
    assert json.loads(request.content) == {"stationId": 1, "vehicleCategory": "ELECTRICAL_BIKE"}
    [question] = app.questions
    assert "electric bike at GRAN VIA CORTS CATALANES, 760" in question
    assert "cannot be cancelled" in question
    assert "strike" in question


def test_can_reserve_a_mechanical_bike(upstream: Upstream) -> None:
    app = App()
    reserve(app, EBIKE | {"bike_type": "mechanical"})
    assert json.loads(posts(upstream)[0].content)["vehicleCategory"] == "MECHANICAL_BIKE"
    assert "a mechanical bike" in app.questions[0]


@pytest.mark.parametrize("mode", MODES)
@pytest.mark.parametrize(("action", "outcome"), [("decline", "declined"), ("cancel", "closed")])
def test_reserves_nothing_unless_accepted(
    upstream: Upstream, action: str, outcome: str, mode: str
) -> None:
    failed, result = reserve(App(action), mode=mode)
    assert not failed
    assert result["outcome"] == outcome
    assert not posts(upstream)


@pytest.mark.parametrize("mode", MODES)
def test_reserves_nothing_in_an_app_that_cannot_ask(upstream: Upstream, mode: str) -> None:
    with pytest.raises(BaseException) as error:
        call("reserve_bike", EBIKE, mode=mode)
    assert "elicitation" in repr(error.value)
    assert not posts(upstream)


@pytest.mark.parametrize(
    ("name", "answer", "expected"),
    [
        ("reservations", [RESERVATION], "already"),
        ("profile", PROFILE | {"canReserve": False}, "cannot reserve"),
    ],
)
def test_does_not_ask_when_it_cannot_reserve(
    upstream: Upstream, name: str, answer: Any, expected: str
) -> None:
    upstream.answers[name] = (200, answer)
    app = App()
    failed, text = reserve(app)
    assert failed
    assert expected in text
    assert not app.questions
    assert not posts(upstream)


@pytest.mark.parametrize(
    "arguments", [EBIKE | {"station_id": "999999"}, EBIKE | {"station_id": "1/x"}, {}]
)
def test_rejects_an_unknown_station(upstream: Upstream, arguments: dict[str, Any]) -> None:
    app = App()
    assert reserve(app, arguments)[0]
    assert not app.questions
    assert not posts(upstream)


def test_a_reservation_made_while_the_person_was_reading(upstream: Upstream) -> None:
    class SlowApp(App):
        async def __call__(self, context: Any, params: Any) -> ElicitResult:
            upstream.answers["reservations"] = (200, [RESERVATION])
            return await super().__call__(context, params)

    failed, text = reserve(SlowApp())
    assert failed
    assert "already" in text
    assert not posts(upstream)


def test_asks_nothing_before_smou_is_connected(upstream: Upstream) -> None:
    app = App()
    failed, text = call("reserve_bike", EBIKE, store=MemorySessionStore(), elicitation_callback=app)
    assert failed
    assert "not connected" in text
    assert not app.questions
    assert not upstream.requests


def test_warns_when_bicing_answers_with_another_station(upstream: Upstream) -> None:
    upstream.reserve = (200, RESERVATION | {"stationId": 42})
    _, result = reserve(App())
    assert result["outcome"] == "reserved"
    assert "asked for station 1" in result["what_to_do"]
    assert "station 42" in result["what_to_do"]
    assert len(posts(upstream)) == 1


def test_reports_a_refusal(upstream: Upstream) -> None:
    upstream.reserve = (200, {"stationId": 1, "status": "ABORTED"})
    _, result = reserve(App())
    assert result["outcome"] == "refused"
    assert len(posts(upstream)) == 1


@pytest.mark.parametrize(
    "answer",
    [
        (200, {"stationId": 1, "status": "SOMETHING_NEW"}),
        (200, ["not a reservation"]),
        (500, {}),
        (401, {}),
        httpx.ReadTimeout("lost"),
    ],
)
def test_never_repeats_after_a_doubtful_answer(upstream: Upstream, answer: Any) -> None:
    upstream.reserve = answer
    failed, result = reserve(App())
    assert not failed
    assert result["outcome"] == "unclear"
    assert result["current"] == []
    assert "Do not try again" in result["what_to_do"]
    assert len(posts(upstream)) == 1


def test_says_so_when_it_cannot_check_either(upstream: Upstream) -> None:
    class FailingApp(App):
        async def __call__(self, context: Any, params: Any) -> ElicitResult:
            upstream.reserve = httpx.ReadTimeout("lost")
            return await super().__call__(context, params)

    original = upstream.handle

    async def handle(request: httpx.Request) -> httpx.Response:
        if posts(upstream):
            raise httpx.ConnectError("down")
        return await original(request)

    upstream.handle = handle  # type: ignore[method-assign]
    _, result = reserve(FailingApp())
    assert result["outcome"] == "unclear"
    assert result["current"] is None
