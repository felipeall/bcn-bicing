from base64 import b64encode
from urllib.parse import parse_qs

import httpx
import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app
from tests.conftest import FakeUpstream

URL = "/api/v1/me"


def basic(credentials: str) -> dict[str, str]:
    return {"Authorization": f"Basic {b64encode(credentials.encode()).decode()}"}


LOGIN = basic("me@example.com:hunter2")


def test_signs_in_and_reads_the_account(account: TestClient, fake: FakeUpstream) -> None:
    response = account.get(URL, headers=LOGIN)
    assert response.status_code == 200
    assert response.json() == {"can_reserve": True, "can_rent": True, "can_rent_electrical": None}
    assert response.headers["cache-control"] == "no-store"

    login, profile = fake.requests
    assert login.url.path.endswith("/oauth/token")
    assert login.headers["authorization"] == basic("web:secret")["Authorization"]
    assert login.headers["x-app-version"] == "zu_smou-6.0.0"
    assert parse_qs(login.content.decode()) == {
        "grant_type": ["password"],
        "client_id": ["web"],
        "username": ["me@example.com"],
        "password": ["hunter2"],
    }
    assert profile.headers["authorization"] == "Bearer access-1"
    assert profile.headers["x-api-key"] == "api-key"


def test_passwords_can_have_any_character(account: TestClient, fake: FakeUpstream) -> None:
    assert account.get(URL, headers=basic("me@example.com:ñ:€ ")).status_code == 200
    assert parse_qs(fake.requests[0].content.decode())["password"] == ["ñ:€ "]


@pytest.mark.parametrize(
    "headers",
    [
        {},
        {"Authorization": "Bearer made-up"},
        {"Authorization": "Basic !"},
        {"Authorization": "Basic /w=="},
        basic("no separator"),
    ],
)
def test_needs_an_email_and_password(
    account: TestClient, fake: FakeUpstream, headers: dict[str, str]
) -> None:
    response = account.get(URL, headers=headers)
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Basic"
    assert fake.requests == []


def test_wrong_password_is_401_with_smou_reason(account: TestClient, fake: FakeUpstream) -> None:
    fake.answer("/oauth/token", 404, {"errorCode": "error_201", "message": "Invalid user"})
    response = account.get(URL, headers=LOGIN)
    assert response.status_code == 401
    assert response.json() == {"detail": "SMOU answered 404 (error_201: Invalid user)."}
    assert len(fake.requests) == 1


@pytest.mark.parametrize("path", ["/oauth/token", "/profile"])
@pytest.mark.parametrize(("upstream", "status"), [(429, 429), (408, 502), (500, 502)])
def test_other_failures_do_not_look_like_a_wrong_password(
    account: TestClient, fake: FakeUpstream, path: str, upstream: int, status: int
) -> None:
    fake.answer(path, upstream)
    assert account.get(URL, headers=LOGIN).status_code == status


def test_a_refused_bicing_key_is_not_a_wrong_password(
    account: TestClient, fake: FakeUpstream
) -> None:
    fake.answer("/profile", 401, {"code": "INVALID_API_KEY", "message": "invalid api key"})
    response = account.get(URL, headers=LOGIN)
    assert response.status_code == 502
    assert "INVALID_API_KEY" in response.json()["detail"]


@pytest.mark.parametrize(
    ("error", "status"), [(httpx.ReadTimeout("slow"), 504), (httpx.ConnectError("down"), 502)]
)
def test_failures_are_never_retried(
    account: TestClient, fake: FakeUpstream, error: Exception, status: int
) -> None:
    def fail(request: httpx.Request) -> httpx.Response:
        raise error

    fake.answers["/oauth/token"] = fail
    assert account.get(URL, headers=LOGIN).status_code == status
    assert len(fake.requests) == 1


def test_nested_smou_errors_are_left_out(account: TestClient, fake: FakeUpstream) -> None:
    fake.answer("/oauth/token", 400, {"code": 7, "message": {"email": "private@example.com"}})
    assert account.get(URL, headers=LOGIN).json()["detail"] == "SMOU answered 400 (7)."


def test_docs_ask_for_an_email_and_password(account: TestClient) -> None:
    api = account.get("/api/v1/openapi.json").json()
    assert api["components"]["securitySchemes"]["SMOU"]["scheme"] == "basic"
    assert api["paths"][URL]["get"]["security"] == [{"SMOU": []}]


def test_docs_list_the_account_first(account: TestClient) -> None:
    assert next(iter(account.get("/api/v1/openapi.json").json()["paths"])) == URL


def test_off_by_default() -> None:
    client = TestClient(create_app(Settings(_env_file=None, BICING_API_KEY="")))
    assert client.get(URL, headers=LOGIN).status_code == 404
    assert URL not in client.get("/api/v1/openapi.json").json()["paths"]


def test_other_websites_cannot_read_the_account(account: TestClient) -> None:
    origin = {"Origin": "https://example.com"}
    preflight = account.options(URL, headers=origin | {"Access-Control-Request-Method": "GET"})
    for response in (account.get(URL, headers=origin | LOGIN), preflight):
        assert "access-control-allow-origin" not in response.headers
        assert response.headers["cache-control"] == "no-store"
