from fastapi.testclient import TestClient

from book_rag.api.main import create_app


def test_api_root_returns_service_status():
    client = TestClient(create_app())

    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "service": "book-rag-api",
        "status": "ok",
        "docs_url": "/docs",
    }


def test_config_status_reports_runtime_integrations():
    client = TestClient(create_app())

    response = client.get("/config/status")

    assert response.status_code == 200
    assert response.json()["service"] == "book-rag-api"
    assert response.json()["llm_provider"] in {"ollama", "groq", "local"}
    assert "langsmith_enabled" in response.json()
