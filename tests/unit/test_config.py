from book_rag.config import Settings


def test_settings_default_paths_are_package_safe():
    settings = Settings(
        database_url="postgresql://localhost/book_rag",
        redis_url="redis://localhost:6379/0",
        s3_bucket="book-rag",
        aws_access_key_id="test",
        aws_secret_access_key="test",
        aws_region="us-east-1",
        llm_api_key="test",
        langsmith_api_key="test",
        langsmith_project="book-rag-dev",
    )

    assert settings.faiss_root.endswith("data/faiss")
    assert settings.bm25_root.endswith("data/bm25")
