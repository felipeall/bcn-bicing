from fastapi.testclient import TestClient

from tests.conftest import Bicing


def test_health_never_calls_bicing(client: TestClient, bicing: Bicing) -> None:
    bicing.fail()
    response = client.get("/api/v1/health")
    assert response.json() == {"status": "ok"}
    assert response.headers["cache-control"] == "no-store"
    assert bicing.requested == []
