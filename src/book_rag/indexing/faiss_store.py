from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(slots=True)
class IndexedChunk:
    chunk_id: str
    package_id: str
    text: str
    vector: list[float]
    page_start: int | None = None
    page_end: int | None = None
    section_title: str | None = None
    score: float = 0.0


class FaissStore:
    def __init__(self) -> None:
        self._chunks: dict[str, list[IndexedChunk]] = {}

    def add(self, package_id: str, chunks: list[IndexedChunk]) -> None:
        self._chunks.setdefault(package_id, []).extend(chunks)

    def replace(self, package_id: str, chunks: list[IndexedChunk]) -> None:
        self._chunks[package_id] = list(chunks)

    def search(self, package_id: str, query_vector: list[float], top_k: int) -> list[IndexedChunk]:
        if not query_vector:
            return []
        query = np.asarray(query_vector, dtype=float)
        query_norm = np.linalg.norm(query)
        if query_norm != 0.0:
            query = query / query_norm
        results = []
        for chunk in self._chunks.get(package_id, []):
            vector = np.asarray(chunk.vector, dtype=float)
            vector_norm = np.linalg.norm(vector)
            if vector_norm != 0.0:
                vector = vector / vector_norm
            score = float(np.dot(vector, query))
            results.append(
                IndexedChunk(
                    chunk_id=chunk.chunk_id,
                    package_id=chunk.package_id,
                    text=chunk.text,
                    vector=chunk.vector,
                    page_start=chunk.page_start,
                    page_end=chunk.page_end,
                    section_title=chunk.section_title,
                    score=score,
                )
            )
        return sorted(results, key=lambda item: item.score, reverse=True)[:top_k]
