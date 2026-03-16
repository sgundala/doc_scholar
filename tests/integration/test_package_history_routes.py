from fastapi.testclient import TestClient

from book_rag.api.main import create_app


def test_list_packages_returns_created_package():
    client = TestClient(create_app())
    created = client.post("/packages", json={"name": "History Set"}).json()

    response = client.get("/packages")

    assert response.status_code == 200
    assert any(package["id"] == created["id"] for package in response.json())


def test_get_package_returns_status_and_documents():
    client = TestClient(create_app())
    created = client.post("/packages", json={"name": "History Set"}).json()
    client.post(
        f"/packages/{created['id']}/documents",
        files=[("files", ("book.pdf", b"plain text story", "application/pdf"))],
    )

    response = client.get(f"/packages/{created['id']}")

    assert response.status_code == 200
    assert response.json()["id"] == created["id"]
    assert response.json()["status"] == "uploaded"
    assert len(response.json()["documents"]) == 1
    assert len(response.json()["ingestion_jobs"]) == 1
