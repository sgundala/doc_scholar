from fastapi.testclient import TestClient

from book_rag.api.main import create_app
from book_rag.indexing.bm25_store import BM25Store, IndexedChunk as Bm25Chunk
from book_rag.indexing.faiss_store import FaissStore, IndexedChunk as DenseChunk


class _EmbeddingStub:
    def embed_query(self, _query: str) -> list[float]:
        return [1.0, 0.0]


class _RerankerStub:
    def rerank(self, _query: str, candidates):
        return [(candidate.chunk_id, float(len(candidates) - index)) for index, candidate in enumerate(candidates)]


def test_chat_retrieval_never_returns_chunks_from_other_packages():
    app = create_app()
    dense_store = FaissStore()
    bm25_store = BM25Store()
    dense_store.add(
        "pkg-a",
        [DenseChunk(chunk_id="a1", package_id="pkg-a", text="safe text", vector=[1.0, 0.0])],
    )
    dense_store.add(
        "pkg-b",
        [DenseChunk(chunk_id="b1", package_id="pkg-b", text="rare phrase from package b", vector=[1.0, 0.0])],
    )
    bm25_store.add(
        "pkg-a",
        [Bm25Chunk(chunk_id="a1", package_id="pkg-a", text="safe text from package a")],
    )
    bm25_store.add(
        "pkg-b",
        [Bm25Chunk(chunk_id="b1", package_id="pkg-b", text="rare phrase from package b")],
    )

    client = TestClient(app)
    package = client.post("/packages", json={"name": "Package A"}).json()
    app.state.dense_store = dense_store
    app.state.bm25_store = bm25_store
    app.state.embedding_service = _EmbeddingStub()
    app.state.reranker = _RerankerStub()
    app.state.package_aliases = {package["id"]: "pkg-a"}

    response = client.post(f"/packages/{package['id']}/chat", json={"question": "rare phrase from package b"})

    assert response.status_code == 200
    assert all(citation["package_id"] == "pkg-a" for citation in response.json()["citations"])
