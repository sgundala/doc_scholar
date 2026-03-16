from pathlib import Path

from book_rag.ingestion.docling_parser import parse_pdf


def test_parse_pdf_preserves_headings_and_pages(tmp_path: Path):
    pdf_path = tmp_path / "sample.pdf"
    pdf_path.write_text("# Introduction\nThis is page one.\n\n## Details\nMore text.")

    parsed = parse_pdf(pdf_path)

    assert parsed.sections[0].title == "Introduction"
    assert parsed.sections[0].page_start == 1
