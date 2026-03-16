from __future__ import annotations

from dataclasses import dataclass

from book_rag.ingestion.docling_parser import ParsedDocument


@dataclass(slots=True)
class Chunk:
    text: str
    section_path: list[str]
    page_start: int
    page_end: int


def chunk_document(parsed_document: ParsedDocument, target_tokens: int, overlap_tokens: int) -> list[Chunk]:
    chunks: list[Chunk] = []
    for section in parsed_document.sections:
        tokens = section.text.split()
        step = max(1, target_tokens - overlap_tokens)
        for start in range(0, len(tokens), step):
            window = tokens[start : start + target_tokens]
            if not window:
                continue
            chunks.append(
                Chunk(
                    text=" ".join(window),
                    section_path=section.section_path,
                    page_start=section.page_start,
                    page_end=section.page_end,
                )
            )
            if start + target_tokens >= len(tokens):
                break
    return chunks
