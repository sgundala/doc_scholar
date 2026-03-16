from book_rag.ingestion.chunker import chunk_document
from book_rag.ingestion.docling_parser import ParsedDocument, ParsedSection


def test_chunk_document_keeps_section_path_and_overlap():
    parsed_document = ParsedDocument(
        sections=[
            ParsedSection(
                title="Introduction",
                section_path=["Part I", "Introduction"],
                page_start=1,
                page_end=1,
                text="alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu",
            )
        ]
    )

    chunks = chunk_document(parsed_document, target_tokens=6, overlap_tokens=2)

    assert chunks[0].section_path == ["Part I", "Introduction"]
    assert chunks[1].text.split()[:2] == chunks[0].text.split()[-2:]
