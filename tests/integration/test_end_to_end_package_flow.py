from pathlib import Path

from fastapi.testclient import TestClient

from book_rag.api.main import create_app


class _EmbeddingStub:
    model_name = "test-embedder"

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        return [[float(len(text.split())), 1.0] for text in texts]

    def embed_query(self, query: str) -> list[float]:
        return self.embed_texts([query])[0]


class _RerankerStub:
    def rerank(self, query: str, candidates):
        scored = []
        for candidate in candidates:
            score = 100.0 if "April 14, 1926" in candidate.text else 0.0
            if query.lower() in candidate.text.lower():
                score += 10.0
            scored.append((candidate.chunk_id, score))
        return scored


class _LlmClientStub:
    def generate_answer(self, system_prompt: str, user_prompt: str) -> str:
        return "Mara Vane arrives in Brindle Pier on April 14, 1926."


def test_user_can_upload_process_and_ask_question():
    client = TestClient(create_app())
    client.app.state.embedding_service = _EmbeddingStub()
    client.app.state.reranker = _RerankerStub()
    client.app.state.llm_client = _LlmClientStub()
    fixture_path = Path("output/pdf/synthetic_story_package.pdf")

    package = client.post("/packages", json={"name": "Synthetic Story"}).json()

    with fixture_path.open("rb") as handle:
        upload_response = client.post(
            f"/packages/{package['id']}/documents",
            files=[("files", ("synthetic_story_package.pdf", handle.read(), "application/pdf"))],
        )

    assert upload_response.status_code == 202

    process_response = client.post(f"/packages/{package['id']}/process")
    assert process_response.status_code == 200
    assert process_response.json()["status"] == "ready"

    answer_response = client.post(
        f"/packages/{package['id']}/chat",
        json={"question": "What date does Mara Vane arrive in Brindle Pier?"},
    )

    assert answer_response.status_code == 200
    assert "April 14, 1926" in answer_response.json()["answer"]
    assert answer_response.json()["citations"]
