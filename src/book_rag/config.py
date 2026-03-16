from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "sqlite+pysqlite:///data/book_rag.db"
    redis_url: str = "redis://localhost:6379/0"
    s3_bucket: str = "book-rag"
    aws_access_key_id: str = "local"
    aws_secret_access_key: str = "local"
    aws_region: str = "us-east-1"
    llm_api_key: str | None = None
    ollama_base_url: str = "http://127.0.0.1:11434"
    ollama_model: str | None = "llama3.2"
    groq_api_key: str | None = None
    groq_model: str = "llama-3.3-70b-versatile"
    langsmith_api_key: str | None = None
    langsmith_project: str = "book-rag-dev"
    langsmith_tracing_enabled: bool = False
    faiss_root: str = "data/faiss"
    bm25_root: str = "data/bm25"

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra="ignore",
    )
