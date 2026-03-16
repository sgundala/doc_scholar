from __future__ import annotations

from book_rag.services.retrieval import RetrievedChunk


def build_system_prompt() -> str:
    return (
        "Answer using only the provided context. "
        "If the context is insufficient, say that the answer is not available in the package. "
        "Do not invent facts or citations."
    )


def build_user_prompt(question: str, retrieved_chunks: list[RetrievedChunk]) -> str:
    context_blocks: list[str] = []
    for chunk in retrieved_chunks:
        location_parts: list[str] = []
        if chunk.section_title:
            location_parts.append(f"section={chunk.section_title}")
        if chunk.page_start is not None:
            page_label = str(chunk.page_start)
            if chunk.page_end is not None and chunk.page_end != chunk.page_start:
                page_label = f"{chunk.page_start}-{chunk.page_end}"
            location_parts.append(f"page={page_label}")
        location = ", ".join(location_parts) if location_parts else "location=unknown"
        context_blocks.append(f"[chunk_id={chunk.chunk_id}; {location}]\n{chunk.text}")
    context = "\n\n".join(context_blocks) if context_blocks else "No context available."
    return f"Question:\n{question}\n\nContext:\n{context}"
