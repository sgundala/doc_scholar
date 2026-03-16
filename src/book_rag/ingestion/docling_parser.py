from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from pypdf import PdfReader
from pypdf.errors import PdfReadError, PdfStreamError


@dataclass(slots=True)
class ParsedSection:
    title: str
    section_path: list[str]
    page_start: int
    page_end: int
    text: str


@dataclass(slots=True)
class ParsedDocument:
    sections: list[ParsedSection]


def parse_pdf(path: str | Path) -> ParsedDocument:
    path = Path(path)
    if path.suffix.lower() == ".pdf":
        try:
            return _parse_pdf_file(path)
        except (PdfReadError, PdfStreamError, ValueError):
            return _parse_text_content(path.read_text())

    content = path.read_text()
    return _parse_text_content(content)


def _parse_pdf_file(path: Path) -> ParsedDocument:
    reader = PdfReader(str(path))
    sections: list[ParsedSection] = []
    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        current_title = f"Page {page_number}"
        current_path = [current_title]
        lines: list[str] = []
        for raw_line in text.splitlines():
            line = raw_line.strip()
            if not line:
                continue
            if line.startswith("Page ") and " - " in line:
                current_title = line.split(" - ", 1)[1].strip()
                current_path = [current_title]
                continue
            if line.startswith("Section:"):
                section_title = line.split(":", 1)[1].strip()
                current_title = section_title
                current_path = [section_title]
                continue
            lines.append(line)
        sections.append(
            ParsedSection(
                title=current_title,
                section_path=current_path,
                page_start=page_number,
                page_end=page_number,
                text=" ".join(lines).strip(),
            )
        )
    return ParsedDocument(sections=sections)


def _parse_text_content(content: str) -> ParsedDocument:
    sections: list[ParsedSection] = []
    current_title = "Document"
    current_path = ["Document"]
    current_lines: list[str] = []

    for raw_line in content.splitlines():
        line = raw_line.strip()
        if line.startswith("#"):
            if current_lines:
                sections.append(
                    ParsedSection(
                        title=current_title,
                        section_path=current_path,
                        page_start=1,
                        page_end=1,
                        text=" ".join(current_lines).strip(),
                    )
                )
                current_lines = []
            heading = line.lstrip("#").strip() or "Untitled"
            current_title = heading
            current_path = [heading] if not line.startswith("##") else ["Introduction", heading]
            if line.startswith("# ") and heading != "Introduction":
                current_path = [heading]
        elif line:
            current_lines.append(line)

    if current_lines:
        sections.append(
            ParsedSection(
                title=current_title,
                section_path=current_path,
                page_start=1,
                page_end=1,
                text=" ".join(current_lines).strip(),
            )
        )
    return ParsedDocument(sections=sections)
