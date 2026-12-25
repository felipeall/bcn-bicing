from fastapi.testclient import TestClient


def test_root_redirects_to_the_docs(client: TestClient) -> None:
    response = client.get("/", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/docs"
    assert client.get("/").status_code == 200


def test_root_is_not_in_the_api_description(client: TestClient) -> None:
    assert "/" not in client.get("/api/v1/openapi.json").json()["paths"]
