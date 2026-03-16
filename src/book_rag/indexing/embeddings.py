from __future__ import annotations


class EmbeddingService:
    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2", encoder=None) -> None:
        self.model_name = model_name
        self._encoder = encoder

    def _get_encoder(self):
        if self._encoder is None:
            from sentence_transformers import SentenceTransformer

            self._encoder = SentenceTransformer(self.model_name)
        return self._encoder

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        encoder = self._get_encoder()
        return encoder.encode(texts, normalize_embeddings=True).tolist()

    def embed_query(self, query: str) -> list[float]:
        return self.embed_texts([query])[0]
