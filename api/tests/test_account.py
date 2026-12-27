from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient

from app.account import AccessTokens
from tests.conftest import FakeUpstream

URL = "/api/v1/me"
LOGIN = ("me@example.com", "hunter2")
START = datetime(2026, 12, 28, 12, tzinfo=UTC)


def paths(fake: FakeUpstream) -> list[str]:
    return [request.url.path.rsplit("/", 1)[-1] for request in fake.requests]


def test_signs_in_once_for_many_requests(account: TestClient, fake: FakeUpstream) -> None:
    for _ in range(3):
        assert account.get(URL, auth=LOGIN).status_code == 200
    assert paths(fake) == ["token", "profile", "profile", "profile"]


@pytest.mark.parametrize("login", [("me@example.com", "wrong"), ("other@example.com", "hunter2")])
def test_other_credentials_never_reuse_a_sign_in(
    account: TestClient, fake: FakeUpstream, login: tuple[str, str]
) -> None:
    account.get(URL, auth=LOGIN)
    fake.answer("/oauth/token", 404)
    assert account.get(URL, auth=login).status_code == 401
    assert paths(fake) == ["token", "profile", "token"]


@pytest.mark.parametrize("answer", [{}, {"expires_in": "soon"}, {"expires_in": 30}])
def test_does_not_keep_a_token_that_may_have_expired(
    account: TestClient, fake: FakeUpstream, answer: dict[str, object]
) -> None:
    fake.answer("/oauth/token", json={"access_token": "access-1"} | answer)
    account.get(URL, auth=LOGIN)
    assert account.get(URL, auth=LOGIN).status_code == 200
    assert paths(fake) == ["token", "profile"] * 2


def test_signs_in_again_once_if_a_kept_token_is_refused(
    account: TestClient, fake: FakeUpstream
) -> None:
    account.get(URL, auth=LOGIN)
    fake.requests.clear()
    fake.answer("/profile", 401)
    assert account.get(URL, auth=LOGIN).status_code == 502
    assert paths(fake) == ["profile", "token", "profile"]


def test_other_failures_with_a_kept_token_are_not_repeated(
    account: TestClient, fake: FakeUpstream
) -> None:
    account.get(URL, auth=LOGIN)
    fake.requests.clear()
    fake.answer("/profile", 500)
    assert account.get(URL, auth=LOGIN).status_code == 502
    assert paths(fake) == ["profile"]


@pytest.mark.parametrize(("lifetime", "kept_for"), [(86399, 86339), (600, 540)])
def test_keeps_a_token_until_a_minute_before_it_expires(lifetime: int, kept_for: int) -> None:
    now = START
    tokens = AccessTokens(now=lambda: now)
    tokens.keep(*LOGIN, "access-1", timedelta(seconds=lifetime))
    now = START + timedelta(seconds=kept_for - 1)
    assert tokens.get(*LOGIN) == "access-1"
    now = START + timedelta(seconds=kept_for)
    assert tokens.get(*LOGIN) is None
