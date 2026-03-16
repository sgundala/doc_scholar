from fastapi.testclient import TestClient

from book_rag.api.main import create_app


def test_create_package_returns_processing_status():
    client = TestClient(create_app())

    response = client.post("/packages", json={"name": "History Set"})

    assert response.status_code == 201
    assert response.json()["status"] == "uploaded"
