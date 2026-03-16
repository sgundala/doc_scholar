from book_rag.indexing.bm25_store import BM25Store, IndexedChunk as Bm25Chunk
from book_rag.indexing.faiss_store import FaissStore, IndexedChunk as DenseChunk
from book_rag.services.retrieval import hybrid_retrieve, reciprocal_rank_fusion


class _EmbeddingStub:
    def embed_query(self, _query: str) -> list[float]:
        return [1.0, 0.0]


class _RerankerStub:
    def rerank(self, _query: str, candidates):
        scores = {"b": 10.0, "a": 5.0, "x": 1.0}
        return [(candidate.chunk_id, scores.get(candidate.chunk_id, 0.0)) for candidate in candidates]


def test_rrf_prefers_items_seen_in_both_dense_and_bm25_results():
    fused = reciprocal_rank_fusion(
        ["a", "b", "c"],
        ["x", "b", "y"],
    )

    assert fused[0] == "b"


def test_hybrid_retrieve_uses_reranker_for_final_order():
    dense_store = FaissStore()
    bm25_store = BM25Store()
    dense_store.add(
        "pkg-1",
        [
            DenseChunk(chunk_id="a", package_id="pkg-1", text="alpha", vector=[0.9, 0.1]),
            DenseChunk(chunk_id="b", package_id="pkg-1", text="beta", vector=[0.8, 0.2]),
        ],
    )
    bm25_store.add(
        "pkg-1",
        [
            Bm25Chunk(chunk_id="x", package_id="pkg-1", text="exact x"),
            Bm25Chunk(chunk_id="b", package_id="pkg-1", text="exact b"),
        ],
    )

    hits = hybrid_retrieve(
        package_id="pkg-1",
        question="exact b",
        dense_store=dense_store,
        bm25_store=bm25_store,
        embedding_service=_EmbeddingStub(),
        reranker=_RerankerStub(),
        top_k=3,
    )

    assert hits[0].chunk_id == "b"
