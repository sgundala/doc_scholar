from book_rag.indexing.bm25_store import BM25Store, IndexedChunk


def test_bm25_store_returns_scored_results_by_package():
    store = BM25Store()
    store.add(
        "pkg-a",
        [
            IndexedChunk(chunk_id="a1", package_id="pkg-a", text="rare phrase appears once"),
            IndexedChunk(chunk_id="a2", package_id="pkg-a", text="common words only"),
        ],
    )

    hits = store.search(package_id="pkg-a", query_text="rare phrase", top_k=3)

    assert hits[0].score >= hits[-1].score
