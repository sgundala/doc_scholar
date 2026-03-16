from __future__ import annotations

from dataclasses import dataclass

from rank_bm25 import BM25Okapi


@dataclass(slots=True)
class IndexedChunk:
    chunk_id: str
    package_id: str
    text: str
    page_start: int | None = None
    page_end: int | None = None
    section_title: str | None = None
    score: float = 0.0


class BM25Store:
    def __init__(self) -> None:
        self._chunks: dict[str, list[IndexedChunk]] = {}
        self._indexes: dict[str, BM25Okapi] = {}

    def add(self, package_id: str, chunks: list[IndexedChunk]) -> None:
        self._chunks.setdefault(package_id, []).extend(chunks)
        self._rebuild(package_id)

    def replace(self, package_id: str, chunks: list[IndexedChunk]) -> None:
        self._chunks[package_id] = list(chunks)
        self._rebuild(package_id)

    def _rebuild(self, package_id: str) -> None:
        corpus = [self._tokenize(chunk.text) for chunk in self._chunks.get(package_id, [])]
        self._indexes[package_id] = BM25Okapi(corpus) if corpus else BM25Okapi([[""]])

    @staticmethod
    def _tokenize(text: str) -> list[str]:
        return [token for token in text.lower().split() if token]

    def search(self, package_id: str, query_text: str, top_k: int) -> list[IndexedChunk]:
        chunks = self._chunks.get(package_id, [])
        if not chunks:
            return []
        query_terms = self._tokenize(query_text)
        bm25 = self._indexes.get(package_id)
        if bm25 is None:
            self._rebuild(package_id)
            bm25 = self._indexes[package_id]
        scores = bm25.get_scores(query_terms)
        results = []
        for chunk, score in zip(chunks, scores, strict=False):
            results.append(
                IndexedChunk(
                    chunk_id=chunk.chunk_id,
                    package_id=chunk.package_id,
                    text=chunk.text,
                    page_start=chunk.page_start,
                    page_end=chunk.page_end,
                    section_title=chunk.section_title,
                    score=float(score),
                )
            )
        return sorted(results, key=lambda item: item.score, reverse=True)[:top_k]
