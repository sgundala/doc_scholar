from __future__ import annotations


class CrossEncoderReranker:
    def __init__(self, model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2", model=None) -> None:
        self.model_name = model_name
        self._model = model

    def _get_model(self):
        if self._model is None:
            from sentence_transformers import CrossEncoder

            self._model = CrossEncoder(self.model_name)
        return self._model

    def rerank(self, query: str, candidates) -> list[tuple[str, float]]:
        if not candidates:
            return []
        model = self._get_model()
        pairs = [(query, candidate.text) for candidate in candidates]
        scores = model.predict(pairs)
        return [(candidate.chunk_id, float(score)) for candidate, score in zip(candidates, scores, strict=False)]
