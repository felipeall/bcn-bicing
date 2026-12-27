import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.core.http import PRIVATE_PATHS
from app.main import create_app
from tests.conftest import Bicing

PUBLIC = Settings(_env_file=None, BICING_API_KEY="")
PRIVATE = Settings(_env_file=None, BICING_API_KEY="api-key")


@pytest.mark.parametrize("headers", [{}, {"Origin": "https://example.com"}])
@pytest.mark.parametrize("path", ["/api/v1/stations", "/api/v1/stations/nope", "/api/v1/health"])
def test_any_website_gets_the_same_response(
    client: TestClient, path: str, headers: dict[str, str]
) -> None:
    response = client.get(path, headers=headers)
    assert response.headers["access-control-allow-origin"] == "*"
    assert "vary" not in response.headers


def test_errors_reach_websites_too(client: TestClient, bicing: Bicing) -> None:
    bicing.fail()
    response = client.get("/api/v1/stations", headers={"Origin": "https://example.com"})
    assert response.status_code == 503
    assert response.headers["access-control-allow-origin"] == "*"


def test_preflight_allows_any_header(client: TestClient) -> None:
    response = client.options(
        "/api/v1/stations",
        headers={
            "Origin": "https://example.com",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "content-type",
        },
    )
    assert response.status_code == 204
    assert response.headers["access-control-allow-origin"] == "*"
    assert response.headers["access-control-allow-headers"] == "*"


def test_every_private_route_has_a_private_path() -> None:
    private = set(create_app(PRIVATE).openapi()["paths"]) - set(
        create_app(PUBLIC).openapi()["paths"]
    )
    assert private
    assert all(f"{path}/".startswith(tuple(f"{p}/" for p in PRIVATE_PATHS)) for path in private)
