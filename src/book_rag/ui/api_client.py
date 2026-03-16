from __future__ import annotations

import httpx


class ApiClient:
    def __init__(self, base_url: str, http_client=httpx) -> None:
        self.base_url = base_url.rstrip("/")
        self.http_client = http_client

    def create_package(self, name: str) -> dict:
        response = self.http_client.post(
            f"{self.base_url}/packages",
            json={"name": name},
            timeout=30,
        )
        response.raise_for_status()
        return response.json()

    def list_packages(self) -> list[dict]:
        response = self.http_client.get(
            f"{self.base_url}/packages",
            timeout=30,
        )
        response.raise_for_status()
        return response.json()

    def get_runtime_status(self) -> dict:
        response = self.http_client.get(
            f"{self.base_url}/config/status",
            timeout=30,
        )
        response.raise_for_status()
        return response.json()

    def safe_get_runtime_status(self) -> dict:
        try:
            return self.get_runtime_status()
        except Exception as exc:  # pragma: no cover - exercised through UI behavior
            return {
                "service": "book-rag-api",
                "llm_provider": "unknown",
                "langsmith_enabled": False,
                "langsmith_project": None,
                "groq_model": None,
                "error": str(exc),
            }

    def get_package(self, package_id: str) -> dict:
        response = self.http_client.get(
            f"{self.base_url}/packages/{package_id}",
            timeout=30,
        )
        response.raise_for_status()
        return response.json()

    def safe_get_package(self, package_id: str) -> dict | None:
        try:
            return self.get_package(package_id)
        except Exception:
            return None

    def upload_documents(self, package_id: str, files: list[tuple[str, bytes, str]]) -> dict:
        multipart = [
            ("files", (filename, payload, content_type))
            for filename, payload, content_type in files
        ]
        response = self.http_client.post(
            f"{self.base_url}/packages/{package_id}/documents",
            files=multipart,
            timeout=60,
        )
        response.raise_for_status()
        return response.json()

    def ask_question(self, package_id: str, question: str) -> dict:
        response = self.http_client.post(
            f"{self.base_url}/packages/{package_id}/chat",
            json={"question": question},
            timeout=60,
        )
        response.raise_for_status()
        return response.json()

    def safe_ask_question(self, package_id: str, question: str) -> dict:
        try:
            return self.ask_question(package_id, question)
        except Exception as exc:
            return {
                "answer": "",
                "citations": [],
                "trace_metadata": {},
                "error": str(exc),
            }

    def process_package(self, package_id: str) -> dict:
        response = self.http_client.post(
            f"{self.base_url}/packages/{package_id}/process",
            json={},
            timeout=120,
        )
        response.raise_for_status()
        return response.json()
