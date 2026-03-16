from book_rag.indexing.faiss_store import FaissStore, IndexedChunk


def test_faiss_store_returns_only_requested_package_hits():
    store = FaissStore()
    store.add(
        "pkg-a",
        [
            IndexedChunk(chunk_id="a1", package_id="pkg-a", text="alpha", vector=[0.9, 0.1]),
            IndexedChunk(chunk_id="a2", package_id="pkg-a", text="beta", vector=[0.8, 0.2]),
        ],
    )
    store.add(
        "pkg-b",
        [IndexedChunk(chunk_id="b1", package_id="pkg-b", text="gamma", vector=[0.1, 0.9])],
    )

    hits = store.search(package_id="pkg-a", query_vector=[1.0, 0.0], top_k=3)

    assert all(hit.package_id == "pkg-a" for hit in hits)
