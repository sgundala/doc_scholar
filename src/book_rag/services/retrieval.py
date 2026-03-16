from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class RetrievedChunk:
    chunk_id: str
    package_id: str
    text: str
    page_start: int | None = None
    page_end: int | None = None
    section_title: str | None = None
    dense_score: float = 0.0
    bm25_score: float = 0.0
    fused_score: float = 0.0
    rerank_score: float = 0.0


def reciprocal_rank_fusion(*ranked_lists: list[str], k: int = 60) -> list[str]:
    scores = reciprocal_rank_fusion_scores(*ranked_lists, k=k)
    return [item_id for item_id, _ in sorted(scores.items(), key=lambda pair: pair[1], reverse=True)]


def reciprocal_rank_fusion_scores(*ranked_lists: list[str], k: int = 60) -> dict[str, float]:
    scores: dict[str, float] = {}
    for ranked_list in ranked_lists:
        for rank, item_id in enumerate(ranked_list, start=1):
            scores[item_id] = scores.get(item_id, 0.0) + 1.0 / (k + rank)
    return scores


def hybrid_retrieve(
    package_id: str,
    question: str,
    dense_store,
    bm25_store,
    embedding_service,
    reranker,
    top_k: int = 5,
) -> list[RetrievedChunk]:
    dense_hits = dense_store.search(package_id=package_id, query_vector=embedding_service.embed_query(question), top_k=max(top_k * 3, 10))
    bm25_hits = bm25_store.search(package_id=package_id, query_text=question, top_k=max(top_k * 3, 10))
    dense_by_id = {hit.chunk_id: hit for hit in dense_hits}
    bm25_by_id = {hit.chunk_id: hit for hit in bm25_hits}
    fused_scores = reciprocal_rank_fusion_scores(
        [hit.chunk_id for hit in dense_hits],
        [hit.chunk_id for hit in bm25_hits],
    )
    candidates: list[RetrievedChunk] = []
    for chunk_id in reciprocal_rank_fusion(
        [hit.chunk_id for hit in dense_hits],
        [hit.chunk_id for hit in bm25_hits],
    ):
        source = dense_by_id.get(chunk_id) or bm25_by_id.get(chunk_id)
        if source is None:
            continue
        candidates.append(
            RetrievedChunk(
                chunk_id=chunk_id,
                package_id=source.package_id,
                text=source.text,
                page_start=getattr(source, "page_start", None),
                page_end=getattr(source, "page_end", None),
                section_title=getattr(source, "section_title", None),
                dense_score=dense_by_id.get(chunk_id).score if chunk_id in dense_by_id else 0.0,
                bm25_score=bm25_by_id.get(chunk_id).score if chunk_id in bm25_by_id else 0.0,
                fused_score=fused_scores.get(chunk_id, 0.0),
            )
        )

    reranked_scores = dict(reranker.rerank(question, candidates))
    for candidate in candidates:
        candidate.rerank_score = reranked_scores.get(candidate.chunk_id, 0.0)
    return sorted(candidates, key=lambda item: item.rerank_score, reverse=True)[:top_k]
