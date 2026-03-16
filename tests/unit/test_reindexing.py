from book_rag.services.reindexing import should_reindex


def test_should_reindex_when_embedding_version_changes():
    current = {"embedding_model": "all-MiniLM-L6-v2", "embedding_version": "1"}
    target = {"embedding_model": "all-MiniLM-L6-v2", "embedding_version": "2"}

    assert should_reindex(current, target) is True
